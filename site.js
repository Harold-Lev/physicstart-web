'use strict';
document.addEventListener('submit',event=>{
  const message=event.submitter?.dataset.confirm;
  if(message && !window.confirm(message)) event.preventDefault();
},true);
const csv=document.getElementById('csvfile');
if(csv)csv.addEventListener('change',async()=>{
  const file=csv.files[0], target=csv.form.elements.namedItem('raw');
  target.value='';
  if(!file)return;
  if(file.size>600000){alert('Tệp quá lớn. Hãy chia nhỏ CSV.');return;}
  try {target.value=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());}
  catch {alert('Hãy lưu lại CSV ở định dạng UTF-8.');}
});
const form=document.getElementById('compose');
if(form){
  const box=form.elements.namedItem('ask'), log=document.getElementById('messages');
  const recent=document.getElementById('recent'), statusLine=document.getElementById('status');
  const scroll=()=>{log.scrollTop=log.scrollHeight;};
  const sendButton=form.querySelector('button[type=submit]');
  let busy=false;
  scroll();
  document.fonts.ready.then(scroll);
  async function send(record){
    if(busy||(!record&&!box.value.trim()))return;
    const body=new URLSearchParams(new FormData(form));
    if(record)body.set('record',record);
    busy=true;
    sendButton.disabled=true;
    box.readOnly=true;
    statusLine.textContent='Newton đang đọc…';
    try{
      const r=await fetch('/chat',{method:'POST',credentials:'same-origin',body});
      const data=await r.json();
      if(!r.ok)throw Error(data.error||'Không gửi được tin nhắn.');
      recent.insertAdjacentHTML('beforeend',data.html);
      while(recent.childElementCount>data.limit)recent.firstElementChild.remove();
      document.getElementById('versions').innerHTML=data.choices;
      box.value='';
      statusLine.textContent='';
      scroll();
    }catch(e){
      statusLine.textContent=e instanceof SyntaxError?'Hãy tải lại trang và kiểm tra đăng nhập.':e.message;
    }finally{
      busy=false;sendButton.disabled=false;box.readOnly=false;box.focus({preventScroll:true});
    }
  }
  form.addEventListener('submit',e=>{e.preventDefault();send();});
  box.addEventListener('keydown',e=>{
    if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();send();}
  });
  document.querySelector('.classroom').addEventListener('click',async e=>{
    const b=e.target.closest('button');
    if(!b)return;
    if(b.classList.contains('copy')){
      const p=b.parentElement.querySelector('p');
      try {await navigator.clipboard.writeText(p.innerText);b.textContent='Đã chép';}
      catch {window.getSelection().selectAllChildren(p);b.textContent='Chọn Sao chép';}
    }else if(b.dataset.text&&!busy){box.value=b.dataset.text;send();}
    else if(b.dataset.record){send(b.dataset.record);}
  });
}
