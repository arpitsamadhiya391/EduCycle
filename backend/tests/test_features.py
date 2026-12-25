from .test_api import app, c, reg, add_book
def post(c, url, h, **j): return c.post(url, json=j, headers=h)

def test_direct_donation_flow(c):
    a, b, d = reg(c, 'a@x.test'), reg(c, 'b@x.test'), reg(c, 'd@x.test'); bk = add_book(c, a, type='Donate')
    assert post(c, '/api/donations/requests', a, book_id=bk['id'], msg='I need this one').status_code == 403
    assert post(c, '/api/donations/requests', b, book_id=bk['id'], msg='short').status_code == 422
    r1 = post(c, '/api/donations/requests', b, book_id=bk['id'], msg='I cannot afford this book').get_json()['request']['id']
    assert post(c, '/api/donations/requests', b, book_id=bk['id'], msg='I cannot afford this book').status_code == 409
    r2 = post(c, '/api/donations/requests', d, book_id=bk['id'], msg='Preparing for my exams').get_json()['request']['id']
    U = '/api/donations/requests/%d/%s'
    assert post(c, U % (r1, 'accept'), b).status_code == 403
    assert post(c, U % (r1, 'complete'), a).status_code == 409
    assert post(c, U % (r1, 'accept'), a).status_code == 200
    assert c.get('/api/books/%d' % bk['id']).get_json()['book']['status'] == 'reserved'
    assert post(c, U % (r2, 'accept'), a).status_code == 409
    assert post(c, U % (r1, 'complete'), a).status_code == 200
    assert c.get('/api/books/%d' % bk['id']).get_json()['book']['status'] == 'unavailable'
    assert c.get('/api/impact').get_json()['donations_completed'] == 1

def test_need_based_donation_flow(c):
    a, b = reg(c, 'a@x.test'), reg(c, 'b@x.test')
    bk = add_book(c, a, type='Donate', title='Organic Chemistry', author='Morrison', cat='Science')
    n = post(c, '/api/donations/needs', b, title='Organic Chemistry', author='Morrison & Boyd', cat='Science', reason='I cannot afford the new edition').get_json()['need']['id']
    assert c.get('/api/donations/needs').get_json()['items'][0]['title'] == 'Organic Chemistry'
    m = c.get('/api/donations/needs/%d/matches?mine=true' % n, headers=a).get_json()['items']
    assert m and m[0]['id'] == bk['id']
    assert post(c, '/api/donations/needs/%d/offer' % n, b, book_id=bk['id']).status_code == 403
    assert post(c, '/api/donations/needs/%d/offer' % n, a, book_id=bk['id']).status_code == 200
    assert post(c, '/api/donations/needs/%d/confirm' % n, a).status_code == 403
    assert post(c, '/api/donations/needs/%d/confirm' % n, b).status_code == 200
    assert post(c, '/api/donations/needs/%d/confirm' % n, b).status_code == 409
    assert c.get('/api/impact').get_json()['donations_completed'] == 1

def test_wishlist_notifications_dashboard(c):
    assert c.get('/api/wishlist').status_code == 401
    a, b = reg(c, 'a@x.test'), reg(c, 'b@x.test'); bk = add_book(c, a)
    assert post(c, '/api/wishlist', b, book_id=bk['id']).status_code == 201
    assert post(c, '/api/wishlist', b, book_id=bk['id']).status_code == 200
    assert len(c.get('/api/wishlist', headers=b).get_json()['items']) == 1
    c.delete('/api/wishlist/%d' % bk['id'], headers=b); assert c.get('/api/wishlist', headers=b).get_json()['items'] == []
    post(c, '/api/borrow/requests', b, book_id=bk['id'], days=7)
    assert c.get('/api/notifications', headers=a).get_json()['unread'] == 1
    assert c.get('/api/dashboard', headers=a).get_json()['pending_borrow_requests'] == 1
    post(c, '/api/notifications/read-all', a); assert c.get('/api/notifications', headers=a).get_json()['unread'] == 0
