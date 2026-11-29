const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('test/index.html','utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const nodes=new Map();
const document={getElementById(id){if(!nodes.has(id))nodes.set(id,{});return nodes.get(id)}};
const ctx=vm.createContext({document});
vm.runInContext(script,ctx);
vm.runInContext(`
sourceMem=new Map();
for(let a=0x08008000;a<0x080682C4;a++)sourceMem.set(a,0);
sourceMem.set(0x080682C3,0);
for(const [a,bytes] of [[0x08065B53,[68,73,83,65,82,77,69,68,0]],[0x0803F368,[0x53,0x5b,6,8]],[0x0804438C,[0x56,0x5b,6,8]]])bytes.forEach((v,i)=>sourceMem.set(a+i,v));
for(let a=0x08000000;a<0x08000188;a++)sourceMem.set(a,0);
result={sha256:'c8c38a6b6737e38337e5c76c5534fc55f5a87479f3addb2c92066dec15a0b424',matches:[{address:'0x08065B53',original:'DISARMED',value:'FPV'}]};
`,ctx);
vm.runInContext(`
const fixtureRecord=(t,a,d)=>{const b=[d.length,a>>>8,a&255,t,...d];b.push(-b.reduce((x,y)=>x+y,0)&255);return ':'+b.map(x=>x.toString(16).padStart(2,'0')).join('');};
const fixtureLines=[];let fixtureBase=-1;
const fixtureAddresses=Array.from(sourceMem.keys()).sort((a,b)=>a-b);
for(let i=0;i<fixtureAddresses.length;){const a=fixtureAddresses[i],base=a>>>16;if(base!==fixtureBase){fixtureLines.push(fixtureRecord(4,0,[base>>>8,base&255]));fixtureBase=base;}const d=[];while(i<fixtureAddresses.length&&fixtureAddresses[i]===a+d.length&&(fixtureAddresses[i]>>>16)===base&&d.length<16)d.push(sourceMem.get(fixtureAddresses[i++]));fixtureLines.push(fixtureRecord(0,a&65535,d));}
fixtureLines.push(fixtureRecord(1,0,[]));sourceText=fixtureLines.join(String.fromCharCode(10));
`,ctx);
for(const value of ['FPV','DISARMED1','SQUADDING QUADS','SQUADDING QUADS1','A'.repeat(17),'%d']){
vm.runInContext('result.matches[0].value='+JSON.stringify(value),ctx);
nodes.get('dryRun').onclick();
assert.match(nodes.get('dryReport').textContent,value.length>16||value.includes('%')?/^FAIL/:/^PASS/,value);
}
vm.runInContext("result.sha256='wrong'",ctx);
nodes.get('dryRun').onclick();assert.match(nodes.get('dryReport').textContent,/^FAIL/);
console.log('Browser handler regression tests passed (synthetic fixture)');

vm.runInContext("result.sha256='c8c38a6b6737e38337e5c76c5534fc55f5a87479f3addb2c92066dec15a0b424';result.matches[0].value='FPV'",ctx);
for(const address of [0x08065B53,0x0803F368,0x0804438C]){
 const previous=vm.runInContext('sourceMem.get('+address+')',ctx);
 vm.runInContext('sourceMem.set('+address+',255)',ctx);
 nodes.get('dryRun').onclick();assert.match(nodes.get('dryReport').textContent,/^FAIL: Reference mismatch/);
 vm.runInContext('sourceMem.set('+address+','+previous+')',ctx);
}
vm.runInContext('sourceMem.set(0x080682C4,0)',ctx);
nodes.get('dryRun').onclick();assert.match(nodes.get('dryReport').textContent,/^FAIL: Image extent mismatch/);
console.log('Reference corruption and storage collision rejected');

if(process.argv[2]){
 const raw=fs.readFileSync(process.argv[2]);
 const hash=require('node:crypto').createHash('sha256').update(raw).digest('hex');
 ctx.actualRaw=raw.toString('utf8');ctx.actualHash=hash;
 vm.runInContext("sourceText=actualRaw;sourceMem=parse(sourceText).mem;result.sha256=actualHash",ctx);
 for(const value of ['FPV','DISARMED1','SQUADDING QUADS','SQUADDING QUADS1']){
 vm.runInContext('result.matches[0].value='+JSON.stringify(value),ctx);
 nodes.get('dryRun').onclick();assert.match(nodes.get('dryReport').textContent,/^PASS/);console.log(value,nodes.get('dryReport').textContent);
 }
}
