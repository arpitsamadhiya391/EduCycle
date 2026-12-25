from flask import Blueprint, request, jsonify, g
from ..extensions import db
from ..models import Wishlist, Book
from ..utils import fail, in_demo, auth_required
bp = Blueprint('wishlist', __name__, url_prefix='/api/wishlist')

@bp.get('')
@auth_required(write=False)
def items():
    rows = Wishlist.query.join(Book).filter(Wishlist.user_id == g.user.id, Book.is_demo == in_demo()).order_by(Wishlist.created_at.desc()).all()
    return jsonify(items=[w.book.to_dict() for w in rows])

@bp.post('')
@auth_required()
def add():
    try: bid = int((request.get_json(silent=True) or {}).get('book_id'))
    except (TypeError, ValueError): return fail('book_id must be a number', 422)
    if not Book.query.filter_by(id=bid, is_demo=in_demo()).first(): return fail('Book not found', 404)
    if Wishlist.query.filter_by(user_id=g.user.id, book_id=bid).first(): return jsonify(ok=True, added=False)
    db.session.add(Wishlist(user_id=g.user.id, book_id=bid)); db.session.commit(); return jsonify(ok=True, added=True), 201

@bp.delete('/<int:bid>')
@auth_required()
def remove(bid):
    Wishlist.query.filter_by(user_id=g.user.id, book_id=bid).delete(); db.session.commit(); return jsonify(ok=True)
