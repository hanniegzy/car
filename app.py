# app.py
import os
import json
import logging
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy

# 初始化Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)  # 用于session加密
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///car_rental.db'  # SQLite数据库
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db = SQLAlchemy(app)

# 配置日志
logging.basicConfig(
    filename='operation.log',
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 数据库模型
class User(db.Model):
    """用户表"""
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)  # 实际应用中应存储加密后的密码
    user_type = db.Column(db.String(20), nullable=False)  # 'admin' 或 'customer'

class Car(db.Model):
    """车辆表"""
    __tablename__ = 'cars'
    car_id = db.Column(db.Integer, primary_key=True)
    license_plate = db.Column(db.String(20), unique=True, nullable=False)
    model = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='available')  # 'available'/'rented'

class Rental(db.Model):
    """租赁记录表"""
    __tablename__ = 'rentals'
    rental_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    car_id = db.Column(db.Integer, db.ForeignKey('cars.car_id'))
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime, nullable=True)

# 辅助函数：验证用户
def verify_user(username, password):
    user = User.query.filter_by(username=username, password=password).first()
    if user:
        return {
            'user_id': user.user_id,
            'username': user.username,
            'user_type': user.user_type
        }
    return None

# 路由定义
@app.route('/')
def index():
    """首页跳转"""
    if 'username' in session:
        return redirect(url_for('main_page'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            return jsonify({'success': False, 'message': '请输入用户名和密码！'})

        user = verify_user(username, password)
        if user:
            session['username'] = username
            session['user_type'] = user['user_type']
            session['user_id'] = user['user_id']
            logger.info(f'登录 - 用户: {username}, 类型: {user["user_type"]}')
            return jsonify({'success': True, 'message': '登录成功！', 'user_type': user['user_type']})
        else:
            logger.warning(f"登录失败: 用户名或密码错误 - {username}")
            return jsonify({'success': False, 'message': '用户名或密码错误！'})

    if 'username' in session:
        return redirect(url_for('main_page'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    """退出登录"""
    username = session.get('username', '未知用户')
    logger.info(f'退出登录 - 用户: {username}')
    session.clear()
    return redirect(url_for('login'))

@app.route('/main')
def main_page():
    """主页面"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    user_type = session['user_type']
    if user_type == 'admin':
        cars = Car.query.all()
        return render_template('admin_main.html', cars=cars)
    else:
        available_cars = Car.query.filter_by(status='available').all()
        return render_template('customer_main.html', cars=available_cars)

@app.route('/car/rent/<int:car_id>', methods=['POST'])
def rent_car(car_id):
    """租赁车辆"""
    if 'username' not in session or session['user_type'] != 'customer':
        return jsonify({'success': False, 'message': '权限不足'})
    
    car = Car.query.get(car_id)
    if not car or car.status != 'available':
        return jsonify({'success': False, 'message': '车辆不可用'})
    
    car.status = 'rented'
    # 实际应用中需要添加租赁时间记录
    db.session.commit()
    logger.info(f'租赁车辆 - 用户: {session["username"]}, 车辆: {car.license_plate}')
    return jsonify({'success': True, 'message': '租赁成功'})

@app.route('/car/return/<int:car_id>', methods=['POST'])
def return_car(car_id):
    """归还车辆"""
    if 'username' not in session or session['user_type'] != 'admin':
        return jsonify({'success': False, 'message': '权限不足'})
    
    car = Car.query.get(car_id)
    if not car or car.status != 'rented':
        return jsonify({'success': False, 'message': '车辆状态错误'})
    
    car.status = 'available'
    db.session.commit()
    logger.info(f'归还车辆 - 管理员: {session["username"]}, 车辆: {car.license_plate}')
    return jsonify({'success': True, 'message': '归还成功'})

# 初始化数据库
with app.app_context():
    db.create_all()
    # 添加测试数据
    if not User.query.first():
        db.session.add(User(username='admin', password='admin123', user_type='admin'))
        db.session.add(User(username='user1', password='user123', user_type='customer'))
        db.session.add(Car(license_plate='ABC123', model='丰田凯美瑞', status='available'))
        db.session.add(Car(license_plate='DEF456', model='本田雅阁', status='available'))
        db.session.commit()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)