from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Regexp
import re
import os,sys   
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class BaseForm(FlaskForm):
    """فرم پایه با متدهای کمکی"""
    
    def validate_db_name(self, field):
        """اعتبارسنجی نام پایگاه داده"""
        db_name = field.data
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]{2,29}$', db_name):
            raise ValueError('نام پایگاه داده باید با حرف شروع شده و فقط شامل حروف، اعداد و زیرخط باشد')

class LoginForm(FlaskForm):
    username = StringField('نام کاربری', validators=[DataRequired()])
    password = PasswordField('رمز عبور', validators=[DataRequired()])
    submit = SubmitField('ورود')

class RegisterForm(FlaskForm):
    username = StringField('نام کاربری', validators=[
        DataRequired(), 
        Length(min=4, max=25),
        Regexp(r'^[a-zA-Z][a-zA-Z0-9_]{3,24}$', 
               message='نام کاربری باید با حرف شروع شده و فقط شامل حروف، اعداد و زیرخط باشد')
    ])
    email = StringField('ایمیل', validators=[DataRequired(), Email()])
    password = PasswordField('رمز عبور', validators=[
        DataRequired(), 
        Length(min=8, message='رمز عبور باید حداقل ۸ کاراکتر باشد'),
        Regexp(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$',
               message='رمز عبور باید شامل حروف بزرگ، کوچک، عدد و کاراکتر ویژه باشد')
    ])
    confirm_password = PasswordField('تکرار رمز عبور', validators=[
        DataRequired(), 
        EqualTo('password', message='رمز عبور و تکرار آن باید یکسان باشند')
    ])
    submit = SubmitField('ثبت نام')

class DatabaseOrderForm(BaseForm):
    db_name = StringField('نام پایگاه داده', validators=[
        DataRequired(),
        Length(min=3, max=30),
        Regexp(r'^[a-zA-Z][a-zA-Z0-9_]{2,29}$', 
               message='نام پایگاه داده باید با حرف شروع شده و فقط شامل حروف، اعداد و زیرخط باشد')
    ])
    volume_size = IntegerField('حجم (گیگابایت)', validators=[
        DataRequired(), 
        NumberRange(min=1, max=10000, message='حجم باید بین ۱ تا ۱۰۰۰۰ گیگابایت باشد')
    ])
    memory = IntegerField('حافظه (گیگابایت)', validators=[
        DataRequired(), 
        NumberRange(min=1, max=512, message='حافظه باید بین ۱ تا ۵۱۲ گیگابایت باشد')
    ])
    cpu_cores = IntegerField('تعداد هسته‌های پردازنده', validators=[
        DataRequired(), 
        NumberRange(min=1, max=64, message='تعداد هسته‌ها باید بین ۱ تا ۶۴ باشد')
    ])
    db_type = SelectField('نوع پایگاه داده', choices=[
        ('mariadb', 'MariaDB'),
        ('mongodb', 'MongoDB')
    ], validators=[DataRequired()])
    db_version = SelectField('نسخه پایگاه داده', validators=[DataRequired()])
    replication = SelectField('تعداد نسخه‌های تکراری', choices=[
        (0, 'بدون تکرار'),
        (1, '۱ نسخه تکراری'),
        (2, '۲ نسخه تکراری'),
        (3, '۳ نسخه تکراری'),
        (4, '۴ نسخه تکراری'),
        (5, '۵ نسخه تکراری')
    ], coerce=int, validators=[
        NumberRange(min=0, max=5, message='تعداد replicaها باید بین ۰ تا ۵ باشد')
    ])
    submit = SubmitField('سفارش')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # تنظیم dynamic choices برای نسخه‌ها
        self.db_version.choices = self.get_db_version_choices()
    
    def get_db_version_choices(self):
        """ایجاد choices برای نسخه‌های پایگاه داده"""
        db_type = self.db_type.data if self.db_type.data else 'mariadb'
        
        if db_type == 'mariadb':
            return [
                ('10.3', 'MariaDB 10.3'),
                ('10.4', 'MariaDB 10.4'),
                ('10.5', 'MariaDB 10.5'),
                ('10.6', 'MariaDB 10.6'),
                ('10.7', 'MariaDB 10.7'),
                ('10.8', 'MariaDB 10.8'),
                ('10.9', 'MariaDB 10.9'),
                ('10.10', 'MariaDB 10.10'),
                ('10.11', 'MariaDB 10.11'),
                ('11.0', 'MariaDB 11.0'),
                ('11.1', 'MariaDB 11.1'),
                ('11.2', 'MariaDB 11.2'),
                ('11.3', 'MariaDB 11.3'),
                ('11.4', 'MariaDB 11.4')
            ]
        else:  # mongodb
            return [
                ('6.0', 'MongoDB 6.0'),
                ('7.0', 'MongoDB 7.0')
            ]

class RenewSubscriptionForm(FlaskForm):
    renewal_months = SelectField('مدت تمدید (ماه)', choices=[
        (1, '۱ ماه'),
        (3, '۳ ماه'),
        (6, '۶ ماه'),
        (12, '۱۲ ماه')
    ], coerce=int, validators=[DataRequired()])
    submit = SubmitField('تمدید اشتراک')