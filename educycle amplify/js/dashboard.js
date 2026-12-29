PAGES.dashboard = async () => {
    if (!requireLogin()) return;

    const u = me();

    $('#app').innerHTML = `
        <div class="wrap sec">
            <h1>Welcome back, ${esc(u.name)}</h1>
            <p class="muted">Loading your EduCycle dashboard...</p>
        </div>
    `;

    try {
        const [
            summary,
            catalogue,
            borrowRequests,
            sentDonations,
            receivedDonations
        ] = await Promise.all([
            API.get('/dashboard'),
            API.get('/books?per_page=50'),
            API.get('/borrow/requests?box=incoming'),
            API.get('/donations/requests'),
            API.get('/donations/requests?box=incoming')
        ]);

        const books = catalogue.items || [];

        // My listed books: only the current user's listings.
        const mine = books.filter(b =>
    Number(b.ownerId) === Number(u.id)
);

        const pendingBorrow = (borrowRequests.items || [])
            .filter(r => r.status === 'pending');

        const pendingDonation = (receivedDonations.items || [])
            .filter(r => r.status === 'pending');

        const pendingSentDonation = (sentDonations.items || [])
            .filter(r => r.status === 'pending');

        const borrowed = summary.active_borrowings || [];
        const lentBooks = summary.lent || [];
        const upcoming = summary.upcoming_returns || [];

        // Recently viewed IDs are currently saved in this browser.
        // The book information itself is taken from the Flask catalogue.
        const viewedIds = DB.get('viewed', []);
        const recentlyViewed = viewedIds
            .map(id => books.find(b => Number(b.id) === Number(id)))
            .filter(Boolean);

        // Combine incoming and outgoing donation requests.
        const donationActivity = [
            ...(receivedDonations.items || []).map(r => ({
                ...r,
                direction: 'Incoming'
            })),
            ...(sentDonations.items || []).map(r => ({
                ...r,
                direction: 'Sent'
            }))
        ].sort((a, b) =>
            new Date(b.date || 0) - new Date(a.date || 0)
        );

        const bookLink = b => `
            <a href="book-details.html?id=${b.id}">
                <b>${esc(b.title)}</b>
            </a>
            <span class="muted"> — ${esc(b.author)}</span>
        `;

        const box = (title, items, emptyMessage) => `
            <section class="card box">
                <h3>${title}</h3>
                ${
                    items.length
                        ? `<ul>${items.map(item => `<li>${item}</li>`).join('')}</ul>`
                        : `<p class="muted">${emptyMessage}</p>`
                }
            </section>
        `;

        $('#app').innerHTML = `
            <div class="wrap sec">
                <h1>Welcome back, ${esc(u.name)}</h1>
                <p class="muted">
                    Here is what is happening with your books.
                </p>

                <div class="stats">
                    <div class="card">
                        <strong>${Number(summary.books_listed || 0)}</strong>
                        Books listed
                    </div>
                    <div class="card">
                    <strong>${pendingBorrow.length + pendingDonation.length + pendingSentDonation.length}</strong>
                        Pending requests
                    </div>
                    <div class="card">
                        <strong>${borrowed.length}</strong>
                        Active borrowings
                    </div>
                    <div class="card">
                        <strong>${donationActivity.length}</strong>
                        Donation activity
                    </div>
                </div>

                <div class="boxes">

                    ${box(
                        'My Listed Books',
                        mine.map(b => `
                            ${bookLink(b)}
                            <p class="muted">
                                ${esc(b.type)} · ${esc(b.status)}
                            </p>
                        `),
                        'You have not listed any books yet. <a href="lend-book.html">List a book</a>.'
                    )}

                    ${box(
                        'Pending Borrow Requests',
                        pendingBorrow.map(r => `
                            <b>${esc(r.from)}</b> wants
                            ${esc(r.title)}
                            <p>Duration: ${Number(r.days)} days</p>
                            <button class="btn sm"
                                data-accept="${r.id}">
                                Accept
                            </button>
                            <button class="btn sm ghost"
                                data-reject="${r.id}">
                                Reject
                            </button>
                        `),
                        'No borrowing requests waiting for you.'
                    )}

                    ${box(
                        'Borrowed Books',
                        borrowed.map(r => `
                            ${bookLink(r)}
                            <p class="muted">Due: ${fmt(r.due)}</p>
                        `),
                        'You are not borrowing any books.'
                    )}

                    ${box(
                        'Books I Have Lent',
                        lentBooks.map(r => `
                            ${bookLink(r)}
                            <p class="muted">Due: ${fmt(r.due)}</p>
                            <button class="btn sm"
                                data-return="${r.id}">
                                Confirm return
                            </button>
                        `),
                        'You have not lent any books currently.'
                    )}

                    ${box(
                        'Upcoming Return Dates',
                        upcoming.map(r => `
                            ${bookLink(r)}
                            <p class="muted">
                                Due: ${fmt(r.due)}
                            </p>
                        `),
                        'No upcoming returns.'
                    )}

                    ${box(
                        'Donation Activity',
                        donationActivity.map(r => `
                            <b>${r.direction === 'Incoming'
                                ? 'Incoming request'
                                : 'Request sent'}</b>
                            — ${esc(r.title)}
                            <p class="muted">
                                ${r.direction === 'Incoming'
                                    ? `Requested by ${esc(r.from)}`
                                    : 'Your donation request'}
                                · Status: ${esc(r.status)}
                            </p>

                            ${
                                r.direction === 'Incoming' &&
                                r.status === 'pending'
                                    ? `
                                        <button class="btn sm"
                                            data-donation-action="accept"
                                            data-id="${r.id}">
                                            Accept
                                        </button>
                                        <button class="btn sm ghost"
                                            data-donation-action="reject"
                                            data-id="${r.id}">
                                            Reject
                                        </button>
                                    `
                                    : r.direction === 'Incoming' &&
                                      r.status === 'accepted'
                                        ? `
                                            <button class="btn sm"
                                                data-donation-action="complete"
                                                data-id="${r.id}">
                                                Mark completed
                                            </button>
                                        `
                                        : ''
                            }
                        `),
                        'No donation requests or activity yet. <a href="donate.html">Donate a book</a>.'
                    )}

                    ${box(
                        'Recently Viewed',
                        recentlyViewed.map(b => bookLink(b)),
                        'Books you open will appear here.'
                    )}

                </div>
            </div>
        `;

        // Borrow request actions.
        document.querySelectorAll('[data-accept]').forEach(btn => {
            btn.onclick = async () => {
                btn.disabled = true;
                try {
                    await API.post(
                        `/borrow/requests/${btn.dataset.accept}/accept`,
                        {}
                    );
                    toast('Borrow request accepted');
                    await PAGES.dashboard();
                } catch (error) {
                    toast(error.message || 'Request failed', 'err');
                    btn.disabled = false;
                }
            };
        });

        document.querySelectorAll('[data-reject]').forEach(btn => {
            btn.onclick = async () => {
                btn.disabled = true;
                try {
                    await API.post(
                        `/borrow/requests/${btn.dataset.reject}/reject`,
                        {}
                    );
                    toast('Borrow request rejected');
                    await PAGES.dashboard();
                } catch (error) {
                    toast(error.message || 'Request failed', 'err');
                    btn.disabled = false;
                }
            };
        });

        // Lender confirms that a borrowed book has been returned.
        document.querySelectorAll('[data-return]').forEach(btn => {
            btn.onclick = async () => {
                btn.disabled = true;
                try {
                    await API.post(
                        `/borrow/records/${btn.dataset.return}/return`,
                        {}
                    );
                    toast('Return confirmed');
                    await PAGES.dashboard();
                } catch (error) {
                    toast(error.message || 'Return failed', 'err');
                    btn.disabled = false;
                }
            };
        });

        // Donation request actions.
        document.querySelectorAll('[data-donation-action]').forEach(btn => {
            btn.onclick = async () => {
                const action = btn.dataset.donationAction;
                const id = btn.dataset.id;
                btn.disabled = true;

                try {
                    await API.post(
                        `/donations/requests/${id}/${action}`,
                        {}
                    );
                    toast(
                        action === 'complete'
                            ? 'Donation marked completed'
                            : `Donation request ${action}ed`
                    );
                    await PAGES.dashboard();
                } catch (error) {
                    toast(error.message || 'Donation action failed', 'err');
                    btn.disabled = false;
                }
            };
        });

    } catch (error) {
        console.error('Dashboard loading failed:', error);

        $('#app').innerHTML = `
            <div class="wrap sec">
                <h1>Dashboard</h1>
                <p class="muted">
                    Unable to load your dashboard.
                </p>
                <button class="btn" onclick="PAGES.dashboard()">
                    Try again
                </button>
            </div>
        `;

        toast(error.message || 'Dashboard error', 'err');
    }
};

