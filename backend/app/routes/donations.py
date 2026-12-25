from flask import Blueprint, request, jsonify, g
from ..extensions import db
from ..models import Book, DonationRequest, DonationRecord, BookNeed
from ..utils import fail, in_demo, auth_required, log, notify
from .books import CATS
bp = Blueprint('donations', __name__, url_prefix='/api/donations')
def _book(bid): return Book.query.filter_by(id=bid, is_demo=in_demo()).first()
def score(n, b):  # basic matching on title, author and category
    t, a = n.title.lower(), n.author.lower(); bt, ba = b.title.lower(), b.author.lower()
    return (3 if t in bt or bt in t else 0) + (2 if a in ba or ba in a else 0) + (1 if n.category == b.category else 0)

@bp.post('/requests')  # direct donation: ask for a free book
@auth_required()
def request_book():
    d = request.get_json(silent=True) or {}; msg = str(d.get('msg', '')).strip()
    try: bid = int(d.get('book_id'))
    except (TypeError, ValueError): return fail('book_id must be a number', 422)
    if len(msg) < 10: return fail('Tell the donor why you need this book', 422, fields={'msg': 'Write at least 10 characters'})
    b = _book(bid)
    if not b: return fail('Book not found', 404)
    if b.owner_id == g.user.id: return fail('You cannot request your own book', 403)
    if b.book_type != 'Donate': return fail('This book is not offered for donation', 422)
    if b.status != 'available': return fail('This book is not available right now', 409)
    if DonationRequest.query.filter_by(book_id=b.id, requester_id=g.user.id, status='pending').first(): return fail('You already have a pending request for this book', 409)
    r = DonationRequest(book_id=b.id, requester_id=g.user.id, owner_id=b.owner_id, message=msg[:500], is_demo=in_demo())
    db.session.add(r); notify(b.owner_id, '%s asked for your donated book "%s".' % (g.user.name, b.title)); log('donation.request', str(b.id)); db.session.commit()
    return jsonify(request=r.to_dict()), 201

@bp.get('/requests')
@auth_required(write=False)
def list_requests():
    col = DonationRequest.owner_id if request.args.get('box') == 'incoming' else DonationRequest.requester_id
    rs = DonationRequest.query.filter(col == g.user.id, DonationRequest.is_demo == in_demo()).order_by(DonationRequest.created_at.desc()).all()
    return jsonify(items=[r.to_dict() for r in rs])

@bp.post('/requests/<int:rid>/<action>')
@auth_required()
def decide(rid, action):
    if action not in ('accept', 'reject', 'complete'): return fail('Unknown action', 404)
    r = DonationRequest.query.filter_by(id=rid, is_demo=in_demo()).with_for_update().first()
    if not r: return fail('Request not found', 404)
    if r.owner_id != g.user.id: return fail('Only the donor can do this', 403)
    if r.status != ('accepted' if action == 'complete' else 'pending'): return fail('Invalid status change: this request is %s' % r.status, 409)
    b = r.book
    if action == 'reject': r.status = 'rejected'
    elif action == 'accept':
        if b.status != 'available': return fail('This book is no longer available', 409)
        r.status = 'accepted'; b.status = 'reserved'
        for o in DonationRequest.query.filter(DonationRequest.book_id == b.id, DonationRequest.status == 'pending', DonationRequest.id != r.id):
            o.status = 'rejected'; notify(o.requester_id, 'Your request for "%s" was declined.' % b.title)
    else:
        r.status = 'completed'; b.status = 'unavailable'
        db.session.add(DonationRecord(request_id=r.id, book_id=b.id, donor_id=r.owner_id, recipient_id=r.requester_id, source='direct', is_demo=r.is_demo))
    notify(r.requester_id, 'Your request for "%s" is now %s.' % (b.title, r.status)); log('donation.' + action, str(r.id)); db.session.commit()
    return jsonify(request=r.to_dict())

