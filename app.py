import os,sys   
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import initialize_db, database, User, DatabaseOrder, Order, Payment, Subscription, SubscriptionRenewal
from forms import LoginForm, RegisterForm, DatabaseOrderForm
from utils import calculate_mariadb_price, generate_db_credentials, create_mariadb_instance, calculate_mongodb_price
import random
import datetime
import secrets
import logging
from flask_wtf import CSRFProtect
from contextlib import contextmanager


app = Flask(__name__)
app.config.from_object('config.Config')

# Initialize CSRF Protection
csrf = CSRFProtect(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'لطفا وارد حساب کاربری خود شوید'

# Setup logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Database connection management
@app.before_request
def before_request():
    """Connect to database before each request if closed"""
    if database.is_closed():
        database.connect()

@app.teardown_request
def teardown_request(exception=None):
    """Close database connection after each request"""
    if not database.is_closed():
        database.close()

@login_manager.user_loader
def load_user(user_id):
    """Load user with exception handling"""
    try:
        return User.get_or_none(User.id == int(user_id))
    except (ValueError, TypeError):
        logger.warning(f"Invalid user_id: {user_id}")
        return None

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('main.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    form = LoginForm()
    if form.validate_on_submit():
        try:
            user = User.get_or_none(User.username == form.username.data)
            if user and check_password_hash(user.password, form.password.data):
                login_user(user)
                next_page = request.args.get('next')
                return redirect(next_page or url_for('dashboard'))
            else:
                flash('نام کاربری یا رمز عبور اشتباه است', 'danger')
        except Exception as e:
            logger.error(f"Login error: {e}")
            flash('خطا در ورود به سیستم', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            with database.atomic():
                if User.get_or_none(User.username == form.username.data):
                    flash('این نام کاربری قبلا استفاده شده است', 'danger')
                    return render_template('register.html', form=form)
                    
                if User.get_or_none(User.email == form.email.data):
                    flash('این ایمیل قبلا استفاده شده است', 'danger')
                    return render_template('register.html', form=form)
                    
                hashed_password = generate_password_hash(form.password.data)
                user = User(
                    username=form.username.data,
                    email=form.email.data,
                    password=hashed_password
                )
                user.save()
                
                flash('ثبت نام با موفقیت انجام شد. اکنون می‌توانید وارد شوید', 'success')
                return redirect(url_for('login'))
                
        except Exception as e:
            logger.error(f"Registration error: {e}")
            flash('خطا در ثبت نام', 'danger')
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('شما با موفقیت خارج شدید', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    try:
        # دسترسی صحیح به orders از طریق join
        orders = (DatabaseOrder.select()
                 .join(Order)
                 .where(Order.user == current_user.id))
        return render_template('dashboard.html', orders=orders)
    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        flash('خطا در بارگذاری داشبورد', 'danger')
        return redirect(url_for('index'))

# API Endpoint for price calculation
@app.route('/api/calculate-price', methods=['POST'])
@csrf.exempt  # Only for API endpoint
@login_required
def calculate_price_api():
    """API for AJAX price calculation"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid JSON'}), 400
            
        price = calculate_mariadb_price(
            int(data.get('volume_size', 1)),
            int(data.get('memory', 1)),
            int(data.get('cpu_cores', 1)),
            data.get('db_version', '10.4'),
            int(data.get('replication', 0))
        )
        return jsonify({'price': price})
        
    except (ValueError, TypeError) as e:
        logger.error(f"Price calculation error: {e}")
        return jsonify({'error': 'Invalid parameters'}), 400
    except Exception as e:
        logger.error(f"Unexpected error in price calculation: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# Main order route
@app.route('/order', methods=['GET', 'POST'])
@login_required
def order_database():
    """Main order form with CSRF protection"""
    form = DatabaseOrderForm()
    
    if form.validate_on_submit():
        try:
            with database.atomic():
                # Calculate price
                price = calculate_mariadb_price(
                    form.volume_size.data,
                    form.memory.data,
                    form.cpu_cores.data,
                    form.db_version.data,
                    form.replication.data
                )
                
                # Generate credentials
                db_username, db_password, access_url = generate_db_credentials(form.db_name.data)
                
                # Create order
                native_order = Order.create(
                    user=current_user.id,
                    status='pending',
                    total_price=price,
                    description=f'سفارش پایگاه داده {form.db_name.data}'
                )
                
                from uuid import uuid4
                order = DatabaseOrder.create(
                    id=str(uuid4()),
                    order=native_order.id,
                    db_name=form.db_name.data,
                    db_type='mariadb',
                    volume_size=form.volume_size.data,
                    memory=form.memory.data,
                    cpu_cores=form.cpu_cores.data,
                    db_version=form.db_version.data,
                    replication=form.replication.data,
                    price_per_month=price,
                    db_username=db_username,
                    db_password=db_password,
                    access_url=access_url
                )
                
                # Create actual database instance
                create_mariadb_instance(order)
                
                flash('پایگاه داده شما با موفقیت ایجاد شد', 'success')
                return redirect(url_for('order_success', order_id=native_order.id))
                
        except Exception as e:
            logger.error(f"Order creation error: {e}")
            flash('خطا در ایجاد سفارش. لطفا مجددا تلاش کنید.', 'danger')
            database.rollback()
    
    return render_template('order.html', form=form)

# Redirect for old route
@app.route('/order/database', methods=['GET', 'POST'])
@login_required
def order_database_redirect():
    """Redirect to main order page"""
    return redirect(url_for('order_database'))

@app.route('/pay/order/<int:order_id>', methods=['GET', 'POST'])
@login_required
def pay_order(order_id):
    """Payment processing with enhanced security"""
    try:
        order = Order.get_or_none((Order.id == order_id) & (Order.user == current_user.id))
        
        if not order:
            flash('سفارش مورد نظر یافت نشد', 'danger')
            return redirect(url_for('dashboard'))
            
        # Check for existing payments
        existing_payment = Payment.get_or_none(
            (Payment.order == order_id) & 
            (Payment.status == 'completed')
        )
        
        if existing_payment:
            flash('این سفارش قبلاً پرداخت شده است', 'info')
            return redirect(url_for('dashboard'))
            
        # Handle payment
        if request.method == 'POST':
            # Simulate payment processing
            transaction_id = f"TRX-{secrets.token_hex(8)}"
            
            with database.atomic():
                payment = Payment.create(
                    order=order_id,
                    amount=order.total_price,
                    status='completed',
                    transaction_id=transaction_id
                )
                
                order.status = 'active'
                order.save()
                
                # Create subscriptions
                create_subscriptions(order)
                
                flash('پرداخت با موفقیت انجام شد', 'success')
                return redirect(url_for('payment_success', payment_id=payment.id))
        
        return render_template('pay_order.html', order=order)
            
    except Exception as e:
        logger.error(f"Payment processing error: {e}")
        flash('خطا در پردازش پرداخت', 'danger')
        return redirect(url_for('dashboard'))

def create_subscriptions(order):
    """Helper method to create subscriptions safely"""
    try:
        for db_order in order.database_orders:
            subscription = Subscription.get_or_none(
                Subscription.database_order == db_order.id
            )
            
            if not subscription:
                Subscription.create(
                    database_order=db_order.id,
                    start_date=datetime.datetime.now(),
                    end_date=datetime.datetime.now() + datetime.timedelta(days=30),
                    status='active'
                )
            else:
                subscription.status = 'active'
                subscription.end_date = datetime.datetime.now() + datetime.timedelta(days=30)
                subscription.save()
                
    except Exception as e:
        logger.error(f"Subscription creation error: {e}")
        raise

@app.route('/payment/success/<int:payment_id>')
@login_required
def payment_success(payment_id):
    """Payment success page"""
    try:
        payment = Payment.get_or_none(Payment.id == payment_id)
        
        if not payment or payment.order.user != current_user.id:
            flash('پرداخت مورد نظر یافت نشد', 'danger')
            return redirect(url_for('dashboard'))
        
        return render_template('payment_success.html', payment=payment)
        
    except Exception as e:
        logger.error(f"Payment success error: {e}")
        flash('خطا در نمایش صفحه پرداخت', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/order/success/<int:order_id>')
@login_required
def order_success(order_id):
    """Order success page"""
    try:
        order = Order.get_or_none(
            (Order.id == order_id) & 
            (Order.user == current_user.id)
        )
        
        if not order:
            flash('سفارش مورد نظر یافت نشد.', 'danger')
            return redirect(url_for('dashboard'))
        
        db_orders = list(order.database_orders)
        
        return render_template('order_success.html', order=order, db_orders=db_orders)
        
    except Exception as e:
        logger.error(f"Order success error: {e}")
        flash('خطا در نمایش صفحه سفارش', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/subscription/renew/<db_id>', methods=['GET', 'POST'])
@login_required
def renew_subscription(db_id):
    """Subscription renewal"""
    try:
        db_order = DatabaseOrder.get_or_none(DatabaseOrder.id == db_id)
        
        if not db_order or db_order.order.user != current_user.id:
            flash('پایگاه داده مورد نظر یافت نشد', 'danger')
            return redirect(url_for('dashboard'))
        
        subscription = Subscription.get_or_none(Subscription.database_order == db_id)
        
        if not subscription:
            flash('این پایگاه داده هنوز اشتراکی ندارد', 'warning')
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            with database.atomic():
                order = Order.create(
                    user=current_user.id,
                    total_price=db_order.price_per_month,
                    status='pending',
                    description=f'تمدید اشتراک پایگاه داده {db_order.db_name}'
                )
                
                renewal = SubscriptionRenewal.create(
                    subscription=subscription.id,
                    order=order.id,
                    renewal_months=1,
                    price=db_order.price_per_month,
                    status='pending'
                )
            
            return redirect(url_for('pay_order', order_id=order.id))
        
        return render_template('renew_subscription.html', 
                              db_order=db_order, 
                              subscription=subscription,
                              datetime=datetime)
                              
    except Exception as e:
        logger.error(f"Subscription renewal error: {e}")
        flash('خطا در تمدید اشتراک', 'danger')
        return redirect(url_for('dashboard'))

if __name__ == '__main__':
    initialize_db()
    app.run(debug=False, host='0.0.0.0', port=5000)