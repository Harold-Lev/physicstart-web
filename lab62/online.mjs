import {$,api,esc,notice,run,click,select,packet,root,base,exportFile} from './common.mjs'
import {copy} from '../lab60/scene.mjs'
import {validate} from '../lab60/files.mjs'
import {paint} from '../lab60/render.mjs'
import {fit} from './paint.mjs'
import {ready} from '../lab60/sprites.mjs'
const post=(op,f={})=>api('cloud.'+op,f,true)
export async function limits(){
 const {settings:s}=await post('list')
 $('quota62').innerHTML=`<details class="box62"><summary>Đồng bộ và chia sẻ · Hạn mức</summary><p>Hai tùy chọn độc lập. Lưu trên thiết bị luôn hoạt động. Cả hai dùng chung các hạn mức dưới đây.</p>
 <label>Đồng bộ thủ công<select id="syncOn">${select([[0,'Tắt'],[1,'Bật']],+s.sync)}</select></label>
 <label>Chia sẻ liên kết<select id="shareOn">${select([[0,'Tắt'],[1,'Bật']],+s.share)}</select></label>
 <label>Mỗi tài khoản (KiB)<input type="number" id="per62" value="${s.user}"></label>
 <label>Toàn hệ thống (KiB)<input type="number" id="total62" value="${s.total}"></label>
 <button id="limits62">Lưu hạn mức</button></details>`
 click('limits62',async()=>{await post('limits',{sync:$('syncOn').value,share:$('shareOn').value,user:$('per62').value,total:$('total62').value});notice('Đã lưu cấu hình.')})
}
function compact(f){
 const s=copy(f.scene)
 s.o=s.o.map(({i,k,p,ui,fixed,locked})=>({i,k,p,ui,fixed,locked,s:{},d:{}}));s.t=0
 return validate(JSON.parse(JSON.stringify(s)))
}
const link=token=>location.origin+'/?p=lab&mode=shared#'+token
async function picture(el,s){
 const c=$(el)
 let draw=()=>paint(c,s,fit(s,c.clientWidth,c.clientHeight),[],[],{},false,{},true)
 draw();await ready();draw()
}
export async function shared(saveCopy){
 root.innerHTML='<p>Đang kiểm tra liên kết…</p>'
 let res=await post('view',{token:location.hash.slice(1)})
 let s=validate(res.scene)
 root.innerHTML='<div class="box62 mine62"><h2>Thí nghiệm được chia sẻ · Chỉ xem</h2><canvas id="shared62"></canvas><button id="take62">Tạo bản sao của tôi</button></div>'
 await picture('shared62',s)
 click('take62',async()=>{const current=await post('view',{token:location.hash.slice(1)});await saveCopy(packet(validate(current.scene),'Bản được chia sẻ'));location.href='/?p=lab&mode=mine'})
}
export async function cloudList(saveCopy,load){
 let {settings,rows}=await post('list')
 if(!settings.sync&&!settings.share&&!rows.length)return settings
 $('cloud62').innerHTML=`<details class="box62"><summary>Bản máy chủ và liên kết · ${rows.reduce((x,r)=>x+r.bytes,0)} byte</summary><p>Chỉ gửi cấu hình khi bạn chọn lưu. Bản cục bộ, ghi chú và bảng đo vẫn ở thiết bị này.</p>${rows.map((r,i)=>`<div class="row62">${r.token?`<input readonly aria-label="Liên kết" value="${esc(link(r.token))}"><small>Hết hạn ${new Date(r.expiry*1000).toLocaleDateString('vi-VN')}</small>`:`<span>Bàn ${r.key.slice(-6)} · v${r.rev}</span>${settings.sync?`<button id="fetch${i}">Tải bản sao</button>`:''}`}<button id="remove${i}">${r.token?'Thu hồi':'Xóa trên máy chủ'}</button></div>`).join('')}</details>`
 rows.forEach((r,i)=>{
 click('remove'+i,async()=>{if(confirm('Xác nhận xóa bản máy chủ hoặc thu hồi liên kết?')){await post('delete',{key:r.key});load()}})
 click('fetch'+i,async()=>{const res=await post('get',{key:r.key});let name=await saveCopy(packet(validate(res.scene),'Bàn '+r.key.slice(-6)));localStorage.setItem(base+'meta.'+name,JSON.stringify({key:r.key,rev:res.rev}));load()})
 })
 return settings
}
export function controls(s,id,f,m,update,load){
 if(!s)return
 const row=$(id+'cloud')
 row.innerHTML=(s.sync?`<button id="${id}sync">${m.key?'Lưu đồng bộ · '+m.key.slice(-6):'Bật và lưu đồng bộ'}</button>`:'')+(s.share?`<button id="${id}link">Chia sẻ…</button>`:'')
 click(id+'sync',async()=>{
 if(!m.key&&!confirm('Lưu cấu hình này lên máy chủ? Các lần sau vẫn cần nhấn lưu.'))return
 const res=await post('save',{data:JSON.stringify(compact(f)),key:m.key||'',rev:m.rev||0})
 update(f.name,{key:res.key,rev:res.rev})
 notice(res.conflict?'Đã giữ cả hai phiên bản trên máy chủ.':'Đã lưu bản máy chủ.');load()
 })
 click(id+'link',async()=>{
 const snap=compact(f)
 row.innerHTML=`<p>Xem trước cấu hình. Mọi tài khoản có liên kết có thể xem và tạo bản sao. Đã bỏ tên, ghi chú, lịch sử, số liệu và thông tin tài khoản.</p><canvas id="${id}snapshot"></canvas><label>Hạn dùng (ngày)<select id="${id}days">${select([1,3,7,30])}</select></label><button id="${id}yes">Xác nhận chia sẻ</button><button id="${id}no">Hủy</button>`
 await picture(id+'snapshot',snap)
 click(id+'no',load)
 click(id+'yes',async()=>{
 let res=await post('share',{confirm:'yes',days:$(id+'days').value,data:JSON.stringify(snap)})
 window.prompt('Sao chép đường dẫn. Quản lý tại Bản máy chủ và liên kết.',link(res.token))
 load()
 })
 })
}
