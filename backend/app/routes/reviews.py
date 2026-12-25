from flask import Blueprint, request, jsonify, g
from sqlalchemy import func
from ..extensions import db
from ..models import Review, BorrowRecord, DonationRecord, User
from ..utils import fail, in_demo, auth_required, toint, notify, log
bp = Blueprint('reviews', __name__, url_prefix='/api/reviews')

@bp.post('')
@auth_required()
def create():
    d = request.get_json(silent=True) or {}; kind, rid, rating = d.get('kind'), toint(d.get('record_id')), toint(d.get('rating'))
    if rating is None or not 1 <= rating <= 5: return fail('Rating must be 1 to 5', 422, fields={'rating': 'Choose 1 to 5'})
    if kind == 'borrow':
        rec = BorrowRecord.query.filter_by(id=rid, is_demo=in_demo()).first(); col = 'borrow_record_id'
        if rec and rec.status != 'returned': return fail('Only completed borrowings can be reviewed', 409)
        parts = rec and (rec.borrower_id, rec.lender_id)
    elif kind == 'donation':
        rec = DonationRecord.query.filter_by(id=rid, is_demo=in_demo()).first(); col = 'donation_record_id'; parts = rec and (rec.donor_id, rec.recipient_id)
    else: return fail('kind must be "borrow" or "donation"', 422)
    if not rec: return fail('Transaction not found', 404)
    if g.user.id not in parts: return fail('Only the people involved can review this transaction', 403)
    if Review.query.filter_by(reviewer_id=g.user.id, **{col: rid}).first(): return fail('You already reviewed this transaction', 409)
    other = parts[1] if parts[0] == g.user.id else parts[0]
    r = Review(reviewer_id=g.user.id, reviewee_id=other, rating=rating, comment=str(d.get('comment', ''))[:500], is_demo=in_demo(), **{col: rid})
    db.session.add(r); notify(other, '%s left you a %d-star review.' % (g.user.name, rating)); log('review.create', str(rid)); db.session.commit()
    return jsonify(review=r.to_dict()), 201

@bp.get('/user/<int:uid>')
def for_user(uid):
    u = db.session.get(User, uid)
    if not u or u.is_demo != in_demo(): return fail('User not found', 404)
    rs = Review.query.filter_by(reviewee_id=uid, is_demo=in_demo()).order_by(Review.created_at.desc()).limit(50).all()
    avg = db.session.query(func.avg(Review.rating)).filter_by(reviewee_id=uid, is_demo=in_demo()).scalar()
    return jsonify(items=[r.to_dict() for r in rs], average=round(float(avg), 2) if avg else None, count=len(rs))
