
const cover = (b, big) => `<div class="cover${big ? ' big' : ''}" style="--c:${esc(b.col || '#14213D')}">${b.demo ? '<em class="demo-tag">DEMO DATA</em>' : ''}${b.img ? `<img src="${b.img}" alt="Cover of ${esc(b.title)}">` : `<i class="fa-solid fa-${ICON[b.cat] || 'book'}"></i><span>${esc(b.title)}</span>`}</div>`;

const card = b => `<article class="card book"><a href="book-details.html?id=${b.id}" aria-label="${esc(b.title)}">${cover(b)}</a><div class="bd"><span class="pill t-${b.type}">${b.type}</span><h3>${esc(b.title)}</h3><p class="muted">${esc(b.author)}</p><p class="meta"><span>${esc(b.cat)}</span><span class="${b.avail ? 'ok' : 'no'}">${b.avail ? 'Available' : 'Unavailable'}</span></p><p class="muted"><i class="fa-regular fa-user"></i> ${esc(b.owner)}</p><a class="btn sm" href="book-details.html?id=${b.id}">View Details</a></div></article>`;

function modal(title, body) {
  const m = document.createElement('div');
  m.className = 'overlay';
  m.innerHTML = `<div class="modal card" role="dialog" aria-modal="true"><button class="x" aria-label="Close">&times;</button><h2>${title}</h2>${body}</div>`;
  m.onclick = e => {
    if (e.target === m || e.target.closest('.x')) m.remove();
  };
  document.body.append(m);
  return m;
}

PAGES.home = () => {
  const bs = D('books'),
    impact = API.state.impact || {},
    rs = D('reqs'),
    done = Number(impact.borrowings_completed || 0) + Number(impact.donations_completed || 0);

  const trio = [
    ['Borrow', 'book-bookmark', 'Need a book for a few weeks? Request it and return it when you are done.', 'explore.html?type=Borrow', 'Find books to borrow'],
    ['Lend', 'handshake', 'Finished a textbook? Lend it to a student nearby and get it back.', 'lend-book.html', 'Lend a book'],
    ['Donate', 'heart', 'Give books away free to students who cannot afford them.', 'donate.html', 'Donate a book']
  ];

  $('#app').innerHTML = `
    <section class="hero">
      <div class="wrap">
        <span class="pill">Share a Book, Shape a Future.</span>
        <h1>Every Book Deserves Another Reader.</h1>
        <p>EduCycle connects students who need books with neighbours who already have them. Borrow, lend or donate, and make education reachable for everyone.</p>
        <form class="search" action="explore.html">
          <i class="fa-solid fa-magnifying-glass"></i>
          <input name="q" placeholder="Search by title, author or category" aria-label="Search books">
          <button class="btn sm">Search</button>
        </form>
        <div class="row">
          <a class="btn" href="explore.html">Explore Books</a>
          <a class="btn ghost" href="donate.html">Donate a Book</a>
        </div>
      </div>
    </section>

    <section class="wrap sec">
      <h2>Featured books</h2>
      <div class="grid">${bs.length ? bs.slice(0, 4).map(card).join('') : empty('No listings yet', 'Live Mode shows only real, user-submitted books. None have been posted.')}</div>
    </section>

    <section class="wrap">
      <h2>Browse by category</h2>
      <div class="cats">${CATS.map(c => `<a class="card cat" href="explore.html?cat=${encodeURIComponent(c)}"><i class="fa-solid fa-${ICON[c]}"></i>${c}</a>`).join('')}</div>
    </section>

    <section class="band" style="margin-top:3rem">
      <div class="wrap">
        <h2>How EduCycle works</h2>
        <div class="grid3">${[
          ['magnifying-glass', 'Find a book', 'Search by title, author or category.'],
          ['hand-holding-hand', 'Send a request', 'Tell the owner when you need it and for how long.'],
          ['book-open-reader', 'Read, then return', 'Return it on time, or accept it as a gift.']
        ].map((s, i) => `<div class="card step"><b>${i + 1}</b><i class="fa-solid fa-${s[0]}"></i><h3>${s[1]}</h3><p class="muted">${s[2]}</p></div>`).join('')}</div>
      </div>
    </section>

    <section class="wrap sec">
      <div class="grid3">${trio.map(t => `<div class="card"><i class="fa-solid fa-${t[1]}" style="color:var(--g);font-size:1.6rem"></i><h2 style="margin:.5rem 0">${t[0]}</h2><p class="muted" style="margin-bottom:1rem">${t[2]}</p><a class="btn sm ghost" href="${t[3]}">${t[4]}</a></div>`).join('')}</div>
    </section>

    <section class="wrap">
      <h2>Our impact so far</h2>
      <div class="grid3">${[
        [Number(impact.books_listed ?? bs.length), 'books on the shelf'],
        [Number(impact.members ?? 0), 'community members'],
        [bs.filter(b => b.type === 'Donate').length, 'books offered free'],
        [done, 'completed exchanges']
      ].map(i => `<div class="card impact"><strong>${i[0]}</strong>${i[1]}</div>`).join('')}</div>
    </section>

    ${MODE() === 'live' ? '' : `<section class="wrap sec">
      <h2>What students say <span class="demo-pill">DEMO DATA</span></h2>
      <div class="grid3">${[
        ['I could not afford the anatomy atlas. A donor from my city handed it over within a week.', 'Pooja S., pharmacy student'],
        ['I lent my old physics books and got them back in perfect shape.', 'Aarav S., engineering student'],
        ['Borrowing for exam month saved me thousands of rupees.', 'Neha J., B.Sc. student']
      ].map(q => `<div class="card quote"><p>“${q[0]}”</p><span class="muted">${q[1]}</span></div>`).join('')}</div>
    </section>`}
  `;
};

