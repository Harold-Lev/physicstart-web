'use strict';
(() => {
  const byId = id => document.getElementById(id);
  const csrf = byId('appearance').elements.namedItem('csrf').value;
  const report = (node, message, error=false) => {
    node.classList.toggle('bad', error);
    node.textContent = message;
  };
  async function save(path, fields) {
    let response;
    try {
      response = await fetch(path, {
        method: 'POST', credentials: 'same-origin', headers: {Accept: 'application/json'},
        body: new URLSearchParams({csrf, ...fields})
      });
    } catch {
      throw Error('Chưa kết nối được. Hãy kiểm tra mạng và thử lại.');
    }
    if (response.redirected || !(response.headers.get('content-type') || '').includes('application/json')) {
      throw Error('Hãy tải lại trang và kiểm tra phiên đăng nhập.');
    }
    const data = await response.json();
    if (!response.ok) throw Error(data.error || 'Chưa lưu được thay đổi.');
    return data;
  }

  const root = document.documentElement;
  const buttons = Array.from(document.querySelectorAll('.theme-choice'));
  const themeNote = byId('theme-status');
  function applyTheme(mode) {
    root.dataset.theme = mode;
    document.querySelector('meta[name="theme-color"]').content = mode === 'dark' ? '#131c2b' : '#fbfaf6';
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b.value === mode)));
  }
  let changing = false;
  for (const button of buttons) {
    button.addEventListener('click', async event => {
      event.preventDefault();
      const previous = root.dataset.theme;
      if (changing || previous === button.value) return;
      changing = true;
      applyTheme(button.value);
      report(themeNote, 'Đang lưu…');
      try {
        const result = await save('/settings', {op:'theme', theme:button.value});
        if (result.theme !== button.value) throw Error('Chưa lưu được giao diện.');
        report(themeNote, 'Đã lưu giao diện ' + (button.value === 'dark' ? 'tối.' : 'sáng.'));
      } catch (err) {
        applyTheme(previous);
        report(themeNote, err.message, true);
      } finally {
        changing = false;
      }
    });
  }

  // Only the cropped, downsampled pixels leave the device. Discard the original immediately.
  const input = byId('choose-avatar'), pick = byId('pick-avatar');
  const canvas = byId('avatar-preview'), saved = byId('avatar-saved');
  const actions = byId('avatar-actions'), status = byId('avatar-status');
  const cancel = byId('cancel-avatar'), submit = byId('save-avatar');
  const context = canvas.getContext('2d');
  let ready = false;
  pick.hidden = false;
  pick.addEventListener('click', () => input.click());
  function stopPreview() {
    ready = false;
    actions.hidden = canvas.hidden = true;
    pick.hidden = saved.hidden = false;
    context.clearRect(0, 0, canvas.width, canvas.height);
    pick.focus({preventScroll:true});
  }
  cancel.addEventListener('click', () => {
    stopPreview();
    report(status, 'Đã hủy. Ảnh đại diện vẫn giữ nguyên.');
  });
  input.addEventListener('change', async () => {
    const file = input.files[0];
    input.value = '';
    if (!file) return;
    if (!/^image\/(png|jpeg|webp)$/i.test(file.type) || !file.size || file.size > 12000000) {
      report(status, 'Chọn ảnh JPG, PNG hoặc WebP không quá 12 MB.', true);
      return;
    }
    pick.disabled = true;
    report(status, 'Đang mở ảnh…');
    const url = URL.createObjectURL(file);
    try {
      const image = new Image();
      image.src = url;
      await image.decode();
      const w = image.naturalWidth, h = image.naturalHeight, side = Math.min(w, h);
      if (!side || w*h > 40000000) {
        report(status, 'Ảnh quá lớn. Hãy chọn ảnh dưới 40 triệu điểm ảnh.', true);
        return;
      }
      context.imageSmoothingQuality = 'high';
      context.clearRect(0, 0, canvas.width, canvas.height);
      context.drawImage(image, (w-side)/2, (h-side)/2, side, side, 0, 0, canvas.width, canvas.height);
      saved.hidden = pick.hidden = true;
      canvas.hidden = actions.hidden = false;
      ready = true;
      report(status, 'Bấm “Lưu ảnh” để dùng ảnh này.');
      submit.focus({preventScroll:true});
    } catch {
      report(status, 'Không đọc được ảnh. Hãy chọn một tệp khác.', true);
    } finally {
      URL.revokeObjectURL(url);
      pick.disabled = false;
    }
  });
  byId('avatar-form').addEventListener('submit', async event => {
    event.preventDefault();
    if (!ready || submit.disabled) return;
    submit.disabled = cancel.disabled = true;
    report(status, 'Đang lưu ảnh…');
    try {
      const png = canvas.toDataURL('image/png').split(',')[1];
      const result = await save('/avatar', {png});
      if (!result.saved) throw Error('Chưa lưu được ảnh.');
      const src = '/avatar?v=' + Date.now();
      for (const holder of [saved, document.querySelector('.mini-avatar')]) {
        const img = new Image(canvas.width, canvas.height);
        img.className = 'avatar-img';
        img.alt = '';
        img.src = src;
        holder.textContent = '';
        holder.append(img);
      }
      stopPreview();
      report(status, 'Đã lưu ảnh đại diện.');
    } catch (err) {
      report(status, err.message, true);
    } finally {
      submit.disabled = cancel.disabled = false;
    }
  });

  for (const eye of document.querySelectorAll('.reveal')) {
    eye.hidden = false;
    const field = byId('pw-' + eye.dataset.field);
    const label = field.labels[0].textContent.toLowerCase();
    eye.addEventListener('click', () => {
      const visible = field.type === 'password';
      field.type = visible ? 'text' : 'password';
      eye.setAttribute('aria-pressed', String(visible));
      eye.setAttribute('aria-label', (visible ? 'Ẩn ' : 'Hiện ') + label);
    });
  }
  const old = byId('pw-old'), next = byId('pw-password'), again = byId('pw-again');
  for (const field of [old, next, again]) {
    field.addEventListener('input', () => {
      next.setCustomValidity(next.value && next.value === old.value ? 'Hãy chọn mật khẩu khác mật khẩu hiện tại.' : '');
      again.setCustomValidity(again.value && again.value !== next.value ? 'Hai lần nhập mật khẩu mới chưa khớp.' : '');
    });
  }

  const trigger = byId('ask-delete');
  const dialog = document.createElement('dialog');
  if (trigger && dialog.showModal) {
    const section = byId('confirm-delete'), close = byId('cancel-delete');
    const initiallyOpen = !section.hidden;
    dialog.className = 'delete-dialog';
    dialog.setAttribute('aria-labelledby', 'delete-title');
    dialog.setAttribute('aria-describedby', 'delete-warning');
    document.body.append(dialog);
    dialog.append(section);
    section.hidden = false;
    function open() {
      if (!dialog.open) {
        dialog.showModal();
        close.focus({preventScroll:true});
      }
    }
    trigger.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey) return;
      event.preventDefault();
      open();
    });
    close.addEventListener('click', event => {
      event.preventDefault();
      dialog.close();
    });
    dialog.addEventListener('close', () => {
      byId('delete-form').reset();
      const alert = section.querySelector('[role=alert]');
      if (alert) alert.remove();
      trigger.focus({preventScroll:true});
      if (location.hash === '#confirm-delete' || location.search.includes('confirm=delete')) {
        history.replaceState(null, '', '/settings#deletion');
      }
    });
    if (initiallyOpen) open();
  }
  // History navigation should reflect the current session and its latest avatar/theme.
  window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
})();