PAGES.profile=()=>{if(!requireLogin())return;const u=me(),bs=D('books'),rs=D('reqs'),n=[bs.filter(b=>b.owner===u.name).length,rs.filter(r=>r.from===u.name&&['active','returned'].includes(r.status)).length,rs.filter(r=>r.kind==='donate'&&r.to===u.name&&r.status==='completed').length+bs.filter(b=>b.owner===u.name&&b.type==='Donate').length];
 $('#app').innerHTML=`<div class="wrap sec"><div class="card prof"><div class="avatar">${u.pic?`<img src="${u.pic}" alt="Profile picture">`:esc(u.name.split(' ').map(w=>w[0]).join('').slice(0,2))}</div><div style="flex:1"><h1 style="font-size:1.8rem">${esc(u.name)}</h1><p class="muted"><i class="fa-solid fa-location-dot"></i> ${esc(u.loc||'No location set')} · ${esc(u.type)}</p><p style="margin:.6rem 0">${esc(u.about||'Add a short bio so others know who they are sharing with.')}</p><button class="btn sm" id="ed">Edit profile</button></div></div>
 <div class="stats">${[['Books listed',n[0]],['Books borrowed',n[1]],['Books donated',n[2]]].map(s=>`<div class="card"><strong>${s[1]}</strong>${s[0]}</div>`).join('')}</div></div>`;
 $('#ed').onclick=()=>{const m=modal('Edit profile',`<form id="pf" novalidate>${F('name','Full name','text',`value="${esc(u.name)}"`)}${F('loc','Location','text',`value="${esc(u.loc)}"`)}${F('about','About me','textarea')}<div class="fg"><label for="pic">Profile picture (under 200 KB)</label><input id="pic" name="pic" type="file" accept="image/*"></div><button class="btn">Save changes</button></form>`);$('#about').value=u.about||'';
  $('#pf').onsubmit=e=>{e.preventDefault();const d=check(e.target,{name:[V.req,V.min(3)],loc:[V.req]});if(!d)return;const f=$('#pic').files[0],go=pic=>{const us=D('users'),x=us.find(y=>y.email===u.email),old=x.name;Object.assign(x,{name:d.name,loc:d.loc,about:d.about});if(pic)x.pic=pic;
   if(old!==d.name){[['books',['owner']],['reqs',['from','to']],['needs',['by','donor']]].forEach(([k,ks])=>{const a=D(k);a.forEach(i=>ks.forEach(p=>{if(i[p]===old)i[p]=d.name}));W(k,a)})}
   if(!W('users',us))return;m.remove();toast('Profile updated');rerender()};
   if(f){if(f.size>2e5)return toast('Picture must be under 200 KB','err');const r=new FileReader();r.onload=()=>go(r.result);r.readAsDataURL(f)}else go()}}};
