'use strict';
(()=>{
  const $=(tag,cls='',text='')=>{
    const node=document.createElement(tag);
    node.className=cls;
    node.textContent=text;
    return node;
  };
  const btn=(title,label,run,cls='')=>{
    const node=$('button',cls,label);
    node.title=title;
    node.type='button';
    node.setAttribute('aria-label',title);
    node.addEventListener('click',run);
    return node;
  };
  const swatches=[['yellow','#ffe476','Vàng'],['green','#a9edbb','Xanh lá'],
    ['blue','#a6ddff','Xanh dương'],['pink','#ffbbce','Hồng'],['violet','#d6c0ff','Tím']];
  for(const row of swatches)if(window.PS?.pref[row[0]])row[2]+=' · '+PS.pref[row[0]];
  const inks=[['black','#212632','Đen'],['red','#b42b32','Đỏ'],['green','#137252','Xanh lá'],
    ['blue','#155dad','Xanh dương'],['purple','#753399','Tím'],['brown','#a25200','Cam đất']];
  function swatch(label,color,run){
    const b=btn(label,'',run,'color-dot');
    b.style.backgroundColor=color;
    return b;
  }
  const fromNode=node=>node&&node.nodeType===1?node:node&&node.parentElement;
  function modal(title){
    const box=$('dialog','study-dialog');
    const bar=$('div','dialog-title');
    const header=$('h2','',title);
    header.id='panel-title';
    box.setAttribute('aria-labelledby',header.id);
    const close=()=>{
      if(box.close)box.close();
      box.remove();
    };
    bar.append(header,btn('Đóng','×',close,'close-panel'));
    const body=$('div','dialog-content'),actions=$('div','dialog-actions');
    box.append(bar,body,actions);
    document.body.append(box);
    box.addEventListener('cancel',e=>{e.preventDefault();close();});
    box.addEventListener('click',e=>{
      const r=box.getBoundingClientRect();
      if(e.target===box&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))close();
    });
    const show=()=>{
      if(box.showModal)box.showModal();
      else box.setAttribute('open','');
    };
    return {box,body,actions,close,show};
  }
  async function post(url,fields){
    const reply=await fetch(url,{method:'POST',credentials:'same-origin',body:new URLSearchParams(fields)});
    if(reply.redirected)throw Error('Hãy đăng nhập lại và thử lại.');
    if(!(reply.headers.get('Content-Type')||'').includes('application/json'))
      throw Error('Không lưu được. Kiểm tra phiên đăng nhập và dung lượng ảnh.');
    const result=await reply.json();
    if(!reply.ok||result.error)throw Error(result.error||'Chưa lưu được thay đổi.');
    return result;
  }

  // Convert a local file to a bounded PNG on the admin's device.
  async function picture(file){
    if(!/^image\/(png|jpeg|webp)$/i.test(file.type)||file.size>12*1024*1024)
      throw Error('Chọn tệp PNG, JPEG hoặc WebP không quá 12 MB.');
    const source=new Image(), url=URL.createObjectURL(file);
    try{
      source.src=url;
      await source.decode();
      const sheet=$('canvas'),ctx=sheet.getContext('2d');
      const edge=Math.max(source.naturalWidth,source.naturalHeight);
      if(!edge||source.naturalWidth*source.naturalHeight>40000000)throw Error('Ảnh quá lớn. Hãy chọn ảnh nhỏ hơn.');
      for(let size=Math.min(1440,edge);size>0;size=Math.floor(size*.76)){
        sheet.width=Math.max(1,Math.round(source.naturalWidth*size/edge));
        sheet.height=Math.max(1,Math.round(source.naturalHeight*size/edge));
        ctx.drawImage(source,0,0,sheet.width,sheet.height);
        const data=sheet.toDataURL('image/png').split(',')[1];
        if(data&&data.length<=655360)return data;
        if(size<200)break;
      }
      throw Error('Không thể thu gọn ảnh này.');
    } finally {URL.revokeObjectURL(url);}
  }

  function editor(shell){
    const form=shell.closest('form'),key=shell.dataset.field,isLesson=shell.dataset.mode==='textbook';
    const fallback=shell.querySelector('textarea'),initial=shell.querySelector('template');
    const input=$('input'),tools=$('div','editor-tools'),box=$('div','edit-paper rich-view'),msg=$('div','editor-info');
    fallback.disabled=true;
    fallback.hidden=true;
    input.type='hidden';
    input.name='html_'+key;
    const label=shell.querySelector('label');
    label.id='caption-'+key;
    label.removeAttribute('for');
    label.addEventListener('click',()=>box.focus());
    box.id='write-'+key;
    box.contentEditable='true';
    box.spellcheck=false;
    box.setAttribute('role','textbox');
    box.setAttribute('aria-multiline','true');
    box.setAttribute('aria-labelledby',label.id);
    box.append(initial.content.cloneNode(true));
    tools.setAttribute('role','group');
    tools.setAttribute('aria-label','Định dạng '+label.textContent);
    msg.setAttribute('role','status');
    shell.append(input,tools,box,msg);
    let saved=null,busy=false;
    function sync(){input.value=box.innerHTML;}
    sync();
    box.addEventListener('input',sync);
    form.addEventListener('submit',e=>{
      if(busy){e.preventDefault();msg.textContent='Chờ ảnh tải lên xong rồi lưu nhé.';}
      sync();
    });
    function remember(){
      const sel=window.getSelection();
      if(sel.rangeCount&&box.contains(sel.getRangeAt(0).commonAncestorContainer))
        saved=sel.getRangeAt(0).cloneRange();
    }
    function restore(){
      box.focus({preventScroll:true});
      if(!saved||!box.contains(saved.commonAncestorContainer)){
        saved=document.createRange();
        saved.selectNodeContents(box);
        saved.collapse(false);
      }
      const sel=window.getSelection();
      sel.removeAllRanges();
      sel.addRange(saved);
      return saved.cloneRange();
    }
    function activeTools(){
      if(!box.contains(window.getSelection().anchorNode))return;
      for(const b of tools.querySelectorAll('[data-cmd]')){
        b.setAttribute('aria-pressed',String(document.queryCommandState(b.dataset.cmd)));
      }
    }
    document.addEventListener('selectionchange',activeTools);
    function command(name,value=null){
      restore();
      document.execCommand(name,false,value);
      remember();sync();activeTools();
    }
    document.addEventListener('selectionchange',remember);
    box.addEventListener('focusout',remember);
    tools.addEventListener('mousedown',e=>{remember();e.preventDefault();});
    const controls=[['bold','B','In đậm'],['italic','I','In nghiêng'],['underline','U','Gạch chân'],
      ['strikeThrough','S','Gạch ngang'],['subscript','x₂','Chỉ số dưới'],['superscript','x²','Chỉ số trên']];
    for(const [cmd,short,name] of controls){
      const b=btn(name,short,()=>command(cmd),'format-'+cmd);
      b.dataset.cmd=cmd;
      tools.append(b);
    }
    const palette=$('div','editor-palette');
    palette.hidden=true;
    shell.insertBefore(palette,box);
    palette.addEventListener('mousedown',e=>e.preventDefault());
    function choose(cmd,colors){
      const wasOpen=palette.dataset.cmd===cmd&&!palette.hidden;
      palette.hidden=wasOpen;
      palette.dataset.cmd=cmd;
      palette.textContent='';
      for(const [,color,title] of colors){
        palette.append(swatch(title,color,()=>{
          command(cmd==='hiliteColor'&&!document.queryCommandSupported(cmd)?'backColor':cmd,color);
          palette.hidden=true;
        }));
      }
      palette.append(btn('Đóng bảng màu','×',()=>{palette.hidden=true;}));
    }
    tools.append(btn('Đổi màu chữ','Màu chữ',()=>choose('foreColor',inks),'ink-picker'),
                 btn('Tô màu nền','Highlight',()=>choose('hiliteColor',swatches),'marker-picker'));
    if(isLesson){
      tools.append(btn('Tạo mục trong mục lục','Tiêu đề mục',()=>command('formatBlock','h2')),
        btn('Đoạn văn thường','Đoạn',()=>command('formatBlock','p')),
        btn('Danh sách','• Danh sách',()=>command('insertUnorderedList')));
    }
    const file=$('input');
    file.type='file';file.hidden=true;file.accept='image/jpeg,image/png,image/webp';
    shell.append(file);
    const addImage=btn('Chèn ảnh từ thiết bị','+ Ảnh',()=>{remember();file.click();},'image-button');
    async function insert(fileData){
      if(busy||!fileData)return;
      busy=true;addImage.disabled=true;
      const old=saved&&saved.cloneRange();
      box.contentEditable='false';
      msg.textContent='Đang thu gọn và tải ảnh…';
      try{
        const png=await picture(fileData);
        const res=await post('/admin',{op:'illustration',csrf:form.elements.namedItem('csrf').value,png});
        if(!/^\/figure\?id=[a-f0-9]{32}$/.test(res.src))throw Error('Không nhận được địa chỉ ảnh.');
        const img=$('img');
        img.setAttribute('src',res.src);
        img.alt='Hình minh họa';
        box.contentEditable='true';
        saved=old;
        command('insertHTML',img.outerHTML);
        msg.textContent='Đã chèn. Bấm vào ảnh để sửa mô tả hoặc gỡ ảnh.';
      }catch(err){msg.textContent=err.message||'Không chèn được ảnh.';}
      finally{box.contentEditable='true';busy=false;addImage.disabled=false;file.value='';}
    }
    file.addEventListener('change',()=>insert(file.files[0]));
    tools.append(addImage);
    box.addEventListener('click',e=>{
      if(e.target.tagName!=='IMG')return;
      const img=e.target,d=modal('Hình minh họa'),alt=$('input');
      alt.value=img.alt;alt.maxLength=180;
      const lbl=$('label','','Mô tả ảnh');
      lbl.append(alt);d.body.append(lbl);
      d.actions.append(btn('Gỡ khỏi bài','Gỡ ảnh',()=>{img.remove();sync();d.close();},'btn small'),
        btn('Lưu mô tả','Lưu',()=>{img.alt=alt.value;sync();d.close();},'btn red small'));
      d.show();alt.focus();
    });
    const underlined=el=>el&&el.closest('u,[data-meaning],[style*="underline"]');
    function define(existing){
      const range=restore();
      let node=existing||underlined(fromNode(range.startContainer));
      if(node&&!box.contains(node))node=null;
      if(!node&&range.collapsed){
        msg.textContent='Hãy chọn một từ hoặc cụm từ cần giải nghĩa.';return;
      }
      const text=node?node.textContent:range.toString();
      if(!text.trim()||text.length>180||(!node&&range.cloneContents().querySelector('div,p,h2,h3,ul,li,img'))){
        msg.textContent='Hãy chọn một cụm từ tối đa 180 ký tự trong cùng một đoạn.';return;
      }
      const d=modal('Giải nghĩa từ'),area=$('textarea');
      area.value=node?node.dataset.meaning||'':'';
      area.maxLength=1200;
      area.placeholder='Viết lời giải thích ngắn gọn cho học sinh…';
      area.setAttribute('aria-label','Lời giải nghĩa');
      d.body.append($('strong','selection-quote',text),area);
      if(node&&node.dataset.meaning)d.actions.append(btn('Bỏ giải nghĩa','Bỏ giải nghĩa',()=>{
        delete node.dataset.meaning;
        node.removeAttribute('role');node.removeAttribute('tabindex');node.classList.remove('term');
        sync();d.close();
      },'btn small'));
      d.actions.append(btn('Lưu giải nghĩa','Lưu giải nghĩa',()=>{
        if(!area.value.trim()){area.focus();return;}
        if(!node){
          node=$('u');node.append(range.extractContents());range.insertNode(node);
        }
        node.className='term';node.tabIndex=0;node.setAttribute('role','button');
        node.dataset.meaning=area.value.trim();d.close();sync();msg.textContent='Đã gắn lời giải nghĩa. Nhớ lưu bài.';
      },'btn small red'));
      d.show();area.focus();
    }
    if(isLesson){
      tools.append(btn('Giải nghĩa từ đã chọn','Giải nghĩa',()=>define(),'term-button'));
      box.addEventListener('contextmenu',e=>{
        const node=underlined(e.target);
        if(!node||!box.contains(node))return;
        e.preventDefault();define(node);
      });
    }
    tools.append(btn('Xóa định dạng vùng chọn','Xóa kiểu',()=>command('removeFormat')),
      btn('Hoàn tác','↶',()=>command('undo')),btn('Làm lại','↷',()=>command('redo')));
    box.addEventListener('paste',e=>{
      e.preventDefault();remember();
      if(e.clipboardData.files.length)insert(e.clipboardData.files[0]);
      else command('insertText',e.clipboardData.getData('text/plain'));
    });
    box.addEventListener('drop',e=>e.preventDefault());
    box.addEventListener('keydown',e=>{
      if(isLesson&&e.key==='F10'&&e.shiftKey){e.preventDefault();remember();define();}
    });
    box.addEventListener('pointerdown',()=>{palette.hidden=true;});
  }
  document.querySelectorAll('.compose-box').forEach(editor);

  function definition(term){
    const d=modal(term.textContent);
    d.body.append($('p','meaning-text',term.dataset.meaning));
    if(window.PS?.pref.tools?.flash)d.actions.append(btn('Tạo flashcard','Tạo flashcard',()=>{d.close();window.K.card(term.textContent.trim(),term.dataset.meaning)},'btn small'));
    d.actions.append(btn('Đóng giải nghĩa','Đã hiểu',d.close,'btn small'));
    d.show();
  }
  function termEvent(e){
    if(e.type==='keydown'&&!['Enter',' '].includes(e.key))return;
    const term=e.target.closest('[data-meaning]');
    if(!term||term.closest('.compose-box')||e.defaultPrevented)return;
    if(e.type==='click'&&!window.getSelection().isCollapsed)return;
    e.preventDefault();definition(term);
  }
  document.addEventListener('click',termEvent);
  document.addEventListener('keydown',termEvent);

  function notebook(meta){
    const article=document.getElementById('lesson-text');
    const data=meta.dataset, list=document.getElementById('note-list'),status=document.getElementById('note-status');
    let state=JSON.parse(data.initial),selection=null,busy=false,timer;
    delete data.initial;
    // The server indexes Unicode code points. Browser Ranges use UTF-16 code units.
    const plain=article.textContent,offsets=[0];
    for(const ch of plain)offsets.push(offsets[offsets.length-1]+ch.length);
    const floats=$('div','pick-note');
    floats.setAttribute('role','group');
    floats.setAttribute('aria-label','Đánh dấu đoạn đang chọn');
    document.body.append(floats);
    floats.hidden=true;
    floats.addEventListener('mousedown',e=>e.preventDefault());
    const nameOf=color=>(swatches.find(row=>row[0]===color)||['','','Chỉ ghi chú'])[2];
    const colorOf=color=>(swatches.find(row=>row[0]===color)||['','#fff6cf'])[1];
    const nodes=()=>{
      const walker=document.createTreeWalker(article,NodeFilter.SHOW_TEXT);
      const result=[];
      let node;
      while((node=walker.nextNode()))result.push(node);
      return result;
    };
    function locate(item){
      const match=Array.from(article.querySelectorAll('mark[data-ids]')).find(
        m=>m.dataset.ids.split(' ').includes(String(item.id)));
      if(match){
        match.scrollIntoView({block:'center',behavior:'smooth'});
        match.classList.add('spotlight');
        setTimeout(()=>match.classList.remove('spotlight'),2000);
      }
    }
    function render(){
      // Rebuild only the markers. Do not replace headings, glossary links or images.
      for(const mark of article.querySelectorAll('mark[data-ids]'))mark.replaceWith(document.createTextNode(mark.textContent));
      article.normalize();
      const spans=state.items.filter(i=>i.start>=0).map(i=>({
        item:i,start:offsets[i.start],end:offsets[i.start]+i.quote.length
      }));
      let base=0;
      const seen=new Set();
      for(const node of nodes()){
        const end=base+node.length;
        const active=spans.filter(s=>s.start<end&&s.end>base);
        if(active.length){
          const cuts=new Set([base,end]);
          active.forEach(s=>{cuts.add(Math.max(base,s.start));cuts.add(Math.min(end,s.end));});
          const points=Array.from(cuts).sort((a,b)=>a-b);
          const fragment=document.createDocumentFragment();
          for(let k=1;k<points.length;k++){
            const a=points[k-1],b=points[k],piece=node.data.slice(a-base,b-base);
            const matches=active.filter(s=>s.start<b&&s.end>a).map(s=>s.item);
            if(!matches.length){fragment.append(document.createTextNode(piece));continue;}
            const mark=$('mark','personal',piece);
            const fill=matches.find(m=>m.color);
            if(fill)mark.style.backgroundColor=colorOf(fill.color);
            if(matches.some(m=>m.note))mark.classList.add('has-note');
            mark.dataset.ids=matches.map(m=>m.id).join(' ');
            mark.title=matches.map(m=>m.note||'Đánh dấu màu '+nameOf(m.color).toLowerCase()).join(' · ');
            if(!seen.has(matches[0].id)&&!node.parentElement.closest('[data-meaning]')){
              mark.tabIndex=0;mark.setAttribute('role','button');seen.add(matches[0].id);
            }
            fragment.append(mark);
          }
          node.replaceWith(fragment);
        }
        base=end;
      }
      list.textContent='';
      document.getElementById('note-count').textContent='('+state.items.length+')';
      if(!state.items.length)list.append($('p','fine','Chưa có ghi chú trong bài này.'));
      for(const item of state.items){
        const row=$('div','margin-row');
        row.style.borderColor=colorOf(item.color);
        const quote=$('p','selection-quote',item.quote);
        row.append(quote);
        if(item.note)row.append($('p','meaning-text',item.note));
        if(item.start<0)row.append($('p','fine','Đoạn gốc đã thay đổi. Ghi chú vẫn được giữ ở đây.'));
        else row.append(btn('Tới đoạn đã chọn','Tới đoạn',()=>locate(item),'note-link'));
        row.append(btn('Sửa ghi chú hoặc màu','Sửa',()=>editNote(item),'note-link'));
        if(window.PS?.pref.tools?.flash)row.append(btn('Tạo flashcard','Tạo flashcard',()=>window.K.card(item.note?item.quote:'',item.note||item.quote),'note-link'));
        list.append(row);
      }
    }
    function clear(){
      window.getSelection().removeAllRanges();floats.hidden=true;selection=null;
    }
    async function save(item,op='save',dialog=null){
      if(busy)return;
      busy=true;
      clear();
      const previous=article.getBoundingClientRect().top;
      const fields={grade:data.grade,num:data.num,csrf:data.csrf,revision:state.revision,op,
        id:item.id||0,version:item.version||0,note:item.note||'',color:item.color||''};
      fields.quote=item.quote;fields.start=item.start;
      status.textContent='';
      try{
        const result=window.Sync57?await Sync57.send('notes',fields):await post('/notes',fields);
        window.Sync57?.keep('margin.'+data.grade+'.'+data.num+'.'+item.start,null);
        if(result.queued){if(dialog)dialog.close();PS.toast(result.message);return}
        state=result;render();
        if(dialog)dialog.close();
        if(previous<0)window.scrollBy(0,article.getBoundingClientRect().top-previous);
        document.querySelectorAll('.note-toast').forEach(t=>t.remove());
        const toast=$('div','note-toast',op==='save'?'Đã lưu vào ghi chú riêng.':'Đã xóa đánh dấu.');
        toast.setAttribute('role','status');document.body.append(toast);
        setTimeout(()=>toast.remove(),1800);
      }catch(err){
        status.textContent=err.message;
        if(dialog)dialog.body.querySelector('.note-error').textContent=err.message;
        else if(op==='save')editNote(item,err.message);
      }finally{busy=false;}
    }
    function editNote(item,error=''){
      clear();
      let color=item.color||'';
      const d=modal(item.id?'Sửa ghi chú':'Thêm ghi chú');
      const quote=$('div','selection-quote',item.quote);
      const area=$('textarea');area.maxLength=1500;area.value=item.note||'';
      const scratch='margin.'+data.grade+'.'+data.num+'.'+item.start;
      if(window.Sync57?.local('restore',true)){
        area.value=Sync57.local(scratch,area.value);
        area.oninput=()=>Sync57.keep(scratch,area.value);
      }
      area.placeholder='Viết điều bạn muốn nhớ…';
      area.setAttribute('aria-label','Ghi chú riêng');
      const colors=$('div','note-colors');
      const refresh=()=>{
        for(const b of colors.children)b.setAttribute('aria-pressed',String(b.dataset.color===color));
        quote.style.backgroundColor=color?colorOf(color):'';
      };
      for(const [name,hex,label] of swatches){
        const b=swatch(label,hex,()=>{color=name;refresh();});
        b.dataset.color=name;colors.append(b);
      }
      const none=btn('Bỏ màu','Bỏ màu',()=>{color='';refresh();},'clear-color');
      none.dataset.color='';colors.append(none);
      const warning=$('div','note-error',error);
      d.body.append(quote,colors,area,warning);
      refresh();
      if(item.id)d.actions.append(btn('Xóa ghi chú và màu','Xóa',()=>{
        if(window.confirm('Xóa ghi chú và màu của đoạn này?'))save(item,'delete',d);
      },'btn small'));
      d.actions.append(btn('Lưu ghi chú','Lưu',()=>{
        if(!color&&!area.value.trim()){
          warning.textContent='Hãy chọn màu hoặc viết ghi chú.';area.focus();return;
        }
        save({...item,color,note:area.value},'save',d);
      },'btn red small'));
      d.show();area.focus();
    }
    function openMark(e){
      if(e.type==='keydown'&&!['Enter',' '].includes(e.key))return;
      const mark=e.target.closest('mark[data-ids]');
      if(!mark||!window.getSelection().isCollapsed)return;
      const term=mark.closest('[data-meaning]');
      if(term&&e.type==='keydown')return;
      e.preventDefault();
      const ids=mark.dataset.ids.split(' ');
      const items=state.items.filter(i=>ids.includes(String(i.id)));
      if(items.length===1&&!term){editNote(items[0]);return;}
      const d=modal('Chọn chú thích');
      if(term)d.body.append(btn('Xem nghĩa','Giải nghĩa · '+term.textContent,()=>{d.close();definition(term);},'note-link'));
      for(const item of items)d.body.append(btn('Mở ghi chú',item.quote+' · '+(item.note||nameOf(item.color)),
        ()=>{d.close();editNote(item);},'note-link'));
      d.show();
    }
    article.addEventListener('click',openMark);
    article.addEventListener('keydown',openMark);
    for(const [name,hex,label] of swatches){
      floats.append(swatch('Tô '+label.toLowerCase(),hex,()=>{
        if(selection)save({...selection,color:name});
      }));
    }
    floats.append(btn('Sao chép','Sao chép',async()=>{
      try{await navigator.clipboard.writeText(selection.quote);PS.toast('Đã sao chép.');clear()}catch{PS.toast('Dùng chức năng sao chép của trình duyệt.')}
    }),btn('Lưu trích đoạn','Lưu vào sổ tay',async()=>{
      if(selection){const r=await PS.post('star',{source:'clip/'+data.grade+'/'+data.num+'/'+selection.start,quote:selection.quote,keep:1});
      if(r){PS.toast('Đã lưu vào sổ tay.');clear()}}
    }));
    if(window.PS?.pref.tools?.flash)floats.append(btn('Tạo flashcard','Tạo flashcard',()=>{if(selection){window.K.card('',selection.quote);clear()}}));
    if(document.getElementById('mini5'))floats.append(btn('Hỏi Newton','Hỏi Newton',()=>{if(selection){PS.ask(selection.quote);clear()}}));
    floats.append(btn('Thêm ghi chú riêng','+ Ghi chú',()=>{
      if(selection)editNote(selection);
    },'add-note'),btn('Bỏ chọn','×',clear,'drop-selection'));
    function selected(){
      if(busy||document.querySelector('.study-dialog[open]'))return;
      const sel=window.getSelection();
      if(!sel.rangeCount||sel.isCollapsed||!article.contains(sel.getRangeAt(0).commonAncestorContainer)){
        if(!floats.contains(document.activeElement)){floats.hidden=true;selection=null;}
        return;
      }
      const range=sel.getRangeAt(0);
      const before=document.createRange();before.selectNodeContents(article);
      before.setEnd(range.startContainer,range.startOffset);
      const raw=range.toString(),quote=raw.trim();
      if(!quote||Array.from(quote).length>1200){
        floats.hidden=true;selection=null;
        if(quote)status.textContent='Chọn tối đa 1.200 ký tự một lần.';
        return;
      }
      const start=Array.from(before.toString()+raw.slice(0,raw.indexOf(quote))).length;
      if(!plain.startsWith(quote,offsets[start]))return;
      status.textContent='';
      selection={quote,start};
      const r=range.getBoundingClientRect();
      floats.hidden=false;
      const size=floats.getBoundingClientRect();
      floats.style.left=Math.max(6,Math.min(innerWidth-size.width-6,r.left+r.width/2-size.width/2))+'px';
      const top=r.top-size.height-12;
      floats.style.top=Math.max(6,Math.min(innerHeight-size.height-12,top<10?r.bottom+12:top))+'px';
    }
    function schedule(){
      clearTimeout(timer);
      timer=setTimeout(selected,100);
    }
    document.addEventListener('selectionchange',schedule);
    article.addEventListener('pointerup',schedule);
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!floats.hidden)clear();});
    window.addEventListener('resize',schedule);
    window.addEventListener('scroll',()=>{if(!floats.hidden)schedule();},{passive:true});
    render();
    const target=location.hash.match(/^#note-(\d+)$/);
    if(target){
      const item=state.items.find(i=>i.id===Number(target[1]));
      if(item&&item.start>=0)document.fonts.ready.then(()=>locate(item));
      else status.textContent='Không định vị được đoạn đã lưu sau khi bài thay đổi.';
    }
  }
  const meta=document.getElementById('margins');
  if(meta)notebook(meta);
})();

