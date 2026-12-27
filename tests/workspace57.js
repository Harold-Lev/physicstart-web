/* Browser regression on the disposable local Workspace fixture, model sample0. */
(async()=>{
 if(!['127.0.0.1','localhost'].includes(location.hostname)||!window.Desk57)throw Error('Only for local WSGI fixture');
 const check=(v,label)=>{if(!v)throw Error(label)};
 const $=s=>document.querySelector(s),pause=()=>new Promise(ok=>setTimeout(ok,80));
 for(let i=0;i<60&&!frames[1]?.Commands57;i++)await pause();
 check(frames.length===2,'split');
 const note=frames[1].document.querySelector('textarea');
 const d=new DataTransfer();d.setData('text/plain','Drag 57');
 note.dispatchEvent(new DragEvent('drop',{dataTransfer:d,bubbles:true,cancelable:true}));
 check(note.value.endsWith('Drag 57'),'drag and drop');
 $('#swap57').click();check(note.isConnected&&note.value.endsWith('Drag 57'),'draft after swap');
 const grip=$('#grip57'),old=grip.getAttribute('aria-valuenow');
 grip.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft',bubbles:true}));
 check(old!==grip.getAttribute('aria-valuenow'),'keyboard split');
 document.body.dispatchEvent(new KeyboardEvent('keydown',{ctrlKey:true,key:'k',code:'KeyK',bubbles:true}));
 const input=$('#palette57 input');check($('#palette57').open,'shortcut');
 input.value='may tinh';input.dispatchEvent(new Event('input'));
 check($('.list57 button').innerText.includes('Máy tính'),'Vietnamese search');
 $('#palette57').close();
 for(let k of ['calc','graph','pad','flash'])Desk57.open(Route57.href(k),k);
 check(frames.length===6,'tab count');
 Desk57.next();
 return 'PASS split / drag / draft / keyboard / palette / tabs';
})()
