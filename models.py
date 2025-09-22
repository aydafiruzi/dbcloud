from peewee import *
from flask_login import UserMixin
import datetime
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
import os,sys   
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database connection
database = SqliteDatabase('cloud_db_platform.db')



# مدل پایه
class BaseModel(Model):
    class Meta:
        database = database

# مدل کاربر
class User(UserMixin, BaseModel):
    username = CharField(unique=True, max_length=25)
    email = CharField(unique=True, max_length=100)
    password = CharField(max_length=255)
    created_at = DateTimeField(default=datetime.datetime.now)
    
    def __str__(self):
        return self.username
    
    class Meta:
        table_name = 'users'  # ✅ اضافه شد

# مدل سفارش
class Order(BaseModel):
    user = ForeignKeyField(User, backref='orders', on_delete='CASCADE')  # ✅ on_delete اضافه شد
    status = CharField(
        choices=[('pending', 'در انتظار'), ('active', 'فعال'), ('cancelled', 'لغو شده')], 
        default='pending',
        max_length=20
    )
    total_price = IntegerField()
    created_at = DateTimeField(default=datetime.datetime.now)
    description = CharField(null=True, max_length=200)  # ✅ max_length اضافه شد
    
    class Meta:
        table_name = 'orders'

# مدل سفارش پایگاه داده
class DatabaseOrder(BaseModel):
    id = CharField(primary_key=True, max_length=36)
    order = ForeignKeyField(Order, backref='database_orders', on_delete='CASCADE')  # ✅ on_delete اضافه شد
    db_name = CharField(max_length=50)
    db_type = CharField(max_length=20, default='mariadb')
    volume_size = IntegerField()
    memory = IntegerField()
    cpu_cores = IntegerField()
    db_version = CharField(max_length=10)  # ✅ max_length اضافه شد
    replication = IntegerField(default=0)
    price_per_month = IntegerField()
    db_username = CharField(max_length=50)
    db_password = CharField(max_length=100)
    access_url = CharField(max_length=200)
    created_at = DateTimeField(default=datetime.datetime.now)
    
    def __str__(self):
        return f"{self.db_name} ({self.db_username})"
    
    class Meta:
        table_name = 'database_orders'  # ✅ اضافه شد

# مدل پرداخت
class Payment(BaseModel):
    order = ForeignKeyField(Order, backref='payments', on_delete='CASCADE')  # ✅ on_delete اضافه شد
    amount = IntegerField()
    status = CharField(
        choices=[('pending', 'در انتظار'), ('completed', 'تکمیل شده'), ('failed', 'ناموفق')], 
        default='pending',
        max_length=20
    )
    transaction_id = CharField(unique=True, null=True, max_length=50)
    created_at = DateTimeField(default=datetime.datetime.now)
    
    class Meta:
        table_name = 'payments'

# مدل اشتراک
class Subscription(BaseModel):
    id = CharField(primary_key=True, max_length=36)
    database_order = ForeignKeyField(DatabaseOrder, backref='subscriptions', on_delete='CASCADE')  # ✅ on_delete اضافه شد
    start_date = DateTimeField(default=datetime.datetime.now)
    end_date = DateTimeField()
    status = CharField(
        choices=[('active', 'فعال'), ('expired', 'منقضی شده'), ('cancelled', 'لغو شده')], 
        default='active',
        max_length=20
    )
    
    class Meta:
        table_name = 'subscriptions'

# مدل تمدید اشتراک
class SubscriptionRenewal(BaseModel):
    subscription = ForeignKeyField(Subscription, backref='renewals', on_delete='CASCADE')  # ✅ on_delete اضافه شد
    order = ForeignKeyField(Order, backref='subscription_renewals', on_delete='CASCADE')  # ✅ on_delete اضافه شد
    renewal_months = IntegerField(default=1)
    price = IntegerField()
    status = CharField(
        choices=[('pending', 'در انتظار'), ('completed', 'تکمیل شده'), ('failed', 'ناموفق')], 
        default='pending',
        max_length=20
    )
    created_at = DateTimeField(default=datetime.datetime.now)
    
    class Meta:
        table_name = 'subscription_renewals'

# ایجاد جداول دیتابیس
def initialize_db():
    # ✅ بررسی می‌کنیم اگر از قبل connected نیست
    if database.is_closed():
        database.connect()
    
    try:
        # ایجاد جداول به ترتیب صحیح
        tables = [User, Order, DatabaseOrder, Payment, Subscription, SubscriptionRenewal]
        database.create_tables(tables, safe=True)
        
        # ایجاد کاربر ادمین فقط اگر وجود ندارد
        if not User.select().where(User.username == "admin").exists():
            User.create(
                username="admin",
                password=generate_password_hash("amiraa74"),
                email="a@a.com"
            )
            print("✅ کاربر admin ایجاد شد")
        else:
            print("✅ کاربر admin از قبل وجود دارد")
            
    except Exception as e:
        print(f"❌ خطا در ایجاد دیتابیس: {e}")
        raise
    finally:
        # ✅ فقط اگر connected بودیم، close می‌کنیم
        if not database.is_closed():
            database.close()