@bp.post('/needs')  # need-based donation: ask for a book you need
@auth_required()
def create_need():
    d = request.get_json(silent=True) or {}; e = {}
    t, a, c, why = (str(d.get(k, '')).strip() for k in ('title', 'author', 'cat', 'reason'))
    if len(t) < 2: e['title'] = 'Enter the book title'
    if len(a) < 2: e['author'] = 'Enter the author'
    if c not in CATS: e['cat'] = 'Choose a category'
    if len(why) < 15: e['reason'] = 'Explain why you need it (15+ characters)'
    if e: return fail('Please fix the highlighted fields', 422, fields=e)
    n = BookNeed(requester_id=g.user.id, title=t[:200], author=a[:150], category=c, reason=why[:1000], is_demo=in_demo())
    db.session.add(n); log('need.create', t); db.session.commit(); return jsonify(need=n.to_dict()), 201

@bp.get('/needs')
def list_needs():
    q = BookNeed.query.filter_by(is_demo=in_demo(), status=request.args.get('status', 'open')).order_by(BookNeed.created_at.desc())
    return jsonify(items=[n.to_dict() for n in q.limit(100).all()])

@bp.get('/needs/<int:nid>/matches')
@auth_required(write=False)
def matches(nid):
    n = BookNeed.query.filter_by(id=nid, is_demo=in_demo()).first()
    if not n: return fail('Request not found', 404)
    q = Book.query.filter(Book.is_demo == in_demo(), Book.book_type == 'Donate', Book.status == 'available', Book.owner_id != n.requester_id)
    if request.args.get('mine') == 'true': q = q.filter(Book.owner_id == g.user.id)
    ranked = sorted(((score(n, b), b) for b in q.all()), key=lambda x: -x[0])
    return jsonify(items=[dict(b.to_dict(), score=s) for s, b in ranked if s > 0])

@bp.post('/needs/<int:nid>/offer')
@auth_required()
def offer(nid):
    n = BookNeed.query.filter_by(id=nid, is_demo=in_demo()).with_for_update().first()
    if not n: return fail('Request not found', 404)
    if n.requester_id == g.user.id: return fail('You cannot offer a book for your own request', 403)
    if n.status != 'open': return fail('Invalid status change: this request is %s' % n.status, 409)
    try: b = _book(int((request.get_json(silent=True) or {}).get('book_id')))
    except (TypeError, ValueError): return fail('book_id must be a number', 422)
    if not b or b.owner_id != g.user.id: return fail('You can only offer your own books', 403)
    if b.book_type != 'Donate' or b.status != 'available': return fail('Only your available donation listings can be offered', 409)
    if score(n, b) == 0: return fail('This book does not match the request', 422)
    n.status, n.offered_by_id, n.offered_book_id, b.status = 'offered', g.user.id, b.id, 'reserved'
    notify(n.requester_id, '%s offered "%s" for your request.' % (g.user.name, b.title)); log('need.offer', str(n.id)); db.session.commit()
    return jsonify(need=n.to_dict())

@bp.post('/needs/<int:nid>/confirm')
@auth_required()
def confirm(nid):
    n = BookNeed.query.filter_by(id=nid, is_demo=in_demo()).with_for_update().first()
    if not n: return fail('Request not found', 404)
    if n.requester_id != g.user.id: return fail('Only the person who asked can confirm receipt', 403)
    if n.status != 'offered': return fail('Invalid status change: this request is %s' % n.status, 409)
    n.status = 'received'; n.offered_book.status = 'unavailable'
    db.session.add(DonationRecord(need_id=n.id, book_id=n.offered_book_id, donor_id=n.offered_by_id, recipient_id=n.requester_id, source='need', is_demo=n.is_demo))
    notify(n.offered_by_id, '%s confirmed receiving "%s". Thank you!' % (g.user.name, n.offered_book.title)); log('need.confirm', str(n.id)); db.session.commit()
    return jsonify(need=n.to_dict())
