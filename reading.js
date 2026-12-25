'use strict';
(()=>{
const {$,all,pref,args,make,toast,post}=PS;
document.addEventListener('click',async e=>{
  const b=e.target.closest('button[data-act],button[data-react]');if(!b)return;
  if(b.dataset.act){
    const id=b.closest('[data-thread]').dataset.thread,action=b.dataset.act;
    if(action==='remove'&&!confirm('Xóa cuộc trò chuyện này? Bản đã lưu trong sổ tay vẫn được giữ.'))return;
    const title=action==='rename'?prompt('Tên cuộc trò chuyện'):'';
    if(title===null)return;
    const r=await post('thread',{id,action,title});if(r)location.assign(r.goto);
  }else{
    const parent=b.closest('[data-mid]'),value=b.dataset.react;
    const r=await post('react',{mid:parent.dataset.mid,value});
    if(r)for(let el of parent.querySelectorAll('[data-react]'))el.setAttribute('aria-pressed',String(el.dataset.react==='star'?!!r.star:r.vote===Number(el.dataset.react)));
  }
});
const article=$('#lesson-text'),tools=$('#reader5');if(!article||!tools)return;
$('.reader h1').insertAdjacentElement('afterend',tools);
const root=document.documentElement,m=$('#margins').dataset;
function focus(on){
  document.body.classList.toggle('focus5',on);
  $('#focus5').textContent=on?'Thoát tập trung':'Tập trung';
}
focus(!!pref.focus);
$('#focus5').onclick=()=>{
  const on=!document.body.classList.contains('focus5');focus(on);post('focus',{focus:Number(on)});
  if(!on&&document.fullscreenElement)document.exitFullscreen();
};
root.style.setProperty('--readWidth',pref.width+'px');
$('.reader').parentElement.style.maxWidth=(pref.width+75)+'px';
article.style.fontSize=pref.size+'px';article.style.lineHeight=pref.line/10;
article.classList.toggle('sepia5',!!pref.sepia);
$('#style5').onclick=()=>{$('#readOptions5').hidden=!$('#readOptions5').hidden;$('#clock5').hidden=true};
$('#time5').onclick=()=>{$('#clock5').hidden=!$('#clock5').hidden;$('#readOptions5').hidden=true};
$('#full5').hidden=!document.fullscreenEnabled;
$('#full5').onclick=()=>document.fullscreenElement?document.exitFullscreen():root.requestFullscreen().catch(()=>toast('Trình duyệt không cho phép toàn màn hình.'));
document.addEventListener('fullscreenchange',()=>$('#full5').textContent=document.fullscreenElement?'Thoát toàn màn hình':'Toàn màn hình');
$('#mode5').onclick=async()=>{
 const mode=root.dataset.theme==='dark'?'light':'dark';
 if(await post('theme',{theme:mode},false,'/settings'))setMode5(mode);
};
const blocks=Array.from(article.children),saved=JSON.parse(tools.dataset.position);
const topOf=()=>tools.getBoundingClientRect().height+15;
function progress(){
  const r=article.getBoundingClientRect(),n=Math.min(100,Math.max(0,Math.floor((innerHeight-r.top)*100/Math.max(1,r.height))));
  $('#reader5 progress').value=n;$('#percent5').textContent=n+'%';return n;
}
const quoteOf=x=>x.textContent.trim().slice(0,95);
PS.position=()=>{
 let i=blocks.findIndex(b=>b.getBoundingClientRect().bottom>topOf());if(i<0)i=blocks.length-1;
 if(i<0)return {};
 return {num:m.num,grade:m.grade,percent:progress(),quote:quoteOf(blocks[i]),index:i,section:blocks.slice(0,i+1).reverse().find(b=>b.tagName==='H2')?.id||'',offset:Math.round(topOf()-blocks[i].getBoundingClientRect().top)};
};
window.addEventListener('scroll',progress,{passive:true});progress();
window.addEventListener('load',()=>document.fonts.ready.then(()=>{
 if(!location.hash&&saved.quote&&(args.has('resume')||saved.ratio<100)){
   const match=blocks[saved.index]&&quoteOf(blocks[saved.index])===saved.quote?blocks[saved.index]:blocks.find(b=>quoteOf(b)===saved.quote);
   let target=match||document.getElementById(saved.section);
   scrollBy(0,target?target.getBoundingClientRect().top-topOf()+(match?saved.offset:0):article.getBoundingClientRect().top+article.offsetHeight*saved.ratio/100-innerHeight);
 }
 progress();
}));
if($('#mini5')){
 const mini=$('#mini5');
 function open(v,save=true){
   mini.hidden=v===0;$('#bubble5').hidden=v>0;mini.classList.toggle('big5',v===2);
   $('[data-mini="2"]').textContent=v===2?'Cửa sổ':'Toàn màn hình';
   if(v)$('#messages').scrollTop=$('#messages').scrollHeight;
   if(save)post('mini',{mini:v});
 }
 const miniTop=mini.querySelector('.chat-top');
 miniTop.addEventListener('submit',async e=>{
   if(e.defaultPrevented||!e.submitter)return;
   e.preventDefault();
   const r=await post('newchat',{action:e.submitter.value,thread:miniTop.elements.thread.value});
   if(r){
     for(const x of mini.querySelectorAll('input[name=thread]'))x.value=r.thread;
     $('#recent').textContent='';$('#versions').textContent='';$('#compose textarea').value='';
     toast('Đã mở cuộc trò chuyện mới.');
   }
 });
 open(pref.mini,false);$('#bubble5').onclick=()=>open(1);
 for(const b of all('[data-mini]'))b.onclick=()=>open(b.dataset.mini==='1'?0:b.dataset.mini==='2'&&mini.classList.contains('big5')?1:Number(b.dataset.mini));
 PS.ask=quote=>{
   open(1);
   const input=$('#compose textarea');
   input.value=($('.reader h1').textContent.trim()+' · '+quote).slice(0,input.maxLength);
   const sel=$('#compose select');
   if(m.grade==='10'&&Array.from(sel.options).some(o=>o.value===m.num))sel.value=m.num;
   input.focus();
 };
}
const key='clock-'+pref.personal;
let clock={},audio=null;
try{clock=JSON.parse(sessionStorage.getItem(key)||'{}')}catch{}
const persist=()=>{try{sessionStorage.setItem(key,JSON.stringify(clock))}catch{}};
const elapsed=()=>Math.max(0,(clock.used||0)+(clock.since?Date.now()-clock.since:0));
function paint(){
 const active=!!clock.work;
 $('#run5').textContent=clock.since?'Tạm dừng':active?'Tiếp tục':'Bắt đầu';
 if(!active){$('#timer5').textContent='';return}
 let seconds=Math.floor(elapsed()/1000),label='Học',phase=0;
 if(!clock.up){
   const cycle=clock.work+clock.rest,pos=seconds%cycle,pause=pos>=clock.work;
   phase=Math.floor(seconds/cycle)*2+Number(pause);
   label=pause?'Nghỉ':'Học';seconds=(pause?cycle:clock.work)-pos;
 }
 if(phase!==clock.phase){
   if(clock.sound&&audio){let osc=audio.createOscillator(),vol=audio.createGain();vol.gain.value=.08;osc.connect(vol);vol.connect(audio.destination);osc.start();osc.stop(audio.currentTime+.4)}
   clock.phase=phase;persist();toast('Đến giờ '+label.toLowerCase()+'.');
 }
 $('#timer5').textContent=label+' '+Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');
}
function enable(){try{if(!audio)audio=new AudioContext();audio.resume()}catch{toast('Thiết bị chưa hỗ trợ âm báo.')}}
$('#sound5').checked=!!clock.sound;
$('#sound5').onchange=e=>{clock.sound=e.target.checked;if(clock.sound)enable();persist()};
$('#preset5').onchange=e=>{
 let pair=e.target.value.split(',');
 if(pair.length===2){$('#work5').value=pair[0];$('#rest5').value=pair[1]}
};
if(clock.sound)document.addEventListener('pointerdown',enable,{once:true});
if(clock.work){$('#work5').value=clock.work/60;$('#rest5').value=clock.rest/60;$('#preset5').value=clock.up?'up':'custom'}
$('#run5').onclick=()=>{
 if(clock.sound)enable();
 if(!clock.work){
   const work=Number($('#work5').value),rest=Number($('#rest5').value);
   if(!(work>=1&&work<=240&&rest>=1&&rest<=90))return toast('Học từ 1–240 phút, nghỉ từ 1–90 phút.');
   Object.assign(clock,{work:Math.round(work*60),rest:Math.round(rest*60),up:$('#preset5').value==='up',phase:0});
 }
 if(clock.since){clock.used=elapsed();clock.since=0}else clock.since=Date.now();
 persist();paint();
};
$('#reset5').onclick=()=>{clock={sound:clock.sound};persist();paint()};
$('#stop5').onclick=()=>{toast('Đã kết thúc · '+Math.floor(elapsed()/60000)+' phút');$('#reset5').click();$('#clock5').hidden=true};
paint();setInterval(paint,500);
})();