PAGES.explore = () => {
  const q = new URLSearchParams(location.search),
    opt = a => a.map(v => `<option>${v}</option>`).join('');

  $('#app').innerHTML = `
    <div class="wrap sec">
      <h1>Explore books</h1>
      <div class="filters card">
        <input id="q" placeholder="Search title, author or category" aria-label="Search" value="${esc(q.get('q') || '')}">
        <select id="cat" aria-label="Category"><option value="">All categories</option>${opt(CATS)}</select>
        <select id="type" aria-label="Type"><option value="">Borrow, Lend, Donate</option>${opt(['Borrow', 'Lend', 'Donate'])}</select>
        <select id="av" aria-label="Availability"><option value="">Any availability</option><option value="yes">Available</option><option value="no">Unavailable</option></select>
        <select id="sort" aria-label="Sort"><option value="new">Newest first</option><option value="az">Title A–Z</option></select>
      </div>
      <p class="muted" id="count" aria-live="polite"></p>
      <div class="grid" id="list"></div>
    </div>`;

  $('#cat').value = q.get('cat') || '';
  $('#type').value = q.get('type') || '';

  const draw = () => {
    const s = $('#q').value.toLowerCase().trim(),
      c = $('#cat').value,
      t = $('#type').value,
      a = $('#av').value;

    const l = D('books').filter(b =>
      (!s || (b.title + b.author + b.cat).toLowerCase().includes(s)) &&
      (!c || b.cat === c) &&
      (!t || b.type === t) &&
      (!a || (a === 'yes') === b.avail)
    );

    l.sort($('#sort').value === 'az'
      ? (x, y) => x.title.localeCompare(y.title)
      : (x, y) => y.added - x.added
    );

    $('#count').textContent = `${l.length} book${l.length === 1 ? '' : 's'} found`;

    $('#list').innerHTML = l.length
      ? l.map(card).join('')
      : !D('books').length
        ? empty('No listings yet', 'Live Mode shows only real, user-submitted books and none have been posted yet.')
        : empty('No books match', 'Try different keywords or clear the filters.', 'explore.html', 'Clear filters');
  };

  $$('.filters input,.filters select').forEach(e => e.oninput = draw);

  $('#list').innerHTML = '<div class="empty"><i class="fa-solid fa-spinner fa-spin"></i>Loading books…</div>';
  setTimeout(draw, 250);
};

