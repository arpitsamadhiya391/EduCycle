import os
from datetime import timedelta
from urllib.parse import quote_plus
env = os.environ.get
class Config:
    SECRET_KEY = env('SECRET_KEY')
    JWT_SECRET_KEY = env('JWT_SECRET_KEY')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=int(env('JWT_HOURS', '8')))
    SQLALCHEMY_DATABASE_URI = env('DATABASE_URL') or 'mysql+pymysql://%s:%s@%s:%s/%s?charset=utf8mb4' % (
        quote_plus(env('DB_USER', '')), quote_plus(env('DB_PASSWORD', '')), env('DB_HOST', 'localhost'), env('DB_PORT', '3306'), env('DB_NAME', 'educycle_db'))
    CORS_ORIGINS = [o.strip() for o in env('CORS_ORIGINS', 'http://127.0.0.1:5000,http://localhost:5000').split(',') if o.strip()]
    LIVE_TRANSACTIONS_ENABLED = str(env('LIVE_TRANSACTIONS_ENABLED', 'false')).lower() in ('1', 'true', 'yes')
    DEMO_PASSWORD = env('DEMO_PASSWORD', 'demo-pass-123')  # sample accounts only
class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = 'test'
    JWT_SECRET_KEY = 'test-secret-key-test-secret-key-123'
    SQLALCHEMY_DATABASE_URI = 'sqlite://'
    LIVE_TRANSACTIONS_ENABLED = False
