const ACT={accept:(r,b)=>{r.status=r.kind==='borrow'?'active':'accepted';if(r.kind==='borrow')r.due=Date.now()+r.days*864e5;if(b)b.avail=false},reject:r=>{r.status='rejected'},ret:(r,b)=>{r.status='returned';if(b)b.avail=true},hand:r=>{r.status='completed'}};
function reqCard(r){const b=D('books').find(x=>x.id===r.bookId)||{title:'Removed book',col:'#64748B',cat:'Other'},u=me(),inc=r.to===u.name,a=[];
 if(inc&&r.status==='pending')a.push(['accept','Accept',''],['reject','Reject','ghost']);
 if(inc&&r.status==='active')a.push(['ret','Confirm return','']);
 if(r.kind==='donate'&&r.status==='accepted')a.push(['hand',inc?'Mark handed over':'Confirm receipt','']);
 if(!inc&&r.status==='pending')a.push(['sim','Simulate owner accepting','ghost']);
 return `<div class="card req">${cover(b)}<div><h3>${esc(b.title)}${r.demo?' <span class="demo-pill">DEMO DATA</span>':''}</h3><p class="muted">${r.kind==='donate'?'Donation':'Borrow'} request ${inc?'from '+esc(r.from):'to '+esc(r.to)} on ${fmt(r.date)}</p>${r.msg?`<p>“${esc(r.msg)}”</p>`:''}${r.kind==='borrow'?`<p><i class="fa-regular fa-calendar"></i> ${r.due?`Return by <b>${fmt(r.due)}</b>`:`${r.days} days requested`}</p>`:''}<span class="pill s-${r.status}">${r.status}</span></div><div class="acts">${a.map(x=>`<button class="btn sm ${x[2]}" data-act="${x[0]}" data-id="${r.id}">${x[1]}</button>`).join('')}</div></div>`}
document.addEventListener('click',e=>{const a=e.target.closest('[data-act]');if(!a)return;const rs=D('reqs'),bs=D('books'),r=rs.find(x=>x.id===+a.dataset.id),b=bs.find(x=>x.id===r.bookId);
 ACT[a.dataset.act==='sim'?'accept':a.dataset.act](r,b);W('reqs',rs);W('books',bs);toast(a.dataset.act==='reject'?'Request rejected':'Request updated');rerender()});
const sect=(t,l,e)=>`<h2 style="margin-top:1.5rem">${t}</h2>${l.length?l.map(reqCard).join(''):empty(e)}`;
PAGES.borrow = async () => {
  if (!requireLogin()) return;

  $('#app').innerHTML = '<p>Loading requests...</p>';

  try {
    const incoming = await API.get(
      '/borrow/requests?box=incoming'
    );

    const outgoing = await API.get(
      '/borrow/requests?box=outgoing'
    );

    console.log('Incoming:', incoming);
    console.log('Outgoing:', outgoing);

    $('#app').innerHTML = `
      <div class="wrap sec">
        <h1>Borrowing</h1>
        <h2>Incoming Requests</h2>
        <pre>${esc(JSON.stringify(incoming, null, 2))}</pre>

        <h2>Outgoing Requests</h2>
        <pre>${esc(JSON.stringify(outgoing, null, 2))}</pre>
      </div>
    `;
  } catch (error) {
    $('#app').innerHTML = `
      <p>Error: ${esc(error.message)}</p>
    `;
  }
};
PAGES.requests=()=>{if(!requireLogin())return;const u=me(),all=D('reqs').filter(r=>r.to===u.name||r.from===u.name);
 const T={Incoming:r=>r.to===u.name,Sent:r=>r.from===u.name,Borrowing:r=>r.kind==='borrow',Donation:r=>r.kind==='donate',Accepted:r=>['active','accepted'].includes(r.status),Rejected:r=>r.status==='rejected',Completed:r=>['returned','completed'].includes(r.status)},cur=TAB.requests||'Incoming',l=all.filter(T[cur]);
 $('#app').innerHTML=`<div class="wrap sec"><h1>My requests</h1><div class="tabs" role="tablist">${Object.keys(T).map(t=>`<button class="tab ${t===cur?'on':''}" role="tab" data-tab="${t}">${t} (${all.filter(T[t]).length})</button>`).join('')}</div>${l.length?l.map(reqCard).join(''):empty('Nothing here yet',`No ${cur.toLowerCase()} requests.`,'explore.html','Explore books')}</div>`};

 // Display borrow requests
function borrowCard(r, incoming = false) {
  return `
    <div class="card req">
      <div>
        <h3>${esc(r.title || 'Book')}</h3>
        <p>${esc(r.msg || '')}</p>
        <p>Requested for ${r.days} days</p>
        <p>Status: ${esc(r.status)}</p>
      </div>

      <div class="acts">
        ${incoming && r.status === 'pending' ? `
          <button class="btn sm"
            data-borrow-act="accept"
            data-id="${r.id}">
            Accept
          </button>

          <button class="btn sm ghost"
            data-borrow-act="reject"
            data-id="${r.id}">
            Reject
          </button>
        ` : ''}
      </div>
    </div>
  `;
}

function borrowSection(title, items, incoming = false) {
  return `
    <h2>${title}</h2>
    ${items.length
      ? items.map(r => borrowCard(r, incoming)).join('')
      : '<p>No requests found.</p>'}
  `;
}

function recordCard(r, canConfirm = false) {
  return `
    <div class="card req">
      <div>
        <h3>${esc(r.title || 'Book')}</h3>
        <p>Book ID: ${r.bookId}</p>
        <p>Borrower ID: ${r.borrowerId}</p>
        <p>Due date: ${esc(r.due || 'Not available')}</p>

        <span class="pill s-${r.status}">
          ${esc(r.status)}
        </span>
      </div>

      <div class="acts">
        ${canConfirm && r.status === 'active' ? `
          <button class="btn sm"
            data-record-return="${r.id}">
            Confirm Return
          </button>
        ` : ''}
      </div>
    </div>
  `;
}

// Borrowing page
PAGES.borrow = async () => {
  if (!requireLogin()) return;

  try {
    const incoming = await API.get(
      '/borrow/requests?box=incoming'
    );

    const outgoing = await API.get(
      '/borrow/requests?box=outgoing'
    );

    const lenderRecords = await API.get(
      '/borrow/records?role=lender'
    );

    const borrowerRecords = await API.get(
      '/borrow/records?role=borrower'
    );

    $('#app').innerHTML = `
      <div class="wrap sec">
        <h1>Borrowing</h1>

        ${borrowSection(
          'Incoming Requests',
          incoming.items.filter(r => r.status === 'pending'),
          true
        )}

        ${borrowSection(
          'Sent Requests',
          outgoing.items
        )}

        <h2>Books Lent</h2>
        ${
          lenderRecords.items.length
            ? lenderRecords.items.map(r => recordCard(r, true)).join('')
            : '<p>No books lent yet.</p>'
        }

        <h2>Books Borrowed</h2>
        ${
          borrowerRecords.items.length
            ? borrowerRecords.items.map(r => recordCard(r, false)).join('')
            : '<p>No books borrowed yet.</p>'
        }
      </div>
    `;

  } catch (error) {
    toast(error.message);
  }
};

// Confirm book return
document.addEventListener('click', async e => {
  const btn = e.target.closest('[data-record-return]');
  if (!btn) return;

  const id = btn.dataset.recordReturn;
  btn.disabled = true;

  try {
    await API.post(`/borrow/records/${id}/return`, {});
    toast('Book return confirmed');
    await PAGES.borrow();
  } catch (error) {
    toast(error.message);
    btn.disabled = false;
  }
});