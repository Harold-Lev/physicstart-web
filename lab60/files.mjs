import {catalog as C} from './catalog.mjs'
import {empty,limits,valid,connect,find} from './scene.mjs'
const check=b=>{if(!b)throw Error('Tệp .physlab sai cấu trúc hoặc vượt giới hạn.')}
const num=n=>Number.isFinite(n)&&Math.abs(n)<=1e16
const plain=x=>x&&typeof x==='object'&&!Array.isArray(x)
const str=(x,n)=>typeof x==='string'&&x.length<=n
function scan(a,d=0){
 check(d<12)
 if(a&&typeof a==='object')for(let k of Object.keys(a)){
 check(!['__proto__','constructor','prototype'].includes(k));scan(a[k],d+1)}
 else if(typeof a==='number')check(num(a))
}
export function validate(s){
 check(plain(s)&&plain(s.e)&&Array.isArray(s.o)&&s.o.length<=80&&Array.isArray(s.links)&&s.links.length<=180&&num(s.t)&&s.t>=0&&Number.isSafeInteger(s.seed)&&Number.isSafeInteger(s.next)&&s.next>0&&s.next<1e9)
 for(let k of Object.keys(s.e))check(Object.hasOwnProperty.call(limits,k))
 for(let k in limits)valid(k,s.e[k])
 let ids=new Set()
 for(let o of s.o){
 check(plain(o)&&Number.isInteger(o.k)&&C[o.k]&&Number.isInteger(o.i)&&o.i>0&&o.i<s.next&&!ids.has(o.i)&&plain(o.s)&&plain(o.p)&&plain(o.d)&&typeof o.fixed==='boolean'&&typeof o.locked==='boolean')
 ids.add(o.i)
 if(o.ui!==undefined){
 check(plain(o.ui))
 const ranges={scale62:[.01,4],flag:[.001,5],zoom:[.3,4],span:[.02,40],tap:[0,1],hooks:[0,1],parent:[1,1e9],dx:[-100,100],dy:[-100,100],da:[-50,50],hole:[0,12],convex:[0,1],material:[0,2],color:[0,4],sticky:[0,1],low:[0,1],fluid:[.00001,10],drag:[0,100],periods:[0,100],zero:[-20000,20000],channel:[0,2],tape:[0,1],stop:[0,1],discs:[1,3],lift:[0,1],couple:[0,1],guide:[0,2],ref:[-1e4,1e4],weld:[1,1e9],wx:[-100,100],wy:[-100,100],tare:[-1e6,1e6],stroke:[0,1],fill:[.00001,1000],slide:[0,1],probeX:[-50,50],probeY:[-50,50],redX:[-50,50],redY:[-50,50],blackX:[-50,50],blackY:[-50,50]}
 for(let [k,v] of Object.entries(o.ui))check(Object.hasOwnProperty.call(ranges,k)&&num(v)&&v>=ranges[k][0]&&v<=ranges[k][1]&&(!['material','color','discs','hole','channel','parent','periods','weld'].includes(k)||Number.isInteger(v)))
 }
 check(o.unit===undefined||str(o.unit,24))
 check(Object.keys(o).every(k=>['ui','p','k','s','d','warn','locked','fixed','i','unit'].includes(k)))
 check(Object.entries(o.s).every(([k,v])=>k==='blown'||k==='fired'?typeof v==='boolean':num(v)))
 check(Object.entries(o.d).every(([k,v])=>k==='_free'?typeof v==='boolean':num(v)))
 check(Object.keys(o.s).every(k=>['fired','v','z','W','u','i','E','T','Q','V','pressure','flux','n','expected','count','prev','enter','width','hit','period','cross','t','blown','roll','cycles','turn','travel'].includes(k)))
 if(o.s.n!==undefined)check(Number.isInteger(o.s.n)&&o.s.n>=0&&o.s.n<=1000000)
 if(o.s.V!==undefined)check(o.s.V>0)
 check(Object.keys(o.d).every(k=>/^[a-zA-Z_][a-zA-Z0-9_]{0,19}$/.test(k)))
 for(let k in C[o.k].values)valid(k,o.p[k])
 check(Object.keys(o.p).length===Object.keys(C[o.k].values).length)
 for(let b of [o.s,o.d])check(Object.keys(b).length<=64&&Object.values(b).every(v=>num(v)||typeof v==='boolean'))
 check(o.warn===undefined||str(o.warn,300))
 }
 let draft={...s,links:[]}
 for(let l of s.links){check(Array.isArray(l)&&l.length===4);connect(draft,find(s,l[0]),find(s,l[2]),l[1],l[3])}
 if(s.routes!==undefined){
 check(plain(s.routes)&&Object.keys(s.routes).length<=180)
 for(let [k,r] of Object.entries(s.routes))check(s.links.some(l=>l.join('.')===k)&&Array.isArray(r)&&r.length===2&&r.every(v=>num(v)&&Math.abs(v)<=1e5))
 }
 return {...(s.routes?{routes:s.routes}:{}),o:s.o,links:draft.links,t:s.t,next:s.next,seed:s.seed,e:s.e}
}
export function decode(raw){
 check(typeof raw==='string'&&raw.length<=4000000&&new Blob([raw]).size<=4000000)
 let f=JSON.parse(raw);scan(f)
 check(f.schema==='physlab'&&f.version===1&&str(f.name,90)&&str(f.note,6000)&&Array.isArray(f.view)&&f.view.length===3&&f.view.every(num)&&f.view[2]>=5&&f.view[2]<=600&&Array.isArray(f.data)&&f.data.length<=5000)
 for(let r of f.data)check(plain(r)&&Object.keys(r).length<=10&&str(r.run,80)&&num(r.t)&&Object.entries(r).every(([k,v])=>k==='run'||num(v)&&/^(t|[1-9][0-9]{0,8}\.[a-zA-Z0-9_]{1,20})$/.test(k)))
 if(f.flags!==undefined)check(Array.isArray(f.flags)&&f.flags.length<=16&&f.flags.every(v=>Number.isInteger(v)&&v>=0&&v<=15))
 if(f.channels!==undefined)check(Array.isArray(f.channels)&&f.channels.length<=8&&f.channels.every(v=>typeof v==='string'&&/^[1-9][0-9]{0,8}\.[a-zA-Z0-9_]{1,20}$/.test(v)))
 if(f.speed!==undefined)check([.1,.25,.5,1,2,5,10].includes(f.speed))
 if(f.history62!==undefined){
  check(Array.isArray(f.history62)&&f.history62.length<=5)
  f.history62=f.history62.map(m=>{check(num(m.at)&&m.at>=0&&Array.isArray(m.view)&&m.view.length===3&&m.view.every(num)&&m.view[2]>=5&&m.view[2]<=600);return {scene:validate(m.scene),at:m.at,view:m.view}})
 }
 f.scene=validate(f.scene);if(f.start)f.start=validate(f.start)
 return f
}
export function disk(owner){
 if(!/^[0-9a-f]{32}$/.test(owner))throw Error('Cần phiên đăng nhập hợp lệ')
 let ready=new Promise((ok,no)=>{let r=indexedDB.open('physlab60-'+owner,1);r.onupgradeneeded=()=>r.result.createObjectStore('files');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)})
 return async (op,key,file)=>{
 let db=await ready
 return new Promise((ok,no)=>{
 let t=db.transaction('files',['get','getAllKeys'].includes(op)?'readonly':'readwrite'),a=t.objectStore('files')
 let req=op==='put'?a.put(decode(JSON.stringify(file)),key):op==='getAllKeys'?a.getAllKeys():a[op](key)
 t.oncomplete=()=>ok(req.result);t.onabort=()=>no(Error('Không lưu được. Kiểm tra dung lượng.'))})
 }
}
export function download(blob,n){let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=n;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}
