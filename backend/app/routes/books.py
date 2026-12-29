import re
from flask import Blueprint, request, jsonify, g
from sqlalchemy import or_, func
from ..extensions import db
from ..models import Book, BorrowRequest, BorrowRecord
from ..utils import fail, in_demo, get_mode, auth_required, log
bp = Blueprint('books', __name__, url_prefix='/api/books')
CATS = ['Engineering', 'Medical', 'Science', 'Mathematics', 'Competitive Exams', 'Literature', 'School Books', 'History', 'Other']
SPEC = {
    'title': ('title', 200, 2),
    'author': ('author', 150, 2),
    'isbn': ('isbn', 20, 0),
    'cat': ('category', 40, 1),
    'desc': ('description', 2000, 0),
    'cond': ('book_condition', 20, 1),
    'type': ('book_type', 10, 1),
    'loc': ('location', 100, 2)
}
def parse(d, partial=False):
    v, e = {}, {}
    for k, (col, mx, mn) in SPEC.items():
        if k not in d:
            if not partial and mn: e[k] = 'This field is required'
            continue
        x = str(d[k] or '').strip()
        if len(x) < mn: e[k] = 'This field is required'
        elif len(x) > mx: e[k] = 'Use at most %d characters' % mx
        else: v[col] = x
    if v.get('category') and v['category'] not in CATS: e['cat'] = 'Choose a valid category'
    if v.get('book_type') and v['book_type'] not in ('Borrow', 'Lend', 'Donate'): e['type'] = 'Choose Borrow, Lend or Donate'
    if v.get('book_condition') and v['book_condition'] not in ('Like new', 'Good', 'Fair', 'Worn'): e['cond'] = 'Choose a valid condition'
    if v.get('isbn') and not re.fullmatch(r'[\d-]{10,17}', v['isbn']): e['isbn'] = 'Enter a valid ISBN'
    return v, e
def find(bid): return Book.query.filter_by(id=bid, is_demo=in_demo()).first()  # a book from the other mode is simply not found

@bp.get('')
def list_books():
    a = request.args; q = Book.query.filter_by(is_demo=in_demo())
    if a.get('q', '').strip():
        s = '%' + a['q'].strip() + '%'; q = q.filter(or_(Book.title.ilike(s), Book.author.ilike(s), Book.isbn.ilike(s)))
    for key, col in (('cat', Book.category), ('type', Book.book_type), ('cond', Book.book_condition), ('status', Book.status)):
        if a.get(key): q = q.filter(col == a[key])
    if a.get('avail') in ('true', '1'): q = q.filter(Book.status == 'available')
    if a.get('loc', '').strip(): q = q.filter(Book.location.ilike('%' + a['loc'].strip() + '%'))
    q = q.order_by(Book.title if a.get('sort') == 'az' else Book.created_at.desc())
    try: page, per = max(1, int(a.get('page', 1))), min(50, max(1, int(a.get('per_page', 12))))
    except ValueError: return fail('page and per_page must be numbers', 422)
    return jsonify(mode=get_mode(), items=[b.to_dict() for b in q.offset((page - 1) * per).limit(per).all()], total=q.count(), page=page, per_page=per)

@bp.get('/<int:bid>')
def one(bid):
    b = find(bid); return jsonify(book=b.to_dict()) if b else fail('Book not found', 404)

@bp.post('')
@auth_required()
def create():
    d = request.get_json(silent=True) or {}; v, e = parse(d)
    if e: return fail('Please fix the highlighted fields', 422, fields=e)
    b = Book(owner_id=g.user.id, is_demo=in_demo(), status='unavailable' if d.get('avail') is False else 'available', **v)
    db.session.add(b); log('book.create', v['title']); db.session.commit()
    return jsonify(book=b.to_dict()), 201

@bp.put('/<int:bid>')
@auth_required()
def update(bid):
    b = find(bid)
    if not b: return fail('Book not found', 404)
    if b.owner_id != g.user.id and g.user.role != 'admin': return fail('You can only edit your own books', 403)
    d = request.get_json(silent=True) or {}; v, e = parse(d, partial=True)
    if e: return fail('Please fix the highlighted fields', 422, fields=e)
    for k, x in v.items(): setattr(b, k, x)
    if 'avail' in d and b.status in ('available', 'unavailable'): b.status = 'available' if d['avail'] else 'unavailable'
    log('book.update', str(b.id)); db.session.commit(); return jsonify(book=b.to_dict())

@bp.delete('/<int:bid>')
@auth_required()
def delete(bid):
    b = find(bid)
    if not b: return fail('Book not found', 404)
    if b.owner_id != g.user.id and g.user.role != 'admin': return fail('You can only delete your own books', 403)
    if BorrowRequest.query.filter_by(book_id=b.id).first() or BorrowRecord.query.filter_by(book_id=b.id).first():
        return fail('This book has borrowing history. Mark it unavailable instead of deleting it.', 409)
    db.session.delete(b); log('book.delete', str(bid)); db.session.commit(); return jsonify(ok=True)

@bp.get('/locations')  # location-based discovery by city/area: where are books available, and how many
def locations():
    rows = db.session.query(Book.location, func.count(Book.id)).filter(Book.is_demo == in_demo(), Book.status == 'available').group_by(Book.location).order_by(func.count(Book.id).desc()).all()
    return jsonify(items=[dict(loc=l, available=n) for l, n in rows])
