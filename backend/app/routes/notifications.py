from flask import Blueprint, jsonify, g
from ..extensions import db
from ..models import Notification
from ..utils import fail, in_demo, auth_required
bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')
def mine(): return Notification.query.filter_by(user_id=g.user.id, is_demo=in_demo())

@bp.get('')
@auth_required(write=False)
def items():
    return jsonify(items=[n.to_dict() for n in mine().order_by(Notification.created_at.desc()).limit(50).all()], unread=mine().filter_by(is_read=False).count())

@bp.post('/<int:nid>/read')
@auth_required()
def read(nid):
    n = mine().filter_by(id=nid).first()
    if not n: return fail('Notification not found', 404)
    n.is_read = True; db.session.commit(); return jsonify(ok=True)

@bp.post('/read-all')
@auth_required()
def read_all():
    mine().filter_by(is_read=False).update({'is_read': True}); db.session.commit(); return jsonify(ok=True)
