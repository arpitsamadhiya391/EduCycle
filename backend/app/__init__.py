import os, click
from flask import Flask, jsonify, send_from_directory, abort
from werkzeug.exceptions import HTTPException
from .config import Config
from .extensions import db, migrate, jwt, cors
FRONTEND = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ALLOWED = ('.html', '.css', '.js', '.svg', '.png', '.jpg', '.jpeg', '.webp', '.ico')

def create_app(config=None):
    app = Flask(__name__); app.config.from_object(config or Config)
    if not app.config.get('TESTING') and not (app.config['SECRET_KEY'] and app.config['JWT_SECRET_KEY']):
        raise RuntimeError('Set SECRET_KEY and JWT_SECRET_KEY in backend/.env (see .env.example)')
    db.init_app(app); migrate.init_app(app, db); jwt.init_app(app)
    cors.init_app(app, resources={r'/api/*': {'origins': app.config['CORS_ORIGINS']}})
    from . import models
    from .routes import auth, books, borrowing, admin, donations, wishlist, notifications, dashboard, users, groups, messages, reviews, reports
    for m in (auth, books, borrowing, admin, donations, wishlist, notifications, dashboard, users, groups, messages, reviews, reports): app.register_blueprint(m.bp)
    from .utils import fail

    @jwt.unauthorized_loader
    def _a(m): return fail('Authentication required', 401)
    @jwt.invalid_token_loader
    def _b(m): return fail('Invalid token', 401)
    @jwt.expired_token_loader
    def _c(h, p): return fail('Session expired. Please log in again.', 401)
    @jwt.revoked_token_loader
    def _d(h, p): return fail('You have been logged out', 401)
    @jwt.token_in_blocklist_loader
    def _e(h, p): return models.TokenBlocklist.query.filter_by(jti=p['jti']).first() is not None

    @app.errorhandler(Exception)
    def _err(e):
        if isinstance(e, HTTPException): return fail(e.description, e.code)
        db.session.rollback(); app.logger.exception(e)
        return fail('Something went wrong on the server', 500)

    @app.get('/')
    @app.get('/<path:p>')
    def frontend(p='index.html'):  # serves only whitelisted static file types, never backend/ or dotfiles
        parts = p.split('/')
        if parts[0] == 'backend' or any(x.startswith('.') for x in parts) or not p.lower().endswith(ALLOWED): abort(404)
        return send_from_directory(FRONTEND, p)

    @app.cli.command('init-db')
    def init_db(): db.create_all(); click.echo('Tables created.')
    @app.cli.command('seed-demo')
    def seed(): from .services.demo_seed import reset_demo; reset_demo(); click.echo('Demo data loaded.')
    @app.cli.command('create-admin')
    @click.option('--name', prompt=True, default='Administrator')
    @click.option('--email', prompt=True)
    @click.password_option()
    def create_admin(name, email, password):
        if len(password) < 8 or models.User.query.filter_by(email=email.lower()).first(): raise click.ClickException('Weak password or email already exists')
        u = models.User(name=name, email=email.lower(), role='admin', is_demo=False); u.set_password(password); db.session.add(u); db.session.commit(); click.echo('Admin created.')
    return app
