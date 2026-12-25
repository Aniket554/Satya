// Smoke test: constructed Hinglish/English rows (bolewara, CC-BY-4.0) vs frozen detector. Not evidence; read-only on detector.
const fs=require('fs'),path=require('path');const {analyse}=require('../../../src/engine.js');
const t=fs.readFileSync(path.join(__dirname,'constructed_87.csv'),'utf8').replace(/^\uFEFF/,'');
const rows=[];let row=[],cur='',q=false;for(let i=0;i<t.length;i++){const c=t[i];if(q){if(c=='"'){if(t[i+1]=='"'){cur+='"';i++}else q=false}else cur+=c}else if(c=='"')q=true;else if(c==','){row.push(cur);cur=''}else if(c=='\n'||c=='\r'){if(c=='\r'&&t[i+1]=='\n')i++;row.push(cur);cur='';if(row.length>1)rows.push(row);row=[]}else cur+=c}
rows.shift();const s={};let miss=[],fa=[];
for(const r of rows){const [id,text,lab,lang]=r;const a=analyse(text);const flag=a.level!=='low';const k=lab+'/'+lang;s[k]=s[k]||{n:0,flag:0};s[k].n++;if(flag)s[k].flag++;
 if(lab==='scam'&&!flag)miss.push(id+' '+text.slice(0,90));if(lab==='ok'&&flag)fa.push(id+' '+text.slice(0,90));}
console.log(JSON.stringify(s));console.log('MISSED scams:',miss.length);miss.forEach(x=>console.log(' ',x));console.log('FALSE alarms:',fa.length);fa.forEach(x=>console.log(' ',x));
