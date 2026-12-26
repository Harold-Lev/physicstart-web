const assert=require('node:assert/strict'),{rate,plan,day,at,preview}=require('../flash.js'),{rows}=require('../csv52.js');
const t=Date.UTC(2026,11,25,16,59,59)/1000;
assert.equal(day(t+1),day(t)+1);assert.equal(at(day(t+1)),t+1);
let c=rate({},1,t);assert.equal(c.due,t+600);assert.equal(c.miss,1);assert.equal(c.count,1);
c=rate(c,3,t+601);assert.equal(c.due,t+1+2*86400);assert.equal(c.gap,2);
assert.deepEqual([1,2,3,4].map(k=>plan(c,k,t).gap),[0,3,4,6]);
const arr=preview(rows('bo_the,mat_truoc,mat_sau\nĐo,"A,B","C""D"\nĐo,"A,B","C""D"\nĐo,X,'),[]);
assert.equal(arr[0].body.back,'C"D');assert.equal(arr[1].error,'Thẻ trùng');assert(arr[2].error);
console.log('PASS schedule UTC+7, review progression, CSV preview, duplicates, validation');