(()=>{
 const form=document.querySelector('.admin-main button[value="preview"]')?.form;
 if(!form)return;
 const feedback=document.createElement('small');
 feedback.setAttribute('role','status');form.prepend(feedback);
 let timer,pending=false,done=false,version=0;
 const schedule=()=>{
   form.dataset.dirty='1';feedback.textContent='Đang soạn…';version++;
   clearTimeout(timer);timer=setTimeout(save,3000);
 };
 const save=async()=>{
   if(pending||done)return;
   pending=true;const n=version;
   let result=await PS.post('autosave',Object.fromEntries(new FormData(form)),false,'/admin');
   feedback.textContent=result?'Đã tự lưu bản nháp · '+new Date().toLocaleTimeString('vi-VN'):'Chưa tự lưu. Hãy lưu nháp trước khi rời trang.';
   pending=false;if(n!==version&&!done){clearTimeout(timer);timer=setTimeout(save,3000)}
 };
 form.addEventListener('input',schedule);
 form.addEventListener('change',schedule);
 for(const box of form.querySelectorAll('.edit-paper'))new MutationObserver(schedule).observe(box,{subtree:true,childList:true,attributes:true,characterData:true});
 form.addEventListener('submit',e=>{if(!e.defaultPrevented){done=true;clearTimeout(timer);form.dataset.dirty=''}});
})();
