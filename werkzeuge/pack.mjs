// Packt die Welt in eine einzige HTML-Datei, die ohne Server und ohne Internet startet.
import fs from 'fs';import path from 'path';
const [,,site,three,ziel,...liz]=process.argv;let h=fs.readFileSync(site+'/index.html','utf8');const b=p=>fs.readFileSync(p).toString('base64'),js=t=>'data:text/javascript;base64,'+Buffer.from(t).toString('base64');
const imp={three:js(fs.readFileSync(three,'utf8'))};for(const f of fs.readdirSync(site+'/js'))imp['dorf/'+f]=js(fs.readFileSync(`${site}/js/${f}`,'utf8').replace(/from '\.\//g,"from 'dorf/"));
const D=[...fs.readdirSync(site),...fs.readdirSync(site+'/tex').map(f=>'tex/'+f)].filter(f=>/\.(webp|png|jpg|json)$/.test(f));
const shim=`<script>{const alt=window.fetch.bind(window),art={webp:'image/webp',png:'image/png',jpg:'image/jpeg',json:'application/json'};window.fetch=async(u,o)=>{const e=typeof u==='string'&&document.getElementById('datei-'+u);if(!e)return alt(u,o);const s=atob(e.textContent),a=new Uint8Array(s.length);for(let i=0;i<a.length;i++)a[i]=s.charCodeAt(i);e.remove();return new Response(a,{headers:{'content-type':art[u.split('.').pop()]}})};}</script>`;
const im=/<script type="importmap">.*?<\/script>/s,mm='<script type="module" src="js/main.js"></script>';if(!im.test(h)||!h.includes(mm))throw 1;
h=h.replace(im,()=>`<script type="importmap">${JSON.stringify({imports:imp})}</script>`).replace(mm,()=>D.map(f=>`<script type="text/plain" id="datei-${f}">${b(path.join(site,f))}</script>`).join('\n')+'\n'+shim+`\n<script type="module">import 'dorf/main.js';</script>`);
if(liz.length)h=h.replace(/<!DOCTYPE html>/i,m=>m+'\n<!--\n'+liz.map(f=>fs.readFileSync(f,'utf8').replace(/^\ufeff/,'').replace(/--+/g,'—').trim()).join('\n\n==========\n\n')+'\n-->');
fs.writeFileSync(ziel,h);console.log((h.length/1048576).toFixed(1)+' MiB',D.length,Object.keys(imp).join(' '));
