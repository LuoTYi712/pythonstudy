import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, time, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['JSON_AS_ASCII'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost/hospital_appointment?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# 数据模型
class User(db.Model):
    __tablename__ = 'Users'
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(100), nullable=False)
    role = db.Column(db.Enum('patient', 'doctor', 'admin'), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.Enum('M', 'F', 'O'), nullable=False)
    birth_date = db.Column(db.Date)
    contact_phone = db.Column(db.String(20))
    email = db.Column(db.String(50))
    create_time = db.Column(db.TIMESTAMP, default=datetime.utcnow)


class Doctor(db.Model):
    __tablename__ = 'Doctors'
    doctor_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'), primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey('Departments.department_id'), nullable=False)
    title = db.Column(db.String(50))
    introduction = db.Column(db.Text)
    user = db.relationship('User', backref='doctor')
    department = db.relationship('Department', backref='doctors')


class Patient(db.Model):
    __tablename__ = 'Patients'
    patient_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'), primary_key=True)
    medical_history = db.Column(db.Text)
    allergies = db.Column(db.Text)
    user = db.relationship('User', backref='patient')


class Department(db.Model):
    __tablename__ = 'Departments'
    department_id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)


class Schedule(db.Model):
    __tablename__ = 'Schedules'
    schedule_id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Doctors.doctor_id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('Departments.department_id'), nullable=False)
    schedule_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    total_slots = db.Column(db.Integer, nullable=False)
    status = db.Column(db.Enum('available', 'full', 'cancelled'), default='available')
    create_time = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    doctor = db.relationship('Doctor', backref='schedules')
    department = db.relationship('Department', backref='schedules')


class Appointment(db.Model):
    __tablename__ = 'Appointments'
    appointment_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('Patients.patient_id'), nullable=False)
    schedule_id = db.Column(db.Integer, db.ForeignKey('Schedules.schedule_id'), nullable=False)
    appointment_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Enum('pending', 'confirmed', 'completed', 'cancelled', 'no_show'), default='pending')
    create_time = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    update_time = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    patient = db.relationship('Patient', backref='appointments')
    schedule = db.relationship('Schedule', backref='appointments')


