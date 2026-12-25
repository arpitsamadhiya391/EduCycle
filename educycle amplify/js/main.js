const R=document.body.dataset.root||'',PAGE=document.body.dataset.page,GATED=['lend','donate','needs','borrow','requests','dashboard','profile','register'],
 modeBar=()=>MODE()==='live'?'<div class="modebar live"><i class="fa-solid fa-circle"></i> Live Mode: real listings only. Transactions are paused until the backend is connected.</div>':'<div class="modebar demo"><i class="fa-solid fa-flask"></i> Demo Mode: sample data for testing. Nothing here is a real listing or transaction.</div>',
 rerender=()=>{if(liveLocked()&&GATED.includes(PAGE))$('#app').innerHTML=`<div class="wrap sec">${empty('Not available in Live Mode yet','Accounts, borrowing, lending and donating need the Flask backend with real authentication and a MySQL database. They are switched off rather than faked.','explore.html','Browse real listings')}</div>`;else PAGES[PAGE]?.()};
const toast=(m,t='ok')=>{const e=document.createElement('div');e.className='toast '+t;e.textContent=m;$('#toasts').append(e);setTimeout(()=>e.remove(),3200)};
function layout(){const u=me(),pend=u?D('reqs').filter(r=>r.to===u.name&&r.status==='pending').length:0,
 L=[['index.html','Home','home'],['explore.html','Explore','explore'],['lend-book.html','Lend','lend'],['donate.html','Donate','donate'],['need-requests.html','Book requests','needs']];
 $('#nav').innerHTML=`<header class="nav"><div class="wrap bar"><a class="logo" href="${R}index.html"><i class="fa-solid fa-book-open-reader"></i>Edu<b>Cycle</b></a><button class="burger" id="burger" aria-label="Open menu"><i class="fa-solid fa-bars"></i></button><nav id="links">${L.map(l=>`<a class="${PAGE===l[2]?'on':''}" href="${R}${l[0]}">${l[1]}</a>`).join('')}${u?`<div class="dd"><button class="ddb" id="ddb" aria-haspopup="true"><i class="fa-regular fa-circle-user"></i> ${esc(u.name.split(' ')[0])}${pend?`<span class="badge" title="Pending requests">${pend}</span>`:''}</button><div class="ddm" id="ddm"><a href="${R}dashboard.html">Dashboard</a><a href="${R}my-requests.html">My requests</a><a href="${R}borrow.html">Borrowing</a><a href="${R}profile.html">Profile</a>${u.role==='admin'?`<a href="${R}admin/admin-dashboard.html">Admin</a>`:''}<button id="out">Log out</button></div></div>`:`<a class="btn sm ghost" href="${R}login.html">Log in</a><a class="btn sm" href="${R}register.html">Sign up</a>`}</nav></div></header>`;
 $('#nav').insertAdjacentHTML('beforeend',modeBar());$('#foot').innerHTML=`<footer><div class="wrap grid3"><div><h3>EduCycle</h3><p>Share a Book, Shape a Future.</p></div><div><h3>Platform</h3><a href="${R}explore.html">Explore books</a><a href="${R}lend-book.html">Lend a book</a><a href="${R}donate.html">Donate a book</a></div><div><h3>Account</h3><a href="${R}login.html">Log in</a><a href="${R}register.html">Sign up</a><a href="${R}my-requests.html">My requests</a></div></div><div class="wrap"><small>Book catalogue, impact figures and account authentication use the Flask API. Book transactions and other account features are still being connected.</small></div></footer>`}
document.addEventListener('click',e=>{
 if(e.target.closest('#burger'))$('#links').classList.toggle('open');
 if(e.target.closest('#ddb'))$('#ddm').classList.toggle('open');else if(!e.target.closest('#ddm'))$('#ddm')?.classList.remove('open');
 if(e.target.closest('#out'))logout();
 const t=e.target.closest('[data-tab]');if(t){TAB[PAGE]=t.dataset.tab;rerender()}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$$('.overlay').forEach(o=>o.remove())});
async function startEduCycle(){
 try{await API.bootstrap();}
 catch(error){console.error('EduCycle API startup failed:',error);}
 layout();rerender();
 if(!API.state.ready)toast('The backend API could not be reached. Check the Flask terminal.','err');
}
startEduCycle();
