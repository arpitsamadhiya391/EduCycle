/* Demo data layer. localStorage is NOT secure or permanent; swap D/W for fetch() calls to a Flask API later. */
window.PAGES={};const TAB={};
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=t=>new Date(t).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'});
/* ---- Platform mode + data services. FRONTEND DEMO ONLY: in production the Flask backend must store the mode, authenticate admins and enforce data separation. ---- */
const LIVE_BACKEND_READY=false; // flip only after Flask auth + MySQL are connected and tested
const API_BASE='/api';          // future Flask API root
const KEY=(m,k)=>`educycle_${m}_${k==='reqs'?'requests':k}`;
const raw=(key,d)=>{try{const v=localStorage.getItem(key);return v?JSON.parse(v):d}catch(e){return d}};
const put=(key,v)=>{try{localStorage.setItem(key,JSON.stringify(v));return true}catch(e){toast('Storage is full. Use a smaller image.','err');return false}};
const DB={mode:()=>raw('educycle_platform_mode','demo')==='live'?'live':'demo',key:k=>k==='me'?'educycle_session':k==='mode'?'educycle_platform_mode':KEY(DB.mode(),k),get:(k,d)=>raw(DB.key(k),d),set:(k,v)=>put(DB.key(k),v)};
const MODE=()=>API.state.ready?API.state.mode:DB.mode(),liveLocked=()=>MODE()==='live'&&!LIVE_BACKEND_READY;
const CATS=['Engineering','Medical','Science','Mathematics','Competitive Exams','Literature','School Books','Other'];
const ICON={Engineering:'gears',Medical:'stethoscope',Science:'flask',Mathematics:'square-root-variable','Competitive Exams':'trophy',Literature:'feather','School Books':'school',Other:'layer-group'};
const bk=(id,title,author,cat,type,owner,cond,col,av=true)=>({id,title,author,cat,type,owner,cond,col,avail:av,loc:'Bhopal',added:Date.now()-id*864e5,desc:`A well-used copy of ${title} by ${author}, shared so another student can learn from it. Notes are minimal and pages are intact.`});
const day=864e5,usr=(name,email,type,role='user')=>({name,email,type,role,status:'active',loc:'Bhopal',about:'Community member who believes books should keep travelling.'});
const SEED={
books:[bk(1,'Introduction to Algorithms','T. H. Cormen','Engineering','Borrow','Riya Verma','Good','#14213D'),bk(2,"Gray's Anatomy for Students",'R. Drake','Medical','Lend','Karan Mehta','Like new','#9F1239'),bk(3,'Concepts of Physics','H. C. Verma','Science','Donate','Aarav Sharma','Fair','#0E7490'),bk(4,'Higher Engineering Mathematics','B. S. Grewal','Mathematics','Borrow','Neha Joshi','Good','#7C3AED'),bk(5,'Quantitative Aptitude','R. S. Aggarwal','Competitive Exams','Donate','Karan Mehta','Good','#B45309'),bk(6,'Wings of Fire','A. P. J. Abdul Kalam','Literature','Lend','Aarav Sharma','Like new','#16A34A'),bk(7,'NCERT Chemistry Class 12','NCERT','School Books','Donate','Pooja Singh','Fair','#BE185D'),bk(8,'Engineering Mechanics','S. Timoshenko','Engineering','Borrow','Neha Joshi','Good','#334155',false),bk(9,'Biology','N. Campbell','Science','Lend','Riya Verma','Good','#15803D'),bk(10,'The Discovery of India','J. Nehru','Literature','Borrow','Neha Joshi','Fair','#1D4ED8')],
users:[usr('Aarav Sharma','demo@educycle.test','Student'),usr('Riya Verma','riya@educycle.test','Lender'),usr('Neha Joshi','neha@educycle.test','Lender'),usr('Karan Mehta','karan@educycle.test','Donor'),usr('Pooja Singh','pooja@educycle.test','Student')],
reqs:[{id:1,bookId:6,kind:'borrow',from:'Riya Verma',to:'Aarav Sharma',days:14,status:'pending',date:Date.now()-day,msg:'Preparing for my literature exam.'},{id:2,bookId:3,kind:'donate',from:'Pooja Singh',to:'Aarav Sharma',days:0,status:'pending',date:Date.now()-2*day,msg:'I cannot afford this book this semester.'},{id:3,bookId:4,kind:'borrow',from:'Aarav Sharma',to:'Neha Joshi',days:21,status:'active',date:Date.now()-12*day,due:Date.now()+9*day,msg:'For semester 3 maths.'}],
needs:[{id:1,title:'Organic Chemistry',author:'Morrison & Boyd',cat:'Science',reason:'First-year pharmacy student; the new edition is too expensive for me.',by:'Pooja Singh',status:'open'},{id:2,title:'GATE Computer Science Guide',author:'Made Easy',cat:'Competitive Exams',reason:'Preparing for GATE while working part-time.',by:'Neha Joshi',status:'open'}],
reports:[{id:1,text:'Cover photo does not match the book',book:8,by:'Riya Verma',open:true}]};
const ADMIN={name:'Admin',email:'admin@educycle.test',type:'Admin',role:'admin',status:'active',loc:'',about:'Demo administrator (frontend only, not real authorization).'};
Object.values(SEED).forEach(a=>a.forEach(x=>x.demo=true));
const DemoService={mode:'demo',get:k=>raw(KEY('demo',k),SEED[k]),set(k,v){if(Array.isArray(v))v.forEach(x=>x.demo=true);return put(KEY('demo',k),v)},reset(){[...Object.keys(SEED),'wish','viewed'].forEach(k=>localStorage.removeItem(KEY('demo',k)))}};
const LiveService={mode:'live',
 get:k=>raw(KEY('live',k),[]).filter(x=>!x.demo), // demo records are never shown as live
 set(k,v){if(!LIVE_BACKEND_READY){toast('Live Mode is read-only until the Flask backend is connected.','err');return false}
  if(Array.isArray(v)&&v.some(x=>x.demo)){console.error('Blocked: demo records cannot enter live storage');return false}return put(KEY('live',k),v)}};
 // Future: get -> fetch(API_BASE+'/'+k,{credentials:'include'}); set -> POST/PUT. The server must enforce auth, mode and separation.
const SVC=()=>MODE()==='live'?LiveService:DemoService,D=k=>k==='books'&&API.state.ready?API.state.books:SVC().get(k),W=(k,v)=>SVC().set(k,v);
const empty=(t,m,href,label)=>`<div class="empty card"><i class="fa-regular fa-folder-open"></i><h3>${t}</h3><p class="muted">${m}</p>${href?`<a class="btn sm" href="${href}">${label}</a>`:''}</div>`;