class MedicalRecord(db.Model):
    __tablename__ = 'MedicalRecords'
    record_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('Patients.patient_id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Doctors.doctor_id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('Appointments.appointment_id'))
    diagnosis = db.Column(db.Text)
    treatment_plan = db.Column(db.Text)
    prescription = db.Column(db.Text)
    record_time = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    patient = db.relationship('Patient', backref='medical_records')
    doctor = db.relationship('Doctor', backref='medical_records')
    appointment = db.relationship('Appointment', backref='medical_record')


# 身份验证装饰器
def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('需要管理员权限', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated_function


def doctor_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'doctor':
            flash('需要医生权限', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated_function


def patient_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'patient':
            flash('需要患者权限', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated_function


# 设置Jinja2全局变量
@app.context_processor
def inject_now():
    return {'now': datetime.now()}


# 封装查询科室排班的函数
def get_schedules(department_id=None, date_str=None, page=1, per_page=10):
    query = Schedule.query.filter(Schedule.status == 'available')

    if department_id:
        query = query.filter(Schedule.department_id == department_id)

    if date_str:
        try:
            schedule_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            query = query.filter(Schedule.schedule_date == schedule_date)
        except ValueError:
            flash('日期格式错误，请使用 YYYY-MM-DD 格式', 'danger')

    return query.paginate(page=page, per_page=per_page, error_out=False)


# 路由
@app.route('/', endpoint='index')
def index():
    departments = Department.query.all()
    return render_template('index.html', departments=departments)


@app.route('/register', methods=['GET', 'POST'], endpoint='register')
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        gender = request.form.get('gender')
        role = request.form.get('role')
        contact_phone = request.form.get('contact_phone')
        email = request.form.get('email')

        if not all([username, password, name, gender, role]):
            flash('请填写所有必填字段', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password, method='sha256')
        new_user = User(
            username=username,
            password_hash=hashed_password,
            role=role,
            name=name,
            gender=gender,
            contact_phone=contact_phone,
            email=email
        )
        try:
            db.session.add(new_user)
            db.session.commit()

            if role == 'patient':
                new_patient = Patient(patient_id=new_user.user_id)
                db.session.add(new_patient)
            elif role == 'doctor':
                department_id = request.form.get('department_id')
                if not department_id:
                    flash('请选择科室', 'danger')
                    db.session.rollback()
                    return redirect(url_for('register'))
                new_doctor = Doctor(doctor_id=new_user.user_id, department_id=department_id)
                db.session.add(new_doctor)

            db.session.commit()
            flash('注册成功，请登录', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash(f'注册失败: {str(e)}', 'danger')
            return redirect(url_for('register'))

    departments = Department.query.all()
    return render_template('register.html', departments=departments)


@app.route('/login', methods=['GET', 'POST'], endpoint='login')
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not all([username, password]):
            flash('请填写用户名和密码', 'danger')
            return redirect(url_for('login'))

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.user_id
            session['username'] = user.username
            session['role'] = user.role
            session['name'] = user.name
            flash('登录成功', 'success')
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout', endpoint='logout')
def logout():
    session.clear()
    flash('已退出登录', 'success')
    return redirect(url_for('index'))


@app.route('/search_schedules', methods=['GET'], endpoint='search_schedules')
def search_schedules():
    department_id = request.args.get('department_id')
    date_str = request.args.get('date')
    page = request.args.get('page', 1, type=int)

    schedules = get_schedules(department_id, date_str, page)
    departments = Department.query.all()
    return render_template('search_schedules.html', schedules=schedules, departments=departments)


@app.route('/book_appointment/<int:schedule_id>', methods=['GET', 'POST'], endpoint='book_appointment')
@patient_required
def book_appointment(schedule_id):
    schedule = Schedule.query.get_or_404(schedule_id)

    if request.method == 'POST':
        try:
            appointment_time = datetime.combine(
                schedule.schedule_date,
                datetime.strptime(request.form['time_slot'], '%H:%M').time()
            )

            # 检查时间冲突
            existing_appointment = Appointment.query.filter(
                Appointment.patient_id == session['user_id'],
                Appointment.appointment_time == appointment_time,
                Appointment.status != 'cancelled'
            ).first()

            if existing_appointment:
                flash('您已在此时间有预约', 'danger')
                return redirect(url_for('search_schedules'))

            if schedule.available_slots <= 0:
                flash('该时段已无可用号源', 'danger')
                return redirect(url_for('search_schedules'))

            new_appointment = Appointment(
                patient_id=session['user_id'],
                schedule_id=schedule_id,
                appointment_time=appointment_time
            )

            schedule.available_slots -= 1
            if schedule.available_slots == 0:
                schedule.status = 'full'

            db.session.add(new_appointment)
            db.session.commit()

            flash('预约成功', 'success')
            return redirect(url_for('patient_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'预约失败: {str(e)}', 'danger')
            return redirect(url_for('search_schedules'))

    start_time = datetime.combine(date.today(), schedule.start_time)
    end_time = datetime.combine(date.today(), schedule.end_time)

    time_slots = []
    current_time = start_time
    while current_time < end_time:
        time_slots.append(current_time.strftime('%H:%M'))
        current_time += timedelta(minutes=30)

    return render_template('book_appointment.html', schedule=schedule, time_slots=time_slots)


@app.route('/patient/dashboard', endpoint='patient_dashboard')
@patient_required
def patient_dashboard():
    patient_id = session['user_id']

    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient_id,
        Appointment.status.in_(['pending', 'confirmed']),
        Appointment.appointment_time > datetime.now()
    ).order_by(Appointment.appointment_time).all()

    past_appointments = Appointment.query.filter(
        Appointment.patient_id == patient_id,
        Appointment.status.in_(['completed', 'cancelled', 'no_show']),
        Appointment.appointment_time < datetime.now()
    ).order_by(Appointment.appointment_time.desc()).all()

    return render_template('patient_dashboard.html',
                           upcoming_appointments=upcoming_appointments,
                           past_appointments=past_appointments)


@app.route('/patient/cancel_appointment/<int:appointment_id>', endpoint='cancel_appointment')
@patient_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    if appointment.patient_id != session['user_id']:
        flash('您无权取消此预约', 'danger')
        return redirect(url_for('patient_dashboard'))

    if appointment.status in ['completed', 'cancelled']:
        flash('此预约已完成或已取消', 'danger')
        return redirect(url_for('patient_dashboard'))

    try:
        appointment.status = 'cancelled'
        schedule = appointment.schedule
        schedule.available_slots += 1
        if schedule.available_slots > 0 and schedule.status == 'full':
            schedule.status = 'available'

        db.session.commit()
        flash('预约已取消', 'success')
        return redirect(url_for('patient_dashboard'))
    except Exception as e:
        db.session.rollback()
        flash(f'取消预约失败: {str(e)}', 'danger')
        return redirect(url_for('patient_dashboard'))


@app.route('/doctor/dashboard', endpoint='doctor_dashboard')
@doctor_required
def doctor_dashboard():
    doctor_id = session['user_id']

    today = date.today()
    today_schedules = Schedule.query.filter(
        Schedule.doctor_id == doctor_id,
        Schedule.schedule_date == today
    ).all()

    today_appointments = Appointment.query.join(Schedule).filter(
        Schedule.doctor_id == doctor_id,
        Schedule.schedule_date == today
    ).order_by(Appointment.appointment_time).all()

    return render_template('doctor_dashboard.html',
                           today_schedules=today_schedules,
                           today_appointments=today_appointments)


@app.route('/admin/dashboard', endpoint='admin_dashboard')
@admin_required
def admin_dashboard():
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_departments = Department.query.count()
    total_appointments = Appointment.query.count()

    # 统计医生排班情况
    from sqlalchemy import func
    doctor_stats = db.session.query(
        Doctor.doctor_id,
        User.name,
        Department.department_name,
        func.count(Schedule.schedule_id).label('schedule_count'),
        func.sum(Schedule.total_slots).label('total_slots'),
        func.sum(Schedule.total_slots - Schedule.available_slots).label('booked_slots')
    ).join(
        User, Doctor.doctor_id == User.user_id
    ).join(
        Department, Doctor.department_id == Department.department_id
    ).outerjoin(
        Schedule, Doctor.doctor_id == Schedule.doctor_id
    ).group_by(
        Doctor.doctor_id, User.name, Department.department_name
    ).all()

    return render_template('admin_dashboard.html',
                           total_patients=total_patients,
                           total_doctors=total_doctors,
                           total_departments=total_departments,
                           total_appointments=total_appointments,
                           doctor_stats=doctor_stats)


@app.route('/admin/manage_doctors', methods=['GET', 'POST'], endpoint='manage_doctors')
@admin_required
def manage_doctors():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            username = request.form.get('username')
            password = request.form.get('password')
            name = request.form.get('name')
            gender = request.form.get('gender')
            department_id = request.form.get('department_id')
            title = request.form.get('title')
            introduction = request.form.get('introduction')

            if not all([username, password, name, gender, department_id]):
                flash('请填写所有必填字段', 'danger')
                return redirect(url_for('manage_doctors'))

            if User.query.filter_by(username=username).first():
                flash('用户名已存在', 'danger')
                return redirect(url_for('manage_doctors'))

            hashed_password = generate_password_hash(password, method='sha256')
            new_user = User(
                username=username,
                password_hash=hashed_password,
                role='doctor',
                name=name,
                gender=gender
            )
            try:
                db.session.add(new_user)
                db.session.commit()

                new_doctor = Doctor(
                    doctor_id=new_user.user_id,
                    department_id=department_id,
                    title=title,
                    introduction=introduction
                )
                db.session.add(new_doctor)
                db.session.commit()

                flash('医生添加成功', 'success')
                return redirect(url_for('manage_doctors'))
            except Exception as e:
                db.session.rollback()
                flash(f'添加医生失败: {str(e)}', 'danger')
                return redirect(url_for('manage_doctors'))

        elif action == 'delete':
            doctor_id = request.form.get('doctor_id')
            if not doctor_id:
                flash('请选择要删除的医生', 'danger')
                return redirect(url_for('manage_doctors'))

            doctor = Doctor.query.get_or_404(doctor_id)

            try:
                # 先删除关联的排班
                Schedule.query.filter_by(doctor_id=doctor_id).delete()
                db.session.commit()

                # 再删除医生用户
                User.query.filter_by(user_id=doctor_id).delete()
                db.session.commit()

                flash('医生删除成功', 'success')
                return redirect(url_for('manage_doctors'))
            except Exception as e:
                db.session.rollback()
                flash(f'删除医生失败: {str(e)}', 'danger')
                return redirect(url_for('manage_doctors'))

    doctors = Doctor.query.join(User).all()
    departments = Department.query.all()
    return render_template('manage_doctors.html', doctors=doctors, departments=departments)


@app.route('/admin/manage_departments', methods=['GET', 'POST'], endpoint='manage_departments')
@admin_required
def manage_departments():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            department_name = request.form.get('department_name')
            description = request.form.get('description')

            if not department_name:
                flash('请填写科室名称', 'danger')
                return redirect(url_for('manage_departments'))

            if Department.query.filter_by(department_name=department_name).first():
                flash('科室名称已存在', 'danger')
                return redirect(url_for('manage_departments'))

            new_department = Department(
                department_name=department_name,
                description=description
            )
            try:
                db.session.add(new_department)
                db.session.commit()
                flash('科室添加成功', 'success')
                return redirect(url_for('manage_departments'))
            except Exception as e:
                db.session.rollback()
                flash(f'添加科室失败: {str(e)}', 'danger')
                return redirect(url_for('manage_departments'))

        elif action == 'delete':
            department_id = request.form.get('department_id')
            if not department_id:
                flash('请选择要删除的科室', 'danger')
                return redirect(url_for('manage_departments'))

            department = Department.query.get_or_404(department_id)

            if department.doctors or department.schedules:
                flash('该科室有关联的医生或排班，无法删除', 'danger')
                return redirect(url_for('manage_departments'))

            try:
                db.session.delete(department)
                db.session.commit()
                flash('科室删除成功', 'success')
                return redirect(url_for('manage_departments'))
            except Exception as e:
                db.session.rollback()
                flash(f'删除科室失败: {str(e)}', 'danger')
                return redirect(url_for('manage_departments'))

    departments = Department.query.all()
    return render_template('manage_departments.html', departments=departments)


@app.route('/doctor/create_schedule', methods=['GET', 'POST'], endpoint='create_schedule')
@doctor_required
def create_schedule():
    if request.method == 'POST':
        schedule_date = request.form.get('schedule_date')
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        total_slots = request.form.get('total_slots')

        if not all([schedule_date, start_time, end_time, total_slots]):
            flash('请填写所有必填字段', 'danger')
            return redirect(url_for('create_schedule'))

        try:
            # 检查日期是否为过去的日期
            selected_date = datetime.strptime(schedule_date, '%Y-%m-%d').date()
            if selected_date < date.today():
                flash('不能创建过去日期的排班', 'danger')
                return redirect(url_for('create_schedule'))

            # 检查是否已存在相同日期和时间的排班
            existing_schedule = Schedule.query.filter(
                Schedule.doctor_id == session['user_id'],
                Schedule.schedule_date == selected_date,
                Schedule.start_time == start_time,
                Schedule.end_time == end_time
            ).first()

            if existing_schedule:
                flash('已存在相同日期和时间的排班', 'danger')
                return redirect(url_for('create_schedule'))

            doctor = Doctor.query.get(session['user_id'])

            new_schedule = Schedule(
                doctor_id=session['user_id'],
                department_id=doctor.department_id,
                schedule_date=schedule_date,
                start_time=start_time,
                end_time=end_time,
                available_slots=total_slots,
                total_slots=total_slots
            )

            db.session.add(new_schedule)
            db.session.commit()

            flash('排班创建成功', 'success')
            return redirect(url_for('doctor_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建排班失败: {str(e)}', 'danger')
            return redirect(url_for('create_schedule'))

    return render_template('create_schedule.html')


# 404错误处理
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True)