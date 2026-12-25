from functools import wraps
from flask import jsonify, current_app, g
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from .extensions import db
from .models import User, PlatformSetting, ActivityLog, Notification

def fail(msg, code=400, **extra): return jsonify(error=msg, **extra), code
def get_mode():  # the server, not the browser, decides the mode
    s = db.session.get(PlatformSetting, 'mode')
    return s.value if s and s.value in ('demo', 'live') else 'demo'
def in_demo(): return get_mode() == 'demo'
def live_gate():
    if get_mode() == 'live' and not current_app.config['LIVE_TRANSACTIONS_ENABLED']:
        return fail('Live Mode is read-only until backend verification is complete (LIVE_TRANSACTIONS_ENABLED=false).', 503)
def log(action, detail=''):
    db.session.add(ActivityLog(user_id=getattr(g, 'user', None) and g.user.id, action=action, detail=detail[:250], is_demo=in_demo()))

def auth_required(admin=False, write=True):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **k):
            verify_jwt_in_request()
            u = db.session.get(User, int(get_jwt_identity()))  # role is always read from the database, never from the token
            if not u or u.status != 'active': return fail('Account not found or suspended', 401)
            if admin and u.role != 'admin': return fail('Administrator access required', 403)
            if u.role != 'admin' and u.is_demo != in_demo(): return fail('This account does not belong to the current platform mode', 403)
            if write and not admin and (blocked := live_gate()): return blocked
            g.user = u
            return fn(*a, **k)
        return wrapper
    return deco

def notify(user_id, msg):  # added to the caller's transaction; the caller commits
    db.session.add(Notification(user_id=user_id, message=msg[:250], is_demo=in_demo()))

def toint(v):
    try: return int(v)
    except (TypeError, ValueError): return None
