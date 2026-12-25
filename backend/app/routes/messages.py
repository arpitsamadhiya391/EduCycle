from flask import Blueprint, request, jsonify, g
from sqlalchemy import or_, and_
from ..extensions import db
from ..models import Message, User, GroupMember, Group
from ..utils import fail, in_demo, auth_required, toint, notify
bp = Blueprint('messages', __name__, url_prefix='/api/messages')
def is_member(gid): return Group.query.filter_by(id=gid, is_demo=in_demo()).first() and GroupMember.query.filter_by(group_id=gid, user_id=g.user.id).first()

@bp.post('')
@auth_required()
def send():
    d = request.get_json(silent=True) or {}; body = str(d.get('body', '')).strip(); gid, to = toint(d.get('group_id')), toint(d.get('to_user_id'))
    if not 1 <= len(body) <= 2000: return fail('Write a message of 1 to 2000 characters', 422, fields={'body': 'Message is empty or too long'})
    if (gid is None) == (to is None): return fail('Send to either to_user_id or group_id', 422)
    if gid is not None:
        if not is_member(gid): return fail('Only group members can post here', 403)
        m = Message(sender_id=g.user.id, group_id=gid, body=body, is_demo=in_demo())
    else:
        u = db.session.get(User, to)
        if not u or u.id == g.user.id or u.role == 'admin' or u.is_demo != in_demo() or u.status != 'active': return fail('Recipient not found', 404)
        m = Message(sender_id=g.user.id, recipient_id=u.id, body=body, is_demo=in_demo()); notify(u.id, 'New message from %s.' % g.user.name)
    db.session.add(m); db.session.commit(); return jsonify(message=m.to_dict()), 201

@bp.get('')
@auth_required(write=False)
def thread():
    other, gid = toint(request.args.get('with')), toint(request.args.get('group_id'))
    if gid is not None:
        if not is_member(gid): return fail('Only group members can read this', 403)
        q = Message.query.filter_by(group_id=gid, is_demo=in_demo())
    elif other is not None:
        q = Message.query.filter(Message.is_demo == in_demo(), or_(and_(Message.sender_id == g.user.id, Message.recipient_id == other), and_(Message.sender_id == other, Message.recipient_id == g.user.id)))
        Message.query.filter_by(sender_id=other, recipient_id=g.user.id, is_read=False, is_demo=in_demo()).update({'is_read': True}); db.session.commit()
    else: return fail('Pass ?with=<user id> or ?group_id=<id>', 422)
    return jsonify(items=[m.to_dict() for m in q.order_by(Message.created_at).limit(200).all()])

@bp.get('/inbox')
@auth_required(write=False)
def inbox():
    ms = Message.query.filter(Message.is_demo == in_demo(), Message.group_id.is_(None), or_(Message.sender_id == g.user.id, Message.recipient_id == g.user.id)).order_by(Message.created_at.desc()).limit(300).all()
    convo = {}
    for m in ms: convo.setdefault(m.recipient_id if m.sender_id == g.user.id else m.sender_id, m)
    return jsonify(items=[dict(userId=k, last=m.to_dict()) for k, m in convo.items()], unread=Message.query.filter_by(recipient_id=g.user.id, is_read=False, is_demo=in_demo()).count())
