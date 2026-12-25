from flask import Blueprint, request, jsonify, current_app
from ..extensions import db
from ..models import PlatformSetting, User, Book, BorrowRecord, BorrowRequest, Report
from ..utils import fail, get_mode, in_demo, auth_required, log
from ..services.demo_seed import reset_demo
bp = Blueprint('admin', __name__, url_prefix='/api')

@bp.get('/mode')  # public: lets the frontend show the current mode. The server still enforces it on every request.
def mode(): return jsonify(mode=get_mode(), live_transactions_enabled=current_app.config['LIVE_TRANSACTIONS_ENABLED'])

@bp.put('/admin/mode')
@auth_required(admin=True, write=False)
def set_mode():
    d = request.get_json(silent=True) or {}
    if d.get('mode') not in ('demo', 'live'): return fail('mode must be "demo" or "live"', 422)
    if d.get('confirm') is not True: return fail('Switching the platform mode needs confirm: true', 422)
    s = db.session.get(PlatformSetting, 'mode') or PlatformSetting(key='mode', value='demo')
    s.value = d['mode']; db.session.add(s); log('admin.mode', d['mode']); db.session.commit()
    return mode()

@bp.post('/admin/demo/reset')
@auth_required(admin=True, write=False)
def demo_reset():
    reset_demo(); return jsonify(ok=True, message='Demo data restored. Live data was not touched.')

@bp.get('/admin/stats')
@auth_required(admin=True, write=False)
def stats():
    d = in_demo()
    return jsonify(mode=get_mode(), users=User.query.filter_by(is_demo=d).count(), books=Book.query.filter_by(is_demo=d).count(),
                   active_borrowings=BorrowRecord.query.filter_by(is_demo=d, status='active').count(), pending_requests=BorrowRequest.query.filter_by(is_demo=d, status='pending').count())

@bp.get('/admin/reports')
@auth_required(admin=True, write=False)
def reports():
    rs = Report.query.filter_by(is_demo=in_demo(), status=request.args.get('status', 'open')).order_by(Report.created_at.desc()).limit(200).all()
    return jsonify(items=[r.to_dict() for r in rs])

@bp.post('/admin/reports/<int:rid>/resolve')
@auth_required(admin=True, write=False)
def resolve(rid):
    from flask import g
    r = Report.query.filter_by(id=rid, is_demo=in_demo()).first()
    if not r: return fail('Report not found', 404)
    if r.status != 'open': return fail('Report already resolved', 409)
    r.status, r.resolved_by_id = 'resolved', g.user.id; log('admin.report.resolve', str(rid)); db.session.commit(); return jsonify(report=r.to_dict())

@bp.get('/admin/users')
@auth_required(admin=True, write=False)
def users():
    return jsonify(items=[u.to_dict() for u in User.query.filter_by(is_demo=in_demo(), role='user').order_by(User.created_at.desc()).limit(500).all()])

@bp.post('/admin/users/<int:uid>/<action>')
@auth_required(admin=True, write=False)
def user_status(uid, action):
    if action not in ('suspend', 'activate'): return fail('Unknown action', 404)
    u = User.query.filter_by(id=uid, is_demo=in_demo()).first()
    if not u or u.role == 'admin': return fail('User not found', 404)
    u.status = 'suspended' if action == 'suspend' else 'active'; log('admin.user.' + action, str(uid)); db.session.commit(); return jsonify(user=u.to_dict())
