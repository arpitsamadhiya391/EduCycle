from flask import Blueprint, request, jsonify, g
from ..extensions import db
from ..models import Report, Book, User
from ..utils import fail, in_demo, auth_required, toint, log
bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@bp.post('')
@auth_required()
def create():
    d = request.get_json(silent=True) or {}; kind, tid, why = d.get('kind'), toint(d.get('target_id')), str(d.get('reason', '')).strip()
    if kind not in ('book', 'user') or tid is None: return fail('kind must be "book" or "user" and target_id a number', 422)
    if not 10 <= len(why) <= 500: return fail('Describe the problem in 10 to 500 characters', 422, fields={'reason': 'Use 10 to 500 characters'})
    t = Book.query.filter_by(id=tid, is_demo=in_demo()).first() if kind == 'book' else User.query.filter_by(id=tid, is_demo=in_demo()).first()
    if not t: return fail('Report target not found', 404)
    if (kind == 'user' and t.id == g.user.id) or (kind == 'book' and t.owner_id == g.user.id): return fail('You cannot report yourself', 422)
    r = Report(reporter_id=g.user.id, target_type=kind, target_id=tid, reason=why, is_demo=in_demo()); db.session.add(r); log('report.create', '%s:%s' % (kind, tid)); db.session.commit()
    return jsonify(report=r.to_dict()), 201