PAGES.admin=()=>{const u=me();if(!u||u.role!=='admin')return void($('#app').innerHTML=`<div class="wrap sec">${empty('Admins only','Log in with admin@educycle.test to see this demo page.',R+'login.html','Log in')}</div>`);
 const us=D('users'),bs=D('books'),rs=D('reqs'),rp=D('reports'),cur=TAB.admin||'Users',tw=(h,rows)=>`<div class="card tw"><table><thead><tr>${h.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${rows.join('')||`<tr><td colspan="${h.length}" class="muted">Nothing to show.</td></tr>`}</tbody></table></div>`,bt=(k,l)=>`<button class="btn sm ghost" data-adm="${k}">${l}</button>`;
 const V2={Users:()=>tw(['Name','Email','Type','Status',''],us.map(x=>`<tr><td>${esc(x.name)}</td><td>${esc(x.email)}</td><td>${esc(x.type)}</td><td>${x.status}</td><td>${x.role==='admin'?'':bt('user:'+x.email,x.status==='suspended'?'Reactivate':'Suspend')}</td></tr>`)),Listings:()=>tw(['Title','Owner','Type','Status',''],bs.map(b=>`<tr><td>${esc(b.title)}</td><td>${esc(b.owner)}</td><td>${b.type}</td><td>${b.avail?'Available':'Unavailable'}</td><td>${bt('book:'+b.id,'Remove')}</td></tr>`)),Reports:()=>tw(['Report','Book ID','Reported by','Status',''],rp.map(r=>`<tr><td>${esc(r.text)}</td><td>${r.book}</td><td>${esc(r.by)}</td><td>${r.open?'Open':'Resolved'}</td><td>${r.open?bt('rep:'+r.id,'Resolve'):''}</td></tr>`))};
 $('#app').innerHTML=`<div class="wrap sec"><h1>Admin dashboard</h1>${modePanel()}<div class="stats">${[[us.length,'Registered users'],[bs.length,'Total books'],[rs.filter(r=>r.status==='active').length,'Active borrowings'],[rs.filter(r=>r.kind==='donate'&&r.status==='completed').length,'Completed donations'],[rs.filter(r=>r.status==='pending').length,'Pending requests']].map(s=>`<div class="card"><strong>${s[0]}</strong>${s[1]}</div>`).join('')}</div><div class="tabs">${Object.keys(V2).map(t=>`<button class="tab ${t===cur?'on':''}" data-tab="${t}">Manage ${t.toLowerCase()}</button>`).join('')}</div>${V2[cur]()}</div>`};
