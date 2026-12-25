const needCard=n=>{const u=me(),mine=u&&n.by===u.name,a=n.status==='open'&&u&&!mine?`<button class="btn sm" data-need="offer" data-id="${n.id}">Offer a book</button>`:n.status==='offered'&&mine?`<button class="btn sm" data-need="got" data-id="${n.id}">Confirm receipt</button>`:'';
 return `<div class="card" style="margin-bottom:.8rem"><span class="pill ${n.status==='open'?'s-pending':''}">${n.status}</span>${n.demo?' <span class="demo-pill">DEMO DATA</span>':''}<h3 style="margin-top:.4rem">${esc(n.title)}</h3><p class="muted">${esc(n.author)} · ${esc(n.cat)} · requested by ${esc(n.by)}</p><p>${esc(n.reason)}</p>${n.donor?`<p class="ok">Offered by ${esc(n.donor)}: ${esc(n.offer)}</p>`:''}${a}</div>`};
document.addEventListener('click',e=>{const a=e.target.closest('[data-need]');if(!a)return;if(!requireLogin())return;const ns=D('needs'),n=ns.find(x=>x.id===+a.dataset.id);
 if(a.dataset.need==='got'){n.status='received';W('needs',ns);toast('Marked as received. Thank you!');return rerender()}
 const m=modal('Offer a book',`<form id="of" novalidate>${F('book','Title of the book you will donate')}<button class="btn">Send offer</button></form>`);
 $('#of').onsubmit=ev=>{ev.preventDefault();const d=check(ev.target,{book:[V.req]});if(!d)return;n.status='offered';n.offer=d.book;n.donor=me().name;W('needs',ns);m.remove();toast('Offer sent to '+n.by);rerender()}});
PAGES.donate = async () => {
  const u = me();

  $('#app').innerHTML = `
    <div class="wrap sec">
      <h1>Donate a book</h1>

      <p class="muted" style="margin-bottom:1.2rem">
        Two ways to give: list a free book, or answer a student's request.
      </p>

      <div class="split">
        <div>
          <h2>Direct donation</h2>
          ${u ? bookForm('Donate') : empty(
            'Log in to list a book',
            'Free listings are linked to your name.',
            'login.html',
            'Log in'
          )}
        </div>

        <div>
          <h2>Need-based donation</h2>
          <div class="card">
            <p>Students post the books they need.</p>
            <a class="btn" href="need-requests.html">
              Browse book requests
            </a>
          </div>
        </div>
      </div>

      <h2 style="margin-top:2rem">Incoming donation requests</h2>
      <div id="incoming-donation-requests">
        <p>Loading requests...</p>
      </div>

      <h2 style="margin-top:2rem">Free books available now</h2>
      <div class="grid" id="free"></div>
    </div>
  `;

  if (u) bindBookForm('Donate');

  const f = D('books').filter(
    b => b.type === 'Donate' && b.avail
  );

  $('#free').innerHTML = f.length
    ? f.map(card).join('')
    : empty('No free books right now', 'Be the first to list one.');

  const target = $('#incoming-donation-requests');

  if (!u) {
    target.innerHTML = empty(
      'Log in to see requests',
      'Donors can manage incoming requests here.',
      'login.html',
      'Log in'
    );
    return;
  }

  try {
    const result = await API.get(
      '/donations/requests?box=incoming'
    );

    const requests = result.items || [];

    target.innerHTML = requests.length
      ? requests.map(donationRequestCard).join('')
      : empty(
          'No incoming requests',
          'Donation requests will appear here.'
        );

  } catch (error) {
    target.innerHTML = `<p>${esc(error.message)}</p>`;
  }
};
PAGES.needs=()=>{const u=me(),ns=D('needs');$('#app').innerHTML=`<div class="wrap sec"><h1>Book requests</h1><p class="muted" style="margin-bottom:1rem">Students ask for the books they need. Donors offer a match, and the student confirms receipt.</p><div class="split"><div>${ns.length?ns.map(needCard).join(''):empty('No requests yet','When a student asks for a book it will appear here.')}</div>${u?`<form id="nf" class="card" novalidate><h2>Request a book</h2>${F('title','Book title')}${F('author','Author')}${SEL('cat','Category',CATS)}${F('reason','Why do you need it?','textarea')}<button class="btn">Submit request</button></form>`:empty('Log in to request a book','','login.html','Log in')}</div></div>`;
 if(u)$('#nf').onsubmit=e=>{e.preventDefault();const d=check(e.target,{title:[V.req],author:[V.req],cat:[V.req],reason:[V.req,V.min(15)]});if(!d)return;ns.unshift({id:Date.now(),title:d.title,author:d.author,cat:d.cat,reason:d.reason,by:u.name,status:'open'});W('needs',ns);toast('Request posted');rerender()}};
