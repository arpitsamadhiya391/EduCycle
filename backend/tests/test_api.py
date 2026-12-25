import pytest
from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import User

@pytest.fixture
def app():
    a = create_app(TestingConfig)
    with a.app_context():
        db.create_all(); yield a; db.session.remove(); db.drop_all()
@pytest.fixture
def c(app): return app.test_client()

def reg(c, email, name='Test User'):
    r = c.post('/api/auth/register', json=dict(name=name, email=email, password='Passw0rd!', confirm='Passw0rd!', type='Student', loc='Bhopal'))
    assert r.status_code == 201, r.get_json()
    return {'Authorization': 'Bearer ' + r.get_json()['token']}
def admin(c):
    a = User(name='Admin', email='admin@x.test', role='admin'); a.set_password('Adm1nPass!'); db.session.add(a); db.session.commit()
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json=dict(email='admin@x.test', password='Adm1nPass!')).get_json()['token']}
BOOK = dict(title='Concepts of Physics', author='H. C. Verma', cat='Science', cond='Good', type='Lend', loc='Bhopal', desc='Sample')
def add_book(c, h, **kw): return c.post('/api/books', json={**BOOK, **kw}, headers=h).get_json()['book']

def test_register_login_and_password_hash(c):
    reg(c, 'a@x.test')
    assert User.query.filter_by(email='a@x.test').one().password_hash != 'Passw0rd!'
    assert c.post('/api/auth/login', json=dict(email='a@x.test', password='Passw0rd!')).status_code == 200
    assert c.post('/api/auth/login', json=dict(email='a@x.test', password='wrong')).status_code == 401
    assert c.post('/api/auth/register', json=dict(name='x')).status_code == 422
    assert c.post('/api/auth/register', json=dict(name='Test User', email='a@x.test', password='Passw0rd!', confirm='Passw0rd!', type='Student', loc='B')).status_code == 409
def test_jwt_protection_and_logout(c):
    assert c.get('/api/auth/me').status_code == 401
    h = reg(c, 'a@x.test'); assert c.get('/api/auth/me', headers=h).status_code == 200
    c.post('/api/auth/logout', headers=h); assert c.get('/api/auth/me', headers=h).status_code == 401
def test_book_crud_search_ownership(c):
    a, b = reg(c, 'a@x.test'), reg(c, 'b@x.test'); bk = add_book(c, a)
    assert c.put('/api/books/%d' % bk['id'], json=dict(title='Other'), headers=b).status_code == 403
    assert c.delete('/api/books/%d' % bk['id'], headers=b).status_code == 403
    assert c.put('/api/books/%d' % bk['id'], json=dict(title='Physics Vol 1'), headers=a).get_json()['book']['title'] == 'Physics Vol 1'
    assert c.get('/api/books?q=verma&cat=Science&avail=true').get_json()['total'] == 1
    assert c.get('/api/books?cat=Medical').get_json()['total'] == 0
    assert c.post('/api/books', json=dict(title='x'), headers=a).status_code == 422
    assert c.delete('/api/books/%d' % bk['id'], headers=a).status_code == 200
def test_borrow_workflow(c):
    a, b, d = reg(c, 'a@x.test'), reg(c, 'b@x.test'), reg(c, 'd@x.test'); bk = add_book(c, a)
    assert c.post('/api/borrow/requests', json=dict(book_id=bk['id'], days=14), headers=a).status_code == 403  # own book
    rid = c.post('/api/borrow/requests', json=dict(book_id=bk['id'], days=14), headers=b).get_json()['request']['id']
    assert c.post('/api/borrow/requests', json=dict(book_id=bk['id'], days=14), headers=b).status_code == 409  # duplicate
    c.post('/api/borrow/requests', json=dict(book_id=bk['id'], days=7), headers=d)
    assert c.post('/api/borrow/requests/%d/accept' % rid, headers=b).status_code == 403  # not the owner
    res = c.post('/api/borrow/requests/%d/accept' % rid, headers=a).get_json()
    assert res['record']['due'] and c.get('/api/books/%d' % bk['id']).get_json()['book']['status'] == 'borrowed'
    assert c.post('/api/borrow/requests/%d/accept' % rid, headers=a).status_code == 409  # invalid transition
    assert c.post('/api/borrow/requests', json=dict(book_id=bk['id'], days=7), headers=d).status_code == 409  # not available
    assert c.post('/api/borrow/records/%d/return' % res['record']['id'], headers=b).status_code == 403
    assert c.post('/api/borrow/records/%d/return' % res['record']['id'], headers=a).status_code == 200
    assert c.post('/api/borrow/records/%d/return' % res['record']['id'], headers=a).status_code == 409  # duplicate return
    assert c.get('/api/books/%d' % bk['id']).get_json()['book']['avail'] is True
def test_demo_live_separation_and_admin_only_mode(app, c):
    u = reg(c, 'a@x.test'); add_book(c, u); h = admin(c)
    assert c.put('/api/admin/mode', json=dict(mode='live', confirm=True), headers=u).status_code == 403
    assert c.put('/api/admin/mode', json=dict(mode='live'), headers=h).status_code == 422
    assert c.put('/api/admin/mode', json=dict(mode='live', confirm=True), headers=h).status_code == 200
    assert c.get('/api/books').get_json()['total'] == 0  # demo book hidden in Live Mode
    assert c.get('/api/auth/me', headers=u).status_code == 403  # demo account cannot act in live mode
    assert c.post('/api/auth/register', json={}).status_code == 503  # live gate is off
    app.config['LIVE_TRANSACTIONS_ENABLED'] = True
    lh = reg(c, 'live@x.test'); add_book(c, lh, title='Real Book')
    assert [b['title'] for b in c.get('/api/books').get_json()['items']] == ['Real Book']
    assert c.post('/api/admin/demo/reset', headers=h).status_code == 200
    c.put('/api/admin/mode', json=dict(mode='demo', confirm=True), headers=h)
    items = c.get('/api/books').get_json()['items']
    assert items and all(b['demo'] for b in items) and 'Real Book' not in [b['title'] for b in items]
    c.put('/api/admin/mode', json=dict(mode='live', confirm=True), headers=h)
    assert c.get('/api/books').get_json()['total'] == 1  # live record survived the demo reset
