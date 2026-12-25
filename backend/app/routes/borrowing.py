from datetime import timedelta
from flask import Blueprint, request, jsonify, g
from ..extensions import db
from ..models import Book, BorrowRequest, BorrowRecord, now
from ..utils import fail, in_demo, auth_required, log, notify
bp = Blueprint('borrowing', __name__, url_prefix='/api/borrow')

@bp.post('/requests')
@auth_required()
def create_request():
    d = request.get_json(silent=True) or {}
    try: bid, days = int(d.get('book_id')), int(d.get('days'))
    except (TypeError, ValueError): return fail('book_id and days must be numbers', 422)
    if not 1 <= days <= 90: return fail('Borrowing period must be 1 to 90 days', 422, fields={'days': 'Choose 1 to 90 days'})
    b = Book.query.filter_by(id=bid, is_demo=in_demo()).first()
    if not b: return fail('Book not found', 404)
    if b.owner_id == g.user.id: return fail('You cannot borrow your own book', 403)
    if b.book_type == 'Donate': return fail('This book is offered for donation, not borrowing', 422)
    if b.status != 'available': return fail('This book is not available right now', 409)
    if BorrowRequest.query.filter_by(book_id=b.id, requester_id=g.user.id, status='pending').first(): return fail('You already have a pending request for this book', 409)
    r = BorrowRequest(book_id=b.id, requester_id=g.user.id, owner_id=b.owner_id, days=days, message=str(d.get('msg', ''))[:500], is_demo=in_demo())
    db.session.add(r); notify(b.owner_id, '%s asked to borrow "%s".' % (g.user.name, b.title)); log('borrow.request', str(b.id)); db.session.commit()
    return jsonify(request=r.to_dict()), 201

@bp.get('/requests')
@auth_required(write=False)
def list_requests():
    col = BorrowRequest.owner_id if request.args.get('box') == 'incoming' else BorrowRequest.requester_id
    rs = BorrowRequest.query.filter(col == g.user.id, BorrowRequest.is_demo == in_demo()).order_by(BorrowRequest.created_at.desc()).all()
    return jsonify(items=[r.to_dict() for r in rs])

def decide(rid, accept):
    r = BorrowRequest.query.filter_by(id=rid, is_demo=in_demo()).with_for_update().first()
    if not r: return fail('Request not found', 404)
    if r.owner_id != g.user.id: return fail('Only the book owner can decide this request', 403)
    if r.status != 'pending': return fail('This request is already %s' % r.status, 409)
    if not accept:
        r.status = 'rejected'; notify(r.requester_id, 'Your request for "%s" was declined.' % r.book.title); log('borrow.reject', str(r.id)); db.session.commit(); return jsonify(request=r.to_dict())
    b = Book.query.filter_by(id=r.book_id).with_for_update().first()
    if b.status != 'available' or BorrowRecord.query.filter_by(book_id=b.id, status='active').first(): return fail('This book is no longer available', 409)
    r.status = 'accepted'; b.status = 'borrowed'  # one transaction: request, book, record and competing requests change together
    for o in BorrowRequest.query.filter(BorrowRequest.book_id == b.id, BorrowRequest.status == 'pending', BorrowRequest.id != r.id): o.status = 'rejected'
    rec = BorrowRecord(request_id=r.id, book_id=b.id, borrower_id=r.requester_id, lender_id=r.owner_id, due_date=now() + timedelta(days=r.days), is_demo=r.is_demo)
    db.session.add(rec); notify(r.requester_id, 'Your request for "%s" was accepted. Return it by %s.' % (b.title, rec.due_date.strftime('%d %b %Y'))); log('borrow.accept', str(r.id)); db.session.commit()
    return jsonify(request=r.to_dict(), record=rec.to_dict())

@bp.post('/requests/<int:rid>/accept')
@auth_required()
def accept(rid): return decide(rid, True)

@bp.post('/requests/<int:rid>/reject')
@auth_required()
def reject(rid): return decide(rid, False)

@bp.get('/records')
@auth_required(write=False)
def records():
    col = BorrowRecord.lender_id if request.args.get('role') == 'lender' else BorrowRecord.borrower_id
    rs = BorrowRecord.query.filter(col == g.user.id, BorrowRecord.is_demo == in_demo()).order_by(BorrowRecord.due_date).all()
    return jsonify(items=[r.to_dict() for r in rs])

@bp.post('/records/<int:rid>/return')
@auth_required()
def confirm_return(rid):
    rec = BorrowRecord.query.filter_by(id=rid, is_demo=in_demo()).with_for_update().first()
    if not rec: return fail('Record not found', 404)
    if rec.lender_id != g.user.id: return fail('Only the lender can confirm a return', 403)
    if rec.status != 'active': return fail('This return was already confirmed', 409)
    rec.status = 'returned'; rec.returned_at = now(); rec.book.status = 'available'
    notify(rec.borrower_id, 'Return of "%s" confirmed. Thank you!' % rec.book.title); log('borrow.return', str(rec.id)); db.session.commit(); return jsonify(record=rec.to_dict())
