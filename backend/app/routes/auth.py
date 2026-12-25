import re
from flask import Blueprint, request, jsonify, g
from flask_jwt_extended import create_access_token, jwt_required, get_jwt
from ..extensions import db
from ..models import User, TokenBlocklist
from ..utils import fail, in_demo, live_gate, log, auth_required
bp = Blueprint('auth', __name__, url_prefix='/api/auth')
EMAIL = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
def token_for(u): return jsonify(token=create_access_token(identity=str(u.id)), user=u.to_dict())

@bp.post('/register')
def register():
    if (blocked := live_gate()): return blocked
    d = request.get_json(silent=True) or {}
    name, email, pw = str(d.get('name', '')).strip(), str(d.get('email', '')).strip().lower(), str(d.get('password', ''))
    e = {}
    if len(name) < 3: e['name'] = 'Enter your full name (3+ characters)'
    if not EMAIL.match(email) or len(email) > 190: e['email'] = 'Enter a valid email address'
    if len(pw) < 8: e['password'] = 'Use at least 8 characters'
    if d.get('confirm') != pw: e['confirm'] = 'Passwords do not match'
    if d.get('type') not in ('Student', 'Lender', 'Donor'): e['type'] = 'Choose a user type'
    if not str(d.get('loc', '')).strip(): e['loc'] = 'Enter your location'
    if e: return fail('Please fix the highlighted fields', 422, fields=e)
    if User.query.filter_by(email=email).first(): return fail('This email is already registered', 409, fields={'email': 'This email is already registered'})
    u = User(name=name, email=email, user_type=d['type'], location=str(d['loc']).strip()[:100], role='user', is_demo=in_demo())  # role is never taken from input
    u.set_password(pw); db.session.add(u); db.session.commit()
    r = token_for(u); r.status_code = 201; return r

@bp.post('/login')
def login():
    d = request.get_json(silent=True) or {}
    u = User.query.filter_by(email=str(d.get('email', '')).strip().lower()).first()
    if not u or not u.check_password(str(d.get('password', ''))) or u.status != 'active': return fail('Invalid email or password', 401)
    if u.role != 'admin':
        if (blocked := live_gate()): return blocked
        if u.is_demo != in_demo(): return fail('Invalid email or password', 401)
    return token_for(u)

@bp.post('/logout')
@jwt_required()
def logout():
    db.session.add(TokenBlocklist(jti=get_jwt()['jti'])); db.session.commit()
    return jsonify(ok=True)

@bp.get('/me')
@auth_required(write=False)
def me(): return jsonify(user=g.user.to_dict())

@bp.put('/me')
@auth_required()
def update_me():
    d = request.get_json(silent=True) or {}
    if 'name' in d:
        if len(str(d['name']).strip()) < 3: return fail('Name is too short', 422, fields={'name': 'Use 3+ characters'})
        g.user.name = str(d['name']).strip()[:100]
    if 'loc' in d: g.user.location = str(d['loc']).strip()[:100]
    if 'about' in d: g.user.about = str(d['about']).strip()[:1000]
    db.session.commit(); return jsonify(user=g.user.to_dict())
