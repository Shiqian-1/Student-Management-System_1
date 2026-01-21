from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from dotenv import load_dotenv
from models import db, Admin, Department, Position, Member, ChangeRecord
from database import init_db, add_department, update_department, delete_department, add_position, update_position, delete_position, add_member, update_member, delete_member, get_statistics

load_dotenv()

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///student_council.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
HOST = os.environ.get('HOST', '0.0.0.0')
PORT = int(os.environ.get('PORT', 5000))

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

db.init_app(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.before_request
def require_login():
    if request.endpoint not in ['login', 'static'] and 'user_id' not in session:
        return redirect(url_for('login'))

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('请输入用户名和密码', 'error')
            return render_template('login.html')
        
        admin = Admin.query.filter_by(username=username).first()
        
        if admin and admin.check_password(password):
            session['user_id'] = admin.id
            session['username'] = admin.username
            flash('登录成功', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('用户名或密码错误', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    stats = get_statistics()
    return render_template('dashboard.html', stats=stats)

@app.route('/departments', methods=['GET', 'POST'])
def departments():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        if not name:
            flash('部门名称不能为空', 'error')
        else:
            try:
                add_department(name, description)
                flash('部门添加成功', 'success')
            except:
                flash('部门名称已存在', 'error')
        
        return redirect(url_for('departments'))
    
    departments = Department.query.all()
    return render_template('departments.html', departments=departments)

@app.route('/departments/<int:department_id>/edit', methods=['POST'])
def edit_department(department_id):
    name = request.form.get('name')
    description = request.form.get('description')
    
    if not name:
        flash('部门名称不能为空', 'error')
    else:
        try:
            update_department(department_id, name, description)
            flash('部门更新成功', 'success')
        except:
            flash('部门名称已存在', 'error')
    
    return redirect(url_for('departments'))

@app.route('/departments/<int:department_id>/delete', methods=['POST'])
def delete_department_route(department_id):
    if delete_department(department_id):
        flash('部门删除成功', 'success')
    else:
        flash('无法删除：该部门下还有成员', 'error')
    
    return redirect(url_for('departments'))

@app.route('/positions', methods=['GET', 'POST'])
def positions():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        
        if not title:
            flash('职位名称不能为空', 'error')
        else:
            try:
                add_position(title, description)
                flash('职位添加成功', 'success')
            except:
                flash('职位名称已存在', 'error')
        
        return redirect(url_for('positions'))
    
    positions = Position.query.all()
    return render_template('positions.html', positions=positions)

@app.route('/positions/<int:position_id>/edit', methods=['POST'])
def edit_position(position_id):
    title = request.form.get('title')
    description = request.form.get('description')
    
    if not title:
        flash('职位名称不能为空', 'error')
    else:
        try:
            update_position(position_id, title, description)
            flash('职位更新成功', 'success')
        except:
            flash('职位名称已存在', 'error')
    
    return redirect(url_for('positions'))

@app.route('/positions/<int:position_id>/delete', methods=['POST'])
def delete_position_route(position_id):
    if delete_position(position_id):
        flash('职位删除成功', 'success')
    else:
        flash('无法删除：该职位下还有成员', 'error')
    
    return redirect(url_for('positions'))

@app.route('/members', methods=['GET', 'POST'])
def members():
    if request.method == 'POST':
        name = request.form.get('name')
        student_id = request.form.get('student_id')
        department_id = request.form.get('department_id')
        position_id = request.form.get('position_id')
        phone = request.form.get('phone')
        email = request.form.get('email')
        
        if not name or not student_id or not department_id or not position_id:
            flash('请填写所有必填字段', 'error')
        else:
            try:
                add_member(name, student_id, department_id, position_id, phone, email)
                flash('成员添加成功', 'success')
            except:
                flash('学号已存在', 'error')
        
        return redirect(url_for('members'))
    
    search = request.args.get('search', '')
    department_filter = request.args.get('department', '')
    
    query = Member.query.filter_by(status='active')
    
    if search:
        query = query.filter(
            (Member.name.contains(search)) | 
            (Member.student_id.contains(search))
        )
    
    if department_filter:
        query = query.filter_by(department_id=department_filter)
    
    members = query.order_by(Member.created_at.desc()).all()
    departments = Department.query.all()
    positions = Position.query.all()
    
    return render_template('members.html', members=members, departments=departments, positions=positions, search=search, department_filter=department_filter)

@app.route('/members/<int:member_id>/edit', methods=['POST'])
def edit_member(member_id):
    name = request.form.get('name')
    department_id = request.form.get('department_id')
    position_id = request.form.get('position_id')
    phone = request.form.get('phone')
    email = request.form.get('email')
    reason = request.form.get('reason')
    
    if not name or not department_id or not position_id:
        flash('请填写所有必填字段', 'error')
    else:
        try:
            update_member(member_id, name=name, department_id=department_id, position_id=position_id, phone=phone, email=email, reason=reason)
            flash('成员更新成功', 'success')
        except:
            flash('更新失败', 'error')
    
    return redirect(url_for('members'))

@app.route('/members/<int:member_id>/delete', methods=['POST'])
def delete_member_route(member_id):
    if delete_member(member_id):
        flash('成员已标记为离职', 'success')
    else:
        flash('删除失败', 'error')
    
    return redirect(url_for('members'))

@app.route('/records')
def records():
    records = ChangeRecord.query.order_by(ChangeRecord.created_at.desc()).all()
    return render_template('records.html', records=records)

@app.route('/api/export/members')
def export_members():
    members = Member.query.filter_by(status='active').all()
    data = []
    for member in members:
        data.append({
            '姓名': member.name,
            '学号': member.student_id,
            '部门': member.department.name if member.department else '',
            '职位': member.position.title if member.position else '',
            '电话': member.phone or '',
            '邮箱': member.email or '',
            '加入日期': member.join_date.strftime('%Y-%m-%d') if member.join_date else ''
        })
    return jsonify(data)

@app.route('/api/export/records')
def export_records():
    records = ChangeRecord.query.order_by(ChangeRecord.created_at.desc()).all()
    data = []
    for record in records:
        data.append({
            '成员': record.member.name if record.member else '',
            '变动类型': record.change_type,
            '原部门': record.old_department.name if record.old_department else '',
            '新部门': record.new_department.name if record.new_department else '',
            '原职位': record.old_position.title if record.old_position else '',
            '新职位': record.new_position.title if record.new_position else '',
            '原因': record.reason or '',
            '变动日期': record.change_date.strftime('%Y-%m-%d') if record.change_date else ''
        })
    return jsonify(data)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=DEBUG, host=HOST, port=PORT)
