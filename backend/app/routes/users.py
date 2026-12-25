from flask import Blueprint, jsonify, g
from sqlalchemy import func
from ..extensions import db
from ..models import User, Review
from ..utils import fail, in_demo, auth_required
from ..services.ecopoints import ecopoints
bp = Blueprint('users', __name__, url_prefix='/api')

@bp.get('/users/<int:uid>')  # public profile: never exposes the email address
def profile(uid):
    u = db.session.get(User, uid)
    if not u or u.role == 'admin' or u.is_demo != in_demo() or u.status != 'active': return fail('User not found', 404)
    avg, n = db.session.query(func.avg(Review.rating), func.count(Review.id)).filter(Review.reviewee_id == uid).one()
    return jsonify(user=dict(id=u.id, name=u.name, type=u.user_type, loc=u.location, about=u.about or '', demo=u.is_demo), rating=dict(average=round(float(avg), 2) if avg else None, count=n), ecopoints=ecopoints(uid))

@bp.get('/ecopoints')
@auth_required(write=False)
def mine(): return jsonify(ecopoints(g.user.id))

@bp.get('/leaderboard')
def leaderboard():
    us = User.query.filter_by(is_demo=in_demo(), role='user', status='active').limit(200).all()
    rows = sorted(((ecopoints(u.id), u) for u in us), key=lambda x: -x[0]['points'])[:10]
    return jsonify(items=[dict(id=u.id, name=u.name, points=e['points'], badge=e['badge']) for e, u in rows])
