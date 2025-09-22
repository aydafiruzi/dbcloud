import random
import string
from config import PricingConfig
import secrets
import os,sys   
BASE_DIR = os.path.dirname(os.path.abspath(__file__))



def calculate_database_price(db_type, version, volume_size, memory, cpu_cores, replication):
    """
    محاسبه قیمت ماهانه برای پایگاه داده‌ها به صورت یکپارچه
    
    Args:
        db_type: نوع پایگاه داده ('mariadb' یا 'mongodb')
        version: نسخه پایگاه داده
        volume_size: حجم ذخیره سازی (GB)
        memory: حافظه (GB) 
        cpu_cores: تعداد هسته‌های پردازنده
        replication: تعداد replicaها
    
    Returns:
        int: قیمت ماهانه
    """
    try:
        # تبدیل ورودی‌ها به عدد
        volume_size = int(volume_size)
        memory = int(memory)
        cpu_cores = int(cpu_cores)
        replication = int(replication)
    except (ValueError, TypeError):
        raise ValueError("پارامترهای ورودی باید عددی باشند")
    
    # اعتبارسنجی مقادیر
    if volume_size < 1 or volume_size > 1000:
        raise ValueError("حجم باید بین 1 تا 1000 گیگابایت باشد")
    
    if memory < 1 or memory > 64:
        raise ValueError("حافظه باید بین 1 تا 64 گیگابایت باشد")
    
    if cpu_cores < 1 or cpu_cores > 32:
        raise ValueError("تعداد هسته‌ها باید بین 1 تا 32 باشد")
    
    if replication < 0 or replication > 2:
        raise ValueError("تعداد replicaها باید بین 0 تا 2 باشد")
    
    # محاسبه قیمت پایه بر اساس نوع پایگاه داده
    if db_type == 'mariadb':
        base_price = PricingConfig.BASE_PRICE
    elif db_type == 'mongodb':
        base_price = PricingConfig.BASE_PRICE * 1.2  # MongoDB 20% گرانتر
    else:
        raise ValueError("نوع پایگاه داده پشتیبانی نمی‌شود")
    
    # اعمال ضریب نسخه
    version_multiplier = PricingConfig.VERSION_MULTIPLIERS.get(version, 1.0)
    
    # محاسبه هزینه منابع
    volume_cost = volume_size * PricingConfig.VOLUME_PRICE_PER_GB
    memory_cost = memory * PricingConfig.MEMORY_PRICE_PER_GB
    cpu_cost = cpu_cores * PricingConfig.CPU_PRICE_PER_CORE
    
    # محاسبه قیمت پایه با درنظرگیری نسخه
    base_cost = (base_price + volume_cost + memory_cost + cpu_cost) * version_multiplier
    
    # اعمال هزینه replication
    replication_cost = PricingConfig.REPLICATION_COSTS.get(replication, 0)
    
    # محاسبه قیمت نهایی
    total_price = int(base_cost + replication_cost)
    
    return total_price

def generate_secure_password(length=16):
    """
    تولید رمز عبور امن برای پایگاه داده
    
    Args:
        length: طول رمز عبور (پیش‌فرض: 16)
    
    Returns:
        str: رمز عبور امن
    """
    if length < 12:
        raise ValueError("طول رمز عبور باید حداقل 12 کاراکتر باشد")
    
    # کاراکترهای مجاز
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    digits = string.digits
    symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    # اطمینان از وجود حداقل یک کاراکتر از هر نوع
    password = [
        secrets.choice(uppercase),
        secrets.choice(lowercase), 
        secrets.choice(digits),
        secrets.choice(symbols)
    ]
    
    # تکمیل رمز عبور با کاراکترهای تصادفی
    all_chars = uppercase + lowercase + digits + symbols
    password += [secrets.choice(all_chars) for _ in range(length - 4)]
    
    # ترکیب تصادفی
    secrets.SystemRandom().shuffle(password)
    
    return ''.join(password)

def generate_db_credentials(db_name):
    """
    تولید اطلاعات دسترسی برای پایگاه داده
    
    Args:
        db_name: نام پایگاه داده
    
    Returns:
        tuple: (username, password, access_url)
    """
    # تولید نام کاربری امن
    safe_db_name = db_name.lower().replace('-', '_')[:20]
    random_suffix = secrets.token_hex(4)
    username = f"user_{safe_db_name}_{random_suffix}"
    
    # تولید رمز عبور امن
    password = generate_secure_password()
    
    # تولید URL دسترسی
    access_url = f"db-{safe_db_name}.dbcloud.example.com:3306"
    
    return username, password, access_url

def create_mariadb_instance(order):
    """
    ایجاد instance پایگاه داده MariaDB
    
    Args:
        order: شیء سفارش پایگاه داده
    
    Returns:
        bool: True در صورت موفقیت
    """
    # در پیاده‌سازی واقعی، این تابع با cloud APIs یا Docker ارتباط برقرار می‌کند
    # این یک پیاده‌سازی mock است
    
    try:
        # شبیه‌سازی ایجاد instance
        print(f"Creating MariaDB instance: {order.db_name}")
        print(f"Version: {order.db_version}")
        print(f"Resources: {order.cpu_cores} CPU, {order.memory}GB RAM, {order.volume_size}GB Storage")
        print(f"Replication: {order.replication} replicas")
        
        # شبیه‌سازی تاخیر در ایجاد
        import time
        time.sleep(2)
        
        return True
        
    except Exception as e:
        print(f"Error creating MariaDB instance: {e}")
        return False

# توابع compatibility برای backward compatibility
def calculate_mariadb_price(volume_size, memory, cpu_cores, db_version, replication):
    """تابع compatibility برای محاسبه قیمت MariaDB"""
    return calculate_database_price('mariadb', db_version, volume_size, memory, cpu_cores, replication)

def calculate_mongodb_price(version, volume_size, memory, cpu_cores, replication):
    """تابع compatibility برای محاسبه قیمت MongoDB"""
    return calculate_database_price('mongodb', version, volume_size, memory, cpu_cores, replication)

def generate_random_password(length=12):
    """تابع compatibility برای تولید رمز عبور"""
    return generate_secure_password(length)