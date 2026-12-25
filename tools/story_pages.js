// Writes each story as a page of its own (stories/<id>/index.html), so search engines and link previews can read it,
// and one page about the archive as a whole (records/index.html), with sitemap.xml, robots.txt and the plain text that index.html shows before its scripts load.
// The stories themselves live in index.html. Run after changing one. Usage: node tools/story_pages.js [--check]
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..'),SITE='https://iusg.lou.blue/',CHECK=process.argv.includes('--check');
const els={},el=k=>els[k]??={innerHTML:'',value:'',scrollTop:0,addEventListener(){},scrollIntoView(){}};let hc;
global.window=global;global.document={querySelector:el,querySelectorAll:()=>[],addEventListener(){},body:{classList:{toggle(){}}}};
global.addEventListener=(e,f)=>{if(e=='hashchange')hc=f};global.location={hash:''};
const app=fs.readFileSync(path.join(R,'index.html'),'utf8');
(0,eval)(fs.readFileSync(path.join(R,'viewer/data.js'),'utf8'));
(0,eval)(app.match(/<script>\n([\s\S]*?)<\/script>/)[1]+';window.X={STORIES,COVER,E,ABOUT,CATS,tabs}');
const {STORIES,COVER,E,ABOUT,CATS,tabs}=X,IDS=Object.keys(STORIES),bad=[],out={};
const show=h=>{location.hash='#'+h;hc();return{view:els['#view'].innerHTML,nav:els['#nav'].innerHTML}};
const un=s=>s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
// where a button of the app leads, as an ordinary address; up is the way back to the root
const href=(o,up)=>{if(o.tab==='stories')return up+'stories/'+(o.id?o.id+'/':'');const p=new URLSearchParams();for(const k in o)if(o[k]!=null&&!(o.tab==='home'))p.set(k,o[k]);const q=String(p);return(up||'./')+(q?'#'+q:'')};
const links=(h,up)=>h.replace(/<button([^>]*?) data-go=(?:"([^"]*)"|'([^']*)')([^>]*)>([\s\S]*?)<\/button>/g,(m,a,j,j2,b,t)=>{
  const at=(a+b).replace(/ class="([^"]*)"/,' class="b $1"');return`<a${/ class="/.test(at)?at:at+' class="b"'} href="${E(href(JSON.parse(un(j??j2)),up))}">${t}</a>`})
  .replace(/(src|srcset)="viewer\//g,`$1="${up}viewer/`);
