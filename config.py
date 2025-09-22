
from datetime import timedelta
import os,sys   
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
from dotenv import load_dotenv

# بارگذاری فایل .env از مسیر پروژه
env_path = os.path.join(BASE_DIR, '.env')
load_dotenv(dotenv_path=env_path)

class Config:
    # استفاده از مقدار پیش‌فرض اگر SECRET_KEY وجود ندارد
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-temp-secret-key-change-in-production')
    
    # دیتابیس
    DATABASE_PATH = os.environ.get('DATABASE_PATH', os.path.join('instance', 'cloud_db_platform.db'))
    DATABASE = {
        'name': DATABASE_PATH,
        'engine': 'peewee.SqliteDatabase',
        'pragmas': {
            'journal_mode': 'wal',
            'cache_size': -1024 * 64,
            'foreign_keys': 1,
            'ignore_check_constraints': 0,
            'synchronous': 0
        }
    }
    
    # تنظیمات session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = os.environ.get('FLASK_ENV') == 'production'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # تنظیمات CSRF
    WTF_CSRF_TIME_LIMIT = 3600
    
    # تنظیمات upload
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

class PricingConfig:
    """پیکربندی قیمت‌گذاری برای پایگاه‌های داده"""
    
    # قیمت‌های پایه برای MariaDB
    MARIADB_BASE_PRICE = 100000
    MONGODB_BASE_PRICE = 120000
    
    # قیمت‌های منابع
    VOLUME_PRICE_PER_GB = 5000
    MEMORY_PRICE_PER_GB = 10000  
    CPU_PRICE_PER_CORE = 20000
    
    # ضرایب نسخه‌ها
    VERSION_MULTIPLIERS = {
        '10.3': 1.0,    '10.4': 1.1,    '10.5': 1.2,    '10.6': 1.3,
        '10.7': 1.35,   '10.8': 1.4,    '10.9': 1.45,   '10.10': 1.5,
        '10.11': 1.6,   '11.0': 1.7,    '11.1': 1.8,    '11.2': 1.9,
        '11.3': 2.0,    '11.4': 2.1,    '6.0': 1.2,     '7.0': 1.4,
    }
    
    # هزینه‌های replication
    REPLICATION_COSTS = {
        0: 0,       1: 50000,    2: 100000,   3: 150000,
        4: 200000,  5: 250000
    }
    
    # محدودیت‌های منابع
    RESOURCE_LIMITS = {
        'volume_size': {'min': 1, 'max': 10000},
        'memory': {'min': 1, 'max': 512},
        'cpu_cores': {'min': 1, 'max': 64},
        'replication': {'min': 0, 'max': 5}
    }

# تنظیمات development
class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

# استفاده از development config به صورت پیش‌فرض
config = DevelopmentConfig