document.addEventListener('click',e=>{const a=e.target.closest('[data-adm]');if(!a)return;const[k,id]=a.dataset.adm.split(':');
 if(k==='user'){const us=D('users'),x=us.find(u=>u.email===id);x.status=x.status==='suspended'?'active':'suspended';W('users',us)}
 if(k==='book')W('books',D('books').filter(b=>b.id!==+id));
 if(k==='rep'){const rp=D('reports');rp.find(r=>r.id===+id).open=false;W('reports',rp)}
 toast('Updated');rerender()});

const modePanel=()=>{const live=MODE()==='live',m=live?'live':'demo';return `<section class="card modepanel"><div class="row" style="margin:0;justify-content:space-between;align-items:center"><div><h2 style="margin:0">Platform mode: ${live?'Live':'Demo'} <span class="dot ${m}" title="${m} mode active"></span></h2><p class="muted">${live?'Visitors see only real, user-submitted listings. Sample data is hidden.':'Visitors see sample books, users and transactions, labelled DEMO DATA.'}</p></div><div class="row" style="margin:0"><button class="btn" data-mode="${live?'demo':'live'}">Switch to ${live?'Demo':'Live'} Mode</button><button class="btn ghost" data-mode="reset">Reset demo data</button></div></div><ul class="muted" style="margin-top:.8rem"><li>Status: ${live?(LIVE_BACKEND_READY?'Live backend connected':'Live Mode is read-only. Flask API and MySQL are not connected.'):'Demo storage active. Activity stays separate from live data.'}</li><li>Active data namespace: <code>educycle_${m}_*</code></li></ul><p class="muted"><i class="fa-solid fa-shield-halved"></i> Demonstration control only. The mode and the admin sign-in are stored in this browser, so anyone with developer tools can change them. In production the Flask backend must authenticate admins, store the mode and enforce data separation.</p></section>`};
const confirmBox=(title,msg,label,fn)=>{const m=modal(title,`<p>${msg}</p><div class="row"><button class="btn" id="go">${label}</button><button class="btn ghost" id="no">Cancel</button></div>`);$('#no').onclick=()=>m.remove();$('#go').onclick=()=>{m.remove();fn()}};
document.addEventListener('click',e=>{const a=e.target.closest('[data-mode]');if(!a)return;
 if(me()?.role!=='admin')return toast('Only administrators can change the platform mode.','err');const t=a.dataset.mode;
 if(t==='reset')return confirmBox('Reset demo data','This deletes all demo activity and restores the original sample data. Live data is not touched.','Reset demo data',()=>{DemoService.reset();toast('Demo data restored');layout();rerender()});
 const live=t==='live';
 confirmBox(`Switch to ${live?'Live':'Demo'} Mode?`,live?'Visitors will see only real, user-submitted listings and sample data will be hidden. Borrowing, lending and donating stay switched off until the Flask backend is connected.':'Visitors will see clearly labelled sample data and can test every workflow. Nothing entered in Demo Mode is real.',`Switch to ${live?'Live':'Demo'} Mode`,()=>{if(me()?.role!=='admin')return;DB.set('mode',t);toast(`Switched to ${live?'Live':'Demo'} Mode`);layout();rerender()})});
