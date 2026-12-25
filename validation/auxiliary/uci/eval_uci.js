// Exploratory, off-domain English benchmark: UCI SMS Spam Collection vs frozen detector. Read-only on detector.
const fs=require('fs'),path=require('path');
const {analyse}=require('../../../src/engine.js');
const root=path.join(__dirname,'../../..');
const dev=new Set();
for(const f of ['train.tsv','samples.tsv','nepali.tsv','rewrites.tsv','sach_templates.tsv'])
  for(const l of fs.readFileSync(path.join(root,'eval',f),'utf8').split(/\r?\n/)){const i=l.indexOf('\t');if(i>0)dev.add(l.slice(i+1).trim().toLowerCase())}
const rows=fs.readFileSync(path.join(__dirname,'SMSSpamCollection'),'utf8').split(/\r?\n/).filter(Boolean).map(l=>{const i=l.indexOf('\t');return[l.slice(0,i),l.slice(i+1)]});
let overlap=0;const c={spam:{n:0,hit:0,high:0},ham:{n:0,hit:0,high:0}};const fa=[];const tac={};
for(const[l,t]of rows){if(dev.has(t.trim().toLowerCase()))overlap++;
 const r=analyse(t);const lvl=r.level||r.verdict||r.risk;const flag=lvl&&lvl!=='low';
 c[l].n++;if(flag)c[l].hit++;if(lvl==='high')c[l].high++;
 if(l==='ham'&&flag&&fa.length<15)fa.push(t.slice(0,110));
 if(l==='spam'&&flag)for(const x of(r.tactics||r.findings||[]))tac[x.id||x.tactic||x]=(tac[x.id||x.tactic||x]||0)+1;}
const wil=(k,n)=>{const z=1.96,p=k/n,d=1+z*z/n,m=(p+z*z/2/n)/d,h=z*Math.sqrt(p*(1-p)/n+z*z/4/n/n)/d;return[(m-h).toFixed(3),(m+h).toFixed(3)]};
console.log('overlap with dev data:',overlap);
console.log('spam flagged',c.spam.hit,'/',c.spam.n,wil(c.spam.hit,c.spam.n),'high',c.spam.high);
console.log('ham flagged',c.ham.hit,'/',c.ham.n,wil(c.ham.hit,c.ham.n),'high',c.ham.high);
console.log('tactics on flagged spam',JSON.stringify(tac));console.log('false alarm examples:',fa);
