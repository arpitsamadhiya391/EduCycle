from .test_api import app, c, reg, add_book, admin
from .test_features import post
def uid(c, h): return c.get('/api/auth/me', headers=h).get_json()['user']['id']

def test_groups_and_messages(c):
    a, b, d = reg(c, 'a@x.test'), reg(c, 'b@x.test'), reg(c, 'd@x.test')
    g = post(c, '/api/groups', a, name='Bhopal Readers', desc='Share books', loc='Bhopal').get_json()['group']['id']
    assert post(c, '/api/groups', b, name='Bhopal Readers', loc='Bhopal').status_code == 409
    assert c.get('/api/groups/%d/members' % g, headers=b).status_code == 403
    assert post(c, '/api/groups/%d/join' % g, b).status_code == 201
    assert post(c, '/api/groups/%d/leave' % g, a).status_code == 409
    assert len(c.get('/api/groups/%d/members' % g, headers=b).get_json()['items']) == 2
    assert post(c, '/api/messages', d, group_id=g, body='hi').status_code == 403
    assert post(c, '/api/messages', b, group_id=g, body='Hello all').status_code == 201
    assert post(c, '/api/messages', b, to_user_id=uid(c, a), body='').status_code == 422
    assert post(c, '/api/messages', b, to_user_id=uid(c, a), body='Is it free?').status_code == 201
    assert c.get('/api/messages/inbox', headers=a).get_json()['unread'] == 1
    assert len(c.get('/api/messages?with=%d' % uid(c, b), headers=a).get_json()['items']) == 1
    assert c.get('/api/messages/inbox', headers=a).get_json()['unread'] == 0

def test_reviews_ecopoints_reports_admin(c):
    a, b, d = reg(c, 'a@x.test'), reg(c, 'b@x.test'), reg(c, 'd@x.test'); bk = add_book(c, a)
    rid = post(c, '/api/borrow/requests', b, book_id=bk['id'], days=7).get_json()['request']['id']
    rec = post(c, '/api/borrow/requests/%d/accept' % rid, a).get_json()['record']['id']
    assert post(c, '/api/reviews', b, kind='borrow', record_id=rec, rating=5).status_code == 409
    post(c, '/api/borrow/records/%d/return' % rec, a)
    assert post(c, '/api/reviews', b, kind='borrow', record_id=rec, rating=6).status_code == 422
    assert post(c, '/api/reviews', d, kind='borrow', record_id=rec, rating=5).status_code == 403
    assert post(c, '/api/reviews', b, kind='borrow', record_id=rec, rating=5, comment='Great lender').status_code == 201
    assert post(c, '/api/reviews', b, kind='borrow', record_id=rec, rating=4).status_code == 409
    p = c.get('/api/users/%d' % uid(c, a)).get_json()
    assert p['rating']['count'] == 1 and 'email' not in p['user']
    assert c.get('/api/ecopoints', headers=a).get_json()['points'] >= 10
    assert c.get('/api/leaderboard').status_code == 200 and c.get('/api/books/locations').get_json()['items'][0]['loc'] == 'Bhopal'
    rp = post(c, '/api/reports', b, kind='book', target_id=bk['id'], reason='Listing details look wrong').get_json()['report']['id']
    h = admin(c)
    assert c.get('/api/admin/reports', headers=b).status_code == 403
    assert len(c.get('/api/admin/reports', headers=h).get_json()['items']) == 1
    assert post(c, '/api/admin/reports/%d/resolve' % rp, h).status_code == 200
    assert post(c, '/api/admin/users/%d/suspend' % uid(c, b), h).status_code == 200
    assert c.get('/api/auth/me', headers=b).status_code == 401
