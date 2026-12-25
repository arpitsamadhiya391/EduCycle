from flask import Blueprint, request, jsonify, g
from ..extensions import db
from ..models import Group, GroupMember
from ..utils import fail, in_demo, auth_required, log
bp = Blueprint('groups', __name__, url_prefix='/api/groups')
def grp(gid): return Group.query.filter_by(id=gid, is_demo=in_demo()).first()
def dct(x): return dict(id=x.id, name=x.name, desc=x.description or '', loc=x.location, members=GroupMember.query.filter_by(group_id=x.id).count(), demo=x.is_demo)
def member(gid): return GroupMember.query.filter_by(group_id=gid, user_id=g.user.id).first()

@bp.get('')
def items():
    q = Group.query.filter_by(is_demo=in_demo())
    if request.args.get('loc', '').strip(): q = q.filter(Group.location.ilike('%' + request.args['loc'].strip() + '%'))
    return jsonify(items=[dct(x) for x in q.order_by(Group.name).limit(100).all()])

@bp.get('/<int:gid>')
def one(gid):
    x = grp(gid); return jsonify(group=dct(x)) if x else fail('Group not found', 404)

@bp.post('')
@auth_required()
def create():
    d = request.get_json(silent=True) or {}; name, loc = str(d.get('name', '')).strip(), str(d.get('loc', '')).strip(); e = {}
    if not 3 <= len(name) <= 100: e['name'] = 'Use 3 to 100 characters'
    if not loc: e['loc'] = 'Enter a location'
    if e: return fail('Please fix the highlighted fields', 422, fields=e)
    if Group.query.filter_by(is_demo=in_demo(), name=name).first(): return fail('A group with this name already exists', 409, fields={'name': 'Name already used'})
    x = Group(name=name, description=str(d.get('desc', ''))[:500], location=loc[:100], creator_id=g.user.id, is_demo=in_demo())
    db.session.add(x); db.session.flush(); db.session.add(GroupMember(group_id=x.id, user_id=g.user.id, role='admin')); log('group.create', name); db.session.commit()
    return jsonify(group=dct(x)), 201

@bp.post('/<int:gid>/join')
@auth_required()
def join(gid):
    if not grp(gid): return fail('Group not found', 404)
    if member(gid): return jsonify(ok=True, joined=False)
    db.session.add(GroupMember(group_id=gid, user_id=g.user.id)); db.session.commit(); return jsonify(ok=True, joined=True), 201

@bp.post('/<int:gid>/leave')
@auth_required()
def leave(gid):
    x = grp(gid)
    if not x: return fail('Group not found', 404)
    if x.creator_id == g.user.id: return fail('The group creator cannot leave the group', 409)
    GroupMember.query.filter_by(group_id=gid, user_id=g.user.id).delete(); db.session.commit(); return jsonify(ok=True)

@bp.get('/<int:gid>/members')
@auth_required(write=False)
def members(gid):
    if not grp(gid): return fail('Group not found', 404)
    if not member(gid): return fail('Only members can see the member list', 403)
    return jsonify(items=[dict(id=m.user_id, name=m.user.name, role=m.role) for m in GroupMember.query.filter_by(group_id=gid).all()])
