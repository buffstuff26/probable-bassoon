const {chromium}=require('playwright');const fs=require('fs');(async()=>{const [,,mode,a,b]=process.argv;const d=JSON.parse(fs.readFileSync('tl.json'));
const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+process.cwd()+'/page.html');
await p.evaluate(d=>init(d),d);await p.evaluate(()=>Promise.all([document.fonts.load('800 50px Po'),document.fonts.load('600 50px Po')]));

const fr=mode=='list'?a.split(',').map(x=>Math.round(+x*30)):Array.from({length:b-a},(_,i)=>+a+i);
fs.mkdirSync('fr',{recursive:true});let P0='';for(const f of fr){const n='fr/'+String(f).padStart(5,'0')+'.png';fs.rmSync(n,{force:true});if(await p.evaluate(t=>draw(t),f/30)||!P0){await p.screenshot({path:n,omitBackground:true})}else fs.linkSync(P0,n);P0=n}
await br.close()})();