PAGES.details = () => {
  const id = +new URLSearchParams(location.search).get('id'),
    b = D('books').find(x => x.id === id),
    u = me();

  if (!b) {
    return void ($('#app').innerHTML = `<div class="wrap sec">${empty('Book not found', 'This listing may have been removed.', 'explore.html', 'Back to Explore')}</div>`);
  }

  DB.set('viewed', [id, ...DB.get('viewed', []).filter(x => x !== id)].slice(0, 6));

  const own = u && b.owner === u.name,
    don = b.type === 'Donate',
    dis = own || !b.avail;

  $('#app').innerHTML = `
    <div class="wrap sec">
      <a href="explore.html" class="muted"><i class="fa-solid fa-arrow-left"></i> Back to books</a>
      <div class="detail">
        ${cover(b, 1)}
        <div>
          <span class="pill t-${b.type}">${b.type}</span>
          <h1 style="margin:.4rem 0">${esc(b.title)}</h1>
          <p class="muted">by ${esc(b.author)}</p>
          <p style="margin-top:.8rem">${esc(b.desc)}</p>
          <ul class="facts">
            <li><b>Category</b>${esc(b.cat)}</li>
            <li><b>Condition</b>${esc(b.cond)}</li>
            <li><b>Status</b><span class="${b.avail ? 'ok' : 'no'}">${b.avail ? 'Available' : 'Unavailable'}</span></li>
            <li><b>Location</b>${esc(b.loc || 'Bhopal')}</li>
          </ul>
          <div class="card owner">
            <i class="fa-regular fa-circle-user"></i>
            <div><b>${esc(b.owner)}</b><p class="muted">Book owner</p></div>
          </div>
          <div class="row">
            <button class="btn" id="req" ${dis ? 'disabled' : ''}>${own ? 'This is your listing' : !b.avail ? 'Currently unavailable' : don ? 'Request this book' : 'Request to borrow'}</button>
            <button class="btn ghost" id="wish"></button>
          </div>
        </div>
      </div>
    </div>`;

  const paint = () => {
    $('#wish').innerHTML = DB.get('wish', []).includes(id)
      ? '<i class="fa-solid fa-heart"></i> In wishlist'
      : '<i class="fa-regular fa-heart"></i> Add to wishlist';
  };

  paint();

  $('#wish').onclick = () => {
    const w = DB.get('wish', []);
    DB.set('wish', w.includes(id) ? w.filter(x => x !== id) : [...w, id]);
    paint();
    toast(DB.get('wish', []).includes(id) ? 'Added to wishlist' : 'Removed from wishlist');
  };

  $('#req').onclick = () => {
    if (!requireLogin()) return;

    const m = modal(
      don ? 'Request this book' : 'Request to borrow',
      `<form id="rf" novalidate>
        ${don ? '' : SEL('days', 'Expected borrowing period', ['7 days', '14 days', '21 days', '30 days'])}
        ${F('msg', don ? 'Why do you need this book?' : 'Message to owner (optional)', 'textarea')}
        <button class="btn">Send request</button>
      </form>`
    );

    $('#rf').onsubmit = async e => {
      e.preventDefault();

      const d = check(e.target, {
        days: don ? [] : [V.req],
        msg: don ? [V.req, V.min(10)] : []
      });

      if (!d) return;

      const btn = e.target.querySelector('button');
      btn.disabled = true;

      try {
        if (don) {
          await API.post('/donations/requests', {
            book_id: b.id,
            msg: d.msg
          });
        } else {
          await API.post('/borrow/requests', {
            book_id: b.id,
            days: parseInt(d.days),
            msg: d.msg || ''
          });
        }

        m.remove();

        toast(
          don
            ? 'Donation request sent successfully!'
            : 'Borrow request sent successfully!'
        );

        setTimeout(() => {
          location.href = 'my-requests.html';
        }, 900);

      } catch (error) {
        toast(error.message, 'err');
        btn.disabled = false;
      }
    };
  };
};

function bookForm(type) {
  const d = type === 'Donate';

  return `<form id="bf" class="card form" novalidate>
    ${F('title', 'Book title')}
    ${F('author', 'Author')}
    ${F('isbn', 'ISBN (optional)')}
    ${SEL('cat', 'Category', CATS)}
    ${F('desc', 'Description', 'textarea')}
    ${SEL('cond', 'Condition', ['Like new', 'Good', 'Fair', 'Worn'])}
    <div class="fg">
      <label for="img">Book cover (under 200 KB)</label>
      <input id="img" name="img" type="file" accept="image/*">
    </div>
    ${SEL('avail', d ? 'Availability' : 'Lending availability', ['Available now', 'Available from next week'])}
    ${d ? '' : SEL('dur', 'Preferred lending duration', ['1 week', '2 weeks', '1 month', 'Flexible'])}
    ${F('loc', 'Location')}
    <button class="btn">${d ? 'List for donation' : 'List my book'}</button>
  </form>`;
}

function bindBookForm(type) {
  const f = $('#bf');

  f.onsubmit = async e => {
    e.preventDefault();

    const d = check(f, {
      title: [V.req],
      author: [V.req],
      isbn: [v => !v || /^[\d-]{10,17}$/.test(v) ? '' : 'Enter 10 or 13 digits'],
      cat: [V.req],
      desc: [V.req, v => v.length >= 20 ? '' : 'Write at least 20 characters'],
      cond: [V.req],
      avail: [V.req],
      loc: [V.req]
    });

    if (!d) return;

    const btn = f.querySelector('button');
    btn.disabled = true;

    try {
      await API.post('/books', {
        title: d.title,
        author: d.author,
        isbn: d.isbn || '',
        cat: d.cat,
        desc: d.desc,
        cond: d.cond,
        loc: d.loc,
        type: type,
        avail: d.avail === 'Available now'
      });

      toast(type === 'Donate' ? 'Book listed for donation successfully!' : 'Book listed successfully!');

      setTimeout(() => {
        location.href = 'dashboard.html';
      }, 900);

    } catch (error) {
      toast(error.message, 'err');
      btn.disabled = false;
    }
  };
}

PAGES.lend = () => {
  if (!requireLogin()) return;

  $('#app').innerHTML = `
    <div class="wrap sec">
      <h1>Lend a book</h1>
      <p class="muted" style="margin-bottom:1rem">
        List a book you can lend. You approve every request.
      </p>
      ${bookForm('Lend')}
    </div>`;

  bindBookForm('Lend');
};