// the app's own styles, with links standing in for its buttons
const css=app.match(/<style>([\s\S]*?)<\/style>/)[1].replace(/(^|[\s,>}+~])button(?=[\s{,:[.>])/g,'$1:is(button,:where(a.b))')+':where(a.b:not(.lk)){display:inline-block;text-decoration:none}#view a.b:not(.lk){color:inherit}';
const page=({t,d,url,img,type,nav,view,up,alt})=>`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${E(t)}</title>
<meta name="description" content="${E(d)}"><link rel="canonical" href="${url}">
<meta property="og:site_name" content="IUSG legal history"><meta property="og:type" content="${type}"><meta property="og:title" content="${E(t.replace(' | IUSG legal history',''))}"><meta property="og:description" content="${E(d)}"><meta property="og:url" content="${url}"><meta property="og:image" content="${SITE}${img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="${E(alt)}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="${up}viewer/fonts.css"><style>${css}</style></head><body class="wide"><header><h1><a class="b" href="${up}">IUSG legal history</a></h1><nav id="nav">${links(nav,up)}</nav><form id="sf" class="sf" role="search"><input name="s" type="search" placeholder="Search everything" aria-label="Search the whole site"><button>Search</button></form></header><main><div id="view">${links(view,up)}</div></main>
<script>document.getElementById('sf').addEventListener('submit',e=>{e.preventDefault();const s=new FormData(e.target).get('s').trim();if(s)location.href='${up}#'+new URLSearchParams({tab:'search',s})});const shut=x=>document.querySelectorAll('.mn[open]').forEach(d=>{if(d!==x)d.open=false});document.addEventListener('click',e=>shut(e.target.closest('.mn')));document.addEventListener('keydown',e=>{if(e.key==='Escape')shut()})</script></body></html>
`;
for(const k of IDS){const x=STORIES[k],img=`viewer/img/og/${k}.jpg`,v=show('tab=stories&id='+k);
  out[`stories/${k}/index.html`]=page({t:x.t+' | IUSG legal history',d:x.s,url:`${SITE}stories/${k}/`,img,type:'article',up:'../../',alt:'Picture for the story: '+x.t,...v})}
{const v=show('tab=stories');out['stories/index.html']=page({t:'Selected stories | IUSG legal history',d:'Stories from fifty years of student government at Indiana University: a raffled Corvette, a shantytown, a secret account, a bison and more.',url:SITE+'stories/',img:'viewer/img/og/home.jpg',type:'website',up:'../',alt:'IUSG legal history',...v})}
// one page that says what the archive holds. It names no case: many cases name students, some in complaints that were rejected,
// so search engines are told about the collection and kept out of the cases themselves (see robots.txt below)
{const go=(o,t)=>`<button class="lk" data-go="${E(JSON.stringify(o))}">${t}</button>`,n=f=>H.cases.filter(f).length,ys=H.cases.map(c=>String(c.decided).slice(0,4)).filter(y=>/^\d{4}$/.test(y)).sort(),
  opin=n(c=>c.id.startsWith('AO-')),court=n(c=>/Supreme Court/.test(c.body)),elect=H.cases.length-opin-court,sec=(t,no)=>CATS.flatMap(([,L])=>L).filter(k=>!no.includes(k)).map(k=>`<li>${go({tab:k},tabs[k])}<br>${ABOUT[k]()}</li>`).join('');
  const view=`<h2>The records of student government at Indiana University</h2><p class="doc">This archive collects the laws, court cases, bills, minutes and budgets of the Indiana University Student Government, or IUSG. Until recent years it was called the Indiana University Student Association, or IUSA. The oldest records are from 1973.</p>
<h3>Student Supreme Court cases and election complaints</h3><p class="doc">Student government has its own Supreme Court, made up of students. The archive holds ${H.cases.length} cases from ${ys[0]} to ${ys.at(-1)}: ${court} before the Student Body Supreme Court, ${elect} election complaints decided by election commissions and panels of justices, and ${opin} advisory opinions on the election rules.</p><p class="doc">They cover disputed elections, campaign rules, seats in Congress, who may spend student government’s money, and whether its laws follow its constitution. Each case has its outcome, its date where one is known, the filings we could find, and the rules it cites, worded as they stood at the time.</p><p class="doc">Some years have no case on file, and some rulings are known only from minutes. E-mail addresses, phone numbers and exhibits have been removed.</p><p class="doc">${go({tab:'cases'},'Browse the cases')} or ${go({tab:'jsr'},'read the rules of the courts')}.</p>
<h3>Everything else</h3><ul class="doc">${sec('',['cases','jsr','stories'])}<li>${go({tab:'stories'},'Selected Stories')}<br>${IDS.length} stories told from these records.</li></ul>
<p class="doc">This is an unofficial reconstruction. For the law in force, use <a href="https://iustudentgovernment.indiana.edu/">the official copies</a>.</p>`;
  out['records/index.html']=page({t:'Student Supreme Court cases, bills and minutes | IUSG legal history',d:`What the archive of Indiana University’s student government holds: ${H.cases.length} student Supreme Court cases and election complaints, ${H.bills.length} bills, constitutions, bylaws, minutes and budgets since 1973.`,url:SITE+'records/',img:'viewer/img/og/home.jpg',type:'website',up:'../',alt:'IUSG legal history',nav:show('tab=home').nav.replace(/ aria-current="true"/g,''),view});
  if(H.cases.some(c=>out['records/index.html'].includes(E(c.caption))))bad.push('records/index.html names a case')}
out['sitemap.xml']=`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${['','records/','stories/',...IDS.map(k=>`stories/${k}/`)].map(u=>`<url><loc>${SITE}${u}</loc></url>`).join('\n')}\n</urlset>\n`;
out['robots.txt']=`User-agent: *\nDisallow: /cases/\nDisallow: /data/\nDisallow: /viewer/data.js\nDisallow: /viewer/archive.js\n\nSitemap: ${SITE}sitemap.xml\n`;
// index.html: the part between the boot marks
const boot=`<!--boot--><div class="boot"><h2>IUSG legal history</h2><p class="doc">How the laws of the Indiana University Student Government came to say what they say, act by act: the Constitution, Bylaws and Standing Rules with every change we could trace, plus bills, court cases, minutes and budgets since 1973. <a href="records/">What the archive holds</a></p><h3>Selected stories</h3><ul>${IDS.map(k=>`<li><a href="stories/${k}/">${E(STORIES[k].t)}</a><br>${E(STORIES[k].s)}</li>`).join('')}</ul></div><!--/boot-->`;
if(!/<!--boot-->[\s\S]*<!--\/boot-->/.test(app))bad.push('index.html has no boot marks');
out['index.html']=app.replace(/<!--boot-->[\s\S]*<!--\/boot-->/,()=>boot);
// checks: nothing left that needs the app, every picture and every page linked to is there
const listed=app.match(/ST='([a-z ]+)'/)?.[1];if(listed!==IDS.join(' '))bad.push('the list of stories in the head of index.html is out of date: '+listed);
for(const f in out)if(/^(stories|records)\//.test(f)){const h=out[f],dir=path.dirname(f);
  if(/data-go|undefined|\[object|NaN/.test(h.slice(h.indexOf('<main>'))))bad.push(f+': something was not turned into a link');
  for(const m of h.matchAll(/(?:src|srcset|href)="([^"#]*)(?:#[^"]*)?"/g)){const u=m[1];if(!u||/^https?:/.test(u))continue;let p=path.join(dir,u);if(p.endsWith('/')||p==='.'||p==='..')p=path.join(p,'index.html');if(!(p in out)&&!fs.existsSync(path.join(R,p)))bad.push(f+': missing '+u)}
  for(const m of h.matchAll(/og:image" content="([^"]+)"/g))if(!fs.existsSync(path.join(R,m[1].slice(SITE.length))))bad.push(f+': missing preview '+m[1])}
let changed=0;for(const f in out){const p=path.join(R,f),old=fs.existsSync(p)?fs.readFileSync(p,'utf8'):null;if(old===out[f])continue;changed++;if(CHECK)bad.push(f+' is out of date');else{fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,out[f])}}
bad.slice(0,10).forEach(b=>console.log('BAD',b));console.log(`story pages ${IDS.length+2}, written ${CHECK?0:changed}, bad ${bad.length}`);process.exit(bad.length?1:0);
