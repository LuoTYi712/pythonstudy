import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from datetime import datetime, timedelta
import hashlib


class PatientAppointmentSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("医院门诊预约系统 - 病人端")
        self.root.geometry("1000x600")
        self.root.minsize(800, 500)

        # 数据库配置
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '123456',
            'database': 'hospital_appointment',
            'charset': 'utf8mb4',
            'cursorclass': pymysql.cursors.DictCursor
        }

        # 当前登录用户ID
        self.current_user_id = None

        # 创建主框架
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # 创建登录界面
        self.create_login_ui()

    def create_login_ui(self):
        """创建登录界面"""
        self.clear_main_frame()

        # 标题
        title_label = ttk.Label(self.main_frame, text="病人登录/注册", font=("SimHei", 24, "bold"))
        title_label.pack(pady=50)

        # 登录表单框架
        login_frame = ttk.Frame(self.main_frame)
        login_frame.pack(pady=30)

        # 用户名
        ttk.Label(login_frame, text="用户名:").grid(row=0, column=0, sticky="e", pady=10)
        self.username_entry = ttk.Entry(login_frame, width=30)
        self.username_entry.grid(row=0, column=1, sticky="w", pady=10)

        # 密码
        ttk.Label(login_frame, text="密码:").grid(row=1, column=0, sticky="e", pady=10)
        self.password_entry = ttk.Entry(login_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky="w", pady=10)

        # 登录按钮
        ttk.Button(login_frame, text="登录", command=self.login).grid(row=2, column=0, columnspan=2, pady=20)

        # 注册按钮
        ttk.Button(login_frame, text="注册新账户", command=self.show_register_ui).grid(row=3, column=0, columnspan=2,
                                                                                       pady=10)

    def login(self):
        """处理登录逻辑"""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("错误", "请输入用户名和密码")
            return

        try:
            # 计算密码的SHA256哈希
            hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询用户
                sql = "SELECT user_id, password_hash, role FROM Users WHERE username = %s"
                cursor.execute(sql, (username,))
                user = cursor.fetchone()

                if user and user['password_hash'] == hashed_password:
                    if user['role'] == 'patient':
                        self.current_user_id = user['user_id']
                        self.create_main_ui()
                    else:
                        messagebox.showerror("错误", "该账户不是病人账户")
                else:
                    messagebox.showerror("错误", "用户名或密码错误")

            conn.close()
        except Exception as e:
            messagebox.showerror("错误", f"数据库连接错误: {str(e)}")

    def show_register_ui(self):
        """显示注册界面"""
        self.clear_main_frame()

        # 标题
        title_label = ttk.Label(self.main_frame, text="新病人注册", font=("SimHei", 24, "bold"))
        title_label.pack(pady=30)

        # 注册表单框架
        register_frame = ttk.Frame(self.main_frame)
        register_frame.pack(pady=20)

        # 用户名
        ttk.Label(register_frame, text="用户名:").grid(row=0, column=0, sticky="e", pady=5)
        self.reg_username_entry = ttk.Entry(register_frame, width=30)
        self.reg_username_entry.grid(row=0, column=1, sticky="w", pady=5)

        # 密码
        ttk.Label(register_frame, text="密码:").grid(row=1, column=0, sticky="e", pady=5)
        self.reg_password_entry = ttk.Entry(register_frame, width=30, show="*")
        self.reg_password_entry.grid(row=1, column=1, sticky="w", pady=5)

        # 确认密码
        ttk.Label(register_frame, text="确认密码:").grid(row=2, column=0, sticky="e", pady=5)
        self.reg_confirm_password_entry = ttk.Entry(register_frame, width=30, show="*")
        self.reg_confirm_password_entry.grid(row=2, column=1, sticky="w", pady=5)

        # 姓名
        ttk.Label(register_frame, text="姓名:").grid(row=3, column=0, sticky="e", pady=5)
        self.reg_name_entry = ttk.Entry(register_frame, width=30)
        self.reg_name_entry.grid(row=3, column=1, sticky="w", pady=5)

        # 性别
        ttk.Label(register_frame, text="性别:").grid(row=4, column=0, sticky="e", pady=5)
        self.reg_gender_var = tk.StringVar(value="M")
        ttk.Radiobutton(register_frame, text="男", variable=self.reg_gender_var, value="M").grid(row=4, column=1,
                                                                                                 sticky="w", pady=5)
        ttk.Radiobutton(register_frame, text="女", variable=self.reg_gender_var, value="F").grid(row=4, column=1,
                                                                                                 sticky="", pady=5)

        # 出生日期
        ttk.Label(register_frame, text="出生日期 (YYYY-MM-DD):").grid(row=5, column=0, sticky="e", pady=5)
        self.reg_birth_date_entry = ttk.Entry(register_frame, width=30)
        self.reg_birth_date_entry.grid(row=5, column=1, sticky="w", pady=5)

        # 联系电话
        ttk.Label(register_frame, text="联系电话:").grid(row=6, column=0, sticky="e", pady=5)
        self.reg_phone_entry = ttk.Entry(register_frame, width=30)
        self.reg_phone_entry.grid(row=6, column=1, sticky="w", pady=5)

        # 电子邮箱
        ttk.Label(register_frame, text="电子邮箱:").grid(row=7, column=0, sticky="e", pady=5)
        self.reg_email_entry = ttk.Entry(register_frame, width=30)
        self.reg_email_entry.grid(row=7, column=1, sticky="w", pady=5)

        # 过敏史
        ttk.Label(register_frame, text="过敏史:").grid(row=8, column=0, sticky="e", pady=5)
        self.reg_allergies_entry = ttk.Entry(register_frame, width=30)
        self.reg_allergies_entry.grid(row=8, column=1, sticky="w", pady=5)

        # 病史
        ttk.Label(register_frame, text="病史:").grid(row=9, column=0, sticky="e", pady=5)
        self.reg_medical_history_entry = ttk.Entry(register_frame, width=30)
        self.reg_medical_history_entry.grid(row=9, column=1, sticky="w", pady=5)

        # 注册按钮
        ttk.Button(register_frame, text="注册", command=self.register).grid(row=10, column=0, columnspan=2, pady=20)

        # 返回登录按钮
        ttk.Button(register_frame, text="返回登录", command=self.create_login_ui).grid(row=11, column=0, columnspan=2,
                                                                                       pady=10)

    def register(self):
        """处理注册逻辑"""
        username = self.reg_username_entry.get()
        password = self.reg_password_entry.get()
        confirm_password = self.reg_confirm_password_entry.get()
        name = self.reg_name_entry.get()
        gender = self.reg_gender_var.get()
        birth_date = self.reg_birth_date_entry.get()
        phone = self.reg_phone_entry.get()
        email = self.reg_email_entry.get()
        allergies = self.reg_allergies_entry.get()
        medical_history = self.reg_medical_history_entry.get()

        # 验证输入
        if not username or not password or not confirm_password or not name or not gender:
            messagebox.showerror("错误", "请填写必填字段（用户名、密码、姓名、性别）")
            return

        if password != confirm_password:
            messagebox.showerror("错误", "两次输入的密码不一致")
            return

        if birth_date:
            try:
                datetime.strptime(birth_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "出生日期格式不正确，请使用YYYY-MM-DD格式")
                return

        if email and "@" not in email:
            messagebox.showerror("错误", "请输入有效的电子邮箱地址")
            return

        try:
            # 计算密码哈希
            hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 检查用户名是否已存在
                sql = "SELECT user_id FROM Users WHERE username = %s"
                cursor.execute(sql, (username,))
                if cursor.fetchone():
                    messagebox.showerror("错误", "用户名已存在")
                    return

                # 开始事务
                conn.begin()

                # 插入用户表
                sql = """
                INSERT INTO Users (username, password_hash, role, name, gender, birth_date, contact_phone, email)
                VALUES (%s, %s, 'patient', %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    username,
                    hashed_password,
                    name,
                    gender,
                    birth_date if birth_date else None,
                    phone if phone else None,
                    email if email else None
                ))

                # 获取新用户ID
                patient_id = cursor.lastrowid

                # 插入病人表
                sql = """
                INSERT INTO Patients (patient_id, medical_history, allergies)
                VALUES (%s, %s, %s)
                """
                cursor.execute(sql, (
                    patient_id,
                    medical_history if medical_history else None,
                    allergies if allergies else None
                ))

                # 提交事务
                conn.commit()

                messagebox.showinfo("成功", "注册成功！请使用新账户登录")
                self.create_login_ui()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("错误", f"注册失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def create_main_ui(self):
        """创建主界面"""
        self.clear_main_frame()

        # 获取病人信息
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询病人信息
                sql = """
                SELECT u.name, p.medical_history, p.allergies 
                FROM Users u
                JOIN Patients p ON u.user_id = p.patient_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                patient = cursor.fetchone()

                if not patient:
                    messagebox.showerror("错误", "无法获取病人信息")
                    self.create_login_ui()
                    return

                # 顶部信息栏
                top_frame = ttk.Frame(self.main_frame)
                top_frame.pack(fill=tk.X, padx=20, pady=10)

                # 欢迎信息
                welcome_label = ttk.Label(top_frame, text=f"欢迎，{patient['name']} 患者", font=("SimHei", 14))
                welcome_label.pack(side=tk.LEFT, padx=10)

                # 退出按钮
                ttk.Button(top_frame, text="退出登录", command=self.logout).pack(side=tk.RIGHT, padx=10)

                # 菜单框架
                menu_frame = ttk.Frame(self.main_frame)
                menu_frame.pack(fill=tk.X, padx=20, pady=10)

                # 菜单按钮
                ttk.Button(menu_frame, text="预约挂号", command=lambda: self.show_appointment_ui()).pack(side=tk.LEFT,
                                                                                                         padx=5)
                ttk.Button(menu_frame, text="我的预约", command=lambda: self.show_my_appointments()).pack(side=tk.LEFT,
                                                                                                          padx=5)
                ttk.Button(menu_frame, text="我的病历", command=lambda: self.show_medical_records()).pack(side=tk.LEFT,
                                                                                                          padx=5)
                ttk.Button(menu_frame, text="个人信息", command=lambda: self.show_personal_info()).pack(side=tk.LEFT,
                                                                                                        padx=5)

                # 内容框架
                self.content_frame = ttk.Frame(self.main_frame)
                self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                # 默认显示预约挂号界面
                self.show_appointment_ui()

        except Exception as e:
            messagebox.showerror("错误", f"加载主界面失败: {str(e)}")
            self.create_login_ui()
        finally:
            if conn:
                conn.close()

    def logout(self):
        """退出登录"""
        self.current_user_id = None
        self.create_login_ui()

    def clear_main_frame(self):
        """清除主内容区"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_appointment_ui(self):
        """显示预约挂号界面"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="预约挂号", font=("SimHei", 16, "bold")).pack(pady=10)

        # 查询条件框架
        filter_frame = ttk.Frame(self.content_frame)
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        # 科室选择
        ttk.Label(filter_frame, text="科室:").grid(row=0, column=0, sticky="e", padx=5)
        self.department_combo = ttk.Combobox(filter_frame, width=20)
        self.department_combo.grid(row=0, column=1, sticky="w", padx=5)

        # 医生选择
        ttk.Label(filter_frame, text="医生:").grid(row=0, column=2, sticky="e", padx=5)
        self.doctor_combo = ttk.Combobox(filter_frame, width=20)
        self.doctor_combo.grid(row=0, column=3, sticky="w", padx=5)

        # 日期选择
        ttk.Label(filter_frame, text="日期:").grid(row=0, column=4, sticky="e", padx=5)
        self.date_entry = ttk.Entry(filter_frame, width=12)
        self.date_entry.grid(row=0, column=5, sticky="w", padx=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # 查询按钮
        ttk.Button(filter_frame, text="查询", command=self.load_available_schedules).grid(row=0, column=6, padx=10)

        # 加载科室数据
        self.load_departments()

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建表格
        columns = (
        "schedule_id", "doctor_name", "department_name", "schedule_date", "start_time", "end_time", "available_slots",
        "操作")
        self.schedule_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.schedule_tree.heading("schedule_id", text="排班ID")
        self.schedule_tree.heading("doctor_name", text="医生姓名")
        self.schedule_tree.heading("department_name", text="科室")
        self.schedule_tree.heading("schedule_date", text="日期")
        self.schedule_tree.heading("start_time", text="开始时间")
        self.schedule_tree.heading("end_time", text="结束时间")
        self.schedule_tree.heading("available_slots", text="剩余号数")
        self.schedule_tree.heading("操作", text="操作")

        # 设置列宽
        self.schedule_tree.column("schedule_id", width=80)
        self.schedule_tree.column("doctor_name", width=100)
        self.schedule_tree.column("department_name", width=100)
        self.schedule_tree.column("schedule_date", width=100)
        self.schedule_tree.column("start_time", width=80)
        self.schedule_tree.column("end_time", width=80)
        self.schedule_tree.column("available_slots", width=80)
        self.schedule_tree.column("操作", width=100)

        self.schedule_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.schedule_tree.yview)
        self.schedule_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.schedule_tree.bind("<Double-1>", self.on_schedule_double_click)

    def load_departments(self):
        """加载科室数据"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = "SELECT department_id, department_name FROM Departments ORDER BY department_name"
                cursor.execute(sql)
                departments = cursor.fetchall()
                self.department_combo['values'] = [f"{d['department_id']}. {d['department_name']}" for d in departments]
                self.department_combo.current(0)
                self.load_doctors()
        except Exception as e:
            messagebox.showerror("错误", f"加载科室数据失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def load_doctors(self):
        """加载医生数据"""
        try:
            department_id = self.department_combo.get().split('.')[0]
            if not department_id:
                return

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT d.doctor_id, u.name, d.title 
                FROM Doctors d
                JOIN Users u ON d.doctor_id = u.user_id
                WHERE d.department_id = %s AND d.is_accepting_patients = 1
                ORDER BY u.name
                """
                cursor.execute(sql, (department_id,))
                doctors = cursor.fetchall()
                self.doctor_combo['values'] = [f"{d['doctor_id']}. {d['name']} {d['title']}" for d in doctors]
                if doctors:
                    self.doctor_combo.current(0)
                else:
                    self.doctor_combo.set('')
        except Exception as e:
            messagebox.showerror("错误", f"加载医生数据失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def load_available_schedules(self):
        """加载可预约的排班"""
        department_id = self.department_combo.get().split('.')[0] if self.department_combo.get() else None
        doctor_id = self.doctor_combo.get().split('.')[0] if self.doctor_combo.get() else None
        schedule_date = self.date_entry.get()

        try:
            datetime.strptime(schedule_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "请输入正确的日期格式 (YYYY-MM-DD)")
            return

        # 清除表格
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    s.schedule_id,
                    u.name AS doctor_name,
                    d.department_name,
                    s.schedule_date,
                    s.start_time,
                    s.end_time,
                    s.available_slots
                FROM Schedules s
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE s.schedule_date = %s
                AND s.status = 'available'
                AND s.available_slots > 0
                """
                params = [schedule_date]

                if department_id:
                    sql += " AND s.department_id = %s"
                    params.append(department_id)

                if doctor_id:
                    sql += " AND s.doctor_id = %s"
                    params.append(doctor_id)

                sql += " ORDER BY s.schedule_date, s.start_time"

                cursor.execute(sql, tuple(params))
                schedules = cursor.fetchall()

                for schedule in schedules:
                    self.schedule_tree.insert("", tk.END, values=(
                        schedule['schedule_id'],
                        schedule['doctor_name'],
                        schedule['department_name'],
                        schedule['schedule_date'],
                        schedule['start_time'],
                        schedule['end_time'],
                        schedule['available_slots'],
                        "预约"
                    ))

        except Exception as e:
            messagebox.showerror("错误", f"加载排班信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_schedule_double_click(self, event):
        """处理排班双击事件"""
        item = self.schedule_tree.selection()[0]
        values = self.schedule_tree.item(item, "values")
        schedule_id = values[0]

        # 获取排班详情
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    s.schedule_id,
                    u.name AS doctor_name,
                    d.department_name,
                    s.schedule_date,
                    s.start_time,
                    s.end_time,
                    doc.title,
                    doc.consultation_fee
                FROM Schedules s
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE s.schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))
                schedule = cursor.fetchone()

                if not schedule:
                    messagebox.showerror("错误", "无法获取排班信息")
                    return

                # 创建预约窗口
                appointment_window = tk.Toplevel(self.root)
                appointment_window.title("预约挂号")
                appointment_window.geometry("500x400")
                appointment_window.resizable(False, False)

                # 预约信息框架
                info_frame = ttk.LabelFrame(appointment_window, text="预约信息")
                info_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

                # 显示排班信息
                ttk.Label(info_frame, text=f"医生: {schedule['doctor_name']} {schedule['title']}").grid(row=0, column=0,
                                                                                                        sticky="w",
                                                                                                        padx=10, pady=5)
                ttk.Label(info_frame, text=f"科室: {schedule['department_name']}").grid(row=1, column=0, sticky="w",
                                                                                        padx=10, pady=5)
                ttk.Label(info_frame, text=f"日期: {schedule['schedule_date']}").grid(row=2, column=0, sticky="w",
                                                                                      padx=10, pady=5)
                ttk.Label(info_frame, text=f"时间: {schedule['start_time']} - {schedule['end_time']}").grid(row=3,
                                                                                                            column=0,
                                                                                                            sticky="w",
                                                                                                            padx=10,
                                                                                                            pady=5)
                ttk.Label(info_frame, text=f"挂号费: ¥{schedule['consultation_fee']}").grid(row=4, column=0, sticky="w",
                                                                                            padx=10, pady=5)

                # 预约时间选择
                ttk.Label(info_frame, text="选择具体时间:").grid(row=5, column=0, sticky="w", padx=10, pady=5)

                # 计算可用的时间段
                start_time = datetime.strptime(schedule['start_time'], "%H:%M:%S")
                end_time = datetime.strptime(schedule['end_time'], "%H:%M:%S")
                slot_duration = 30  # 30分钟一个时段

                time_slots = []
                current_time = start_time
                while current_time + timedelta(minutes=slot_duration) <= end_time:
                    time_slots.append(current_time.strftime("%H:%M"))
                    current_time += timedelta(minutes=slot_duration)

                self.time_slot_combo = ttk.Combobox(info_frame, values=time_slots)
                self.time_slot_combo.grid(row=5, column=1, sticky="w", padx=10, pady=5)
                if time_slots:
                    self.time_slot_combo.current(0)

                # 症状描述
                ttk.Label(info_frame, text="症状描述:").grid(row=6, column=0, sticky="nw", padx=10, pady=5)
                self.symptoms_entry = tk.Text(info_frame, height=3, width=30)
                self.symptoms_entry.grid(row=6, column=1, sticky="nw", padx=10, pady=5)

                # 预约按钮
                ttk.Button(info_frame, text="确认预约",
                           command=lambda: self.book_appointment(schedule_id, schedule['schedule_date'],
                                                                 appointment_window)).grid(row=7, column=0,
                                                                                           columnspan=2, pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"获取排班详情失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def book_appointment(self, schedule_id, schedule_date, window):
        """处理预约挂号"""
        time_slot = self.time_slot_combo.get()
        symptoms = self.symptoms_entry.get("1.0", tk.END).strip()

        if not time_slot:
            messagebox.showerror("错误", "请选择具体时间")
            return

        try:
            # 构造完整的预约时间
            appointment_time = f"{schedule_date} {time_slot}:00"
            datetime.strptime(appointment_time, "%Y-%m-%d %H:%M:%S")

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 检查是否已有该排班的预约
                sql = """
                SELECT appointment_id 
                FROM Appointments 
                WHERE patient_id = %s AND schedule_id = %s AND status IN ('pending', 'confirmed')
                """
                cursor.execute(sql, (self.current_user_id, schedule_id))
                if cursor.fetchone():
                    messagebox.showerror("错误", "您已预约该医生的该时段")
                    return

                # 检查时间段是否已被占用
                sql = """
                SELECT appointment_id 
                FROM Appointments 
                WHERE schedule_id = %s AND appointment_time = %s AND status IN ('pending', 'confirmed')
                """
                cursor.execute(sql, (schedule_id, appointment_time))
                if cursor.fetchone():
                    messagebox.showerror("错误", "该时段已被其他患者预约")
                    return

                # 开始事务
                conn.begin()

                # 创建预约记录
                sql = """
                INSERT INTO Appointments (patient_id, schedule_id, appointment_time, status, notes)
                VALUES (%s, %s, %s, 'pending', %s)
                """
                cursor.execute(sql, (
                    self.current_user_id,
                    schedule_id,
                    appointment_time,
                    symptoms if symptoms else None
                ))

                # 更新排班可用名额
                sql = """
                UPDATE Schedules 
                SET available_slots = available_slots - 1
                WHERE schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))

                # 检查是否已满
                sql = """
                SELECT available_slots FROM Schedules WHERE schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))
                available_slots = cursor.fetchone()['available_slots']
                if available_slots == 0:
                    sql = """
                    UPDATE Schedules 
                    SET status = 'full'
                    WHERE schedule_id = %s
                    """
                    cursor.execute(sql, (schedule_id,))

                # 创建预约提醒
                sql = """
                INSERT INTO AppointmentReminders (appointment_id, reminder_type, reminder_time)
                VALUES (LAST_INSERT_ID(), 'sms', %s)
                """
                cursor.execute(sql, (appointment_time,))

                # 提交事务
                conn.commit()

                messagebox.showinfo("成功", "预约成功！")
                window.destroy()
                self.show_my_appointments()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("错误", f"预约失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_my_appointments(self):
        """显示我的预约"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="我的预约", font=("SimHei", 16, "bold")).pack(pady=10)

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建表格
        columns = ("appointment_id", "doctor_name", "department_name", "appointment_time", "status", "操作")
        self.appointment_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.appointment_tree.heading("appointment_id", text="预约ID")
        self.appointment_tree.heading("doctor_name", text="医生姓名")
        self.appointment_tree.heading("department_name", text="科室")
        self.appointment_tree.heading("appointment_time", text="预约时间")
        self.appointment_tree.heading("status", text="状态")
        self.appointment_tree.heading("操作", text="操作")

        # 设置列宽
        self.appointment_tree.column("appointment_id", width=80)
        self.appointment_tree.column("doctor_name", width=100)
        self.appointment_tree.column("department_name", width=100)
        self.appointment_tree.column("appointment_time", width=150)
        self.appointment_tree.column("status", width=80)
        self.appointment_tree.column("操作", width=100)

        self.appointment_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.appointment_tree.yview)
        self.appointment_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.appointment_tree.bind("<Double-1>", self.on_appointment_double_click)

        # 加载预约数据
        self.load_my_appointments()

    def load_my_appointments(self):
        """加载我的预约数据"""
        # 清除表格
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    a.appointment_id,
                    u.name AS doctor_name,
                    d.department_name,
                    a.appointment_time,
                    a.status
                FROM Appointments a
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE a.patient_id = %s
                ORDER BY a.appointment_time DESC
                """
                cursor.execute(sql, (self.current_user_id,))
                appointments = cursor.fetchall()

                for appointment in appointments:
                    # 确定操作按钮文本
                    if appointment['status'] == 'pending':
                        action = "取消预约"
                    elif appointment['status'] == 'confirmed':
                        action = "取消预约"
                    elif appointment['status'] == 'completed':
                        action = "查看病历"
                    else:
                        action = "无操作"

                    self.appointment_tree.insert("", tk.END, values=(
                        appointment['appointment_id'],
                        appointment['doctor_name'],
                        appointment['department_name'],
                        appointment['appointment_time'],
                        appointment['status'],
                        action
                    ))

        except Exception as e:
            messagebox.showerror("错误", f"加载预约信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_appointment_double_click(self, event):
        """处理预约双击事件"""
        item = self.appointment_tree.selection()[0]
        values = self.appointment_tree.item(item, "values")
        appointment_id = values[0]
        status = values[4]
        action = values[5]

        if action == "取消预约":
            self.cancel_appointment(appointment_id)
        elif action == "查看病历":
            self.view_medical_record(appointment_id)

    def cancel_appointment(self, appointment_id):
        """取消预约"""
        if not messagebox.askyesno("确认", "确定要取消此预约吗？"):
            return

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 开始事务
                conn.begin()

                # 获取排班ID
                sql = "SELECT schedule_id FROM Appointments WHERE appointment_id = %s"
                cursor.execute(sql, (appointment_id,))
                result = cursor.fetchone()
                if not result:
                    messagebox.showerror("错误", "预约不存在")
                    return

                schedule_id = result['schedule_id']

                # 更新预约状态
                sql = """
                UPDATE Appointments 
                SET status = 'cancelled', 
                    cancellation_reason = '患者主动取消'
                WHERE appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))

                # 更新排班可用名额
                sql = """
                UPDATE Schedules 
                SET available_slots = available_slots + 1,
                    status = CASE
                        WHEN available_slots + 1 > 0 THEN 'available'
                        ELSE status
                    END
                WHERE schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))

                # 更新预约提醒状态
                sql = """
                UPDATE AppointmentReminders 
                SET is_sent = TRUE,
                    sent_time = NOW()
                WHERE appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))

                # 提交事务
                conn.commit()

                messagebox.showinfo("成功", "预约已取消")
                self.load_my_appointments()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("错误", f"取消预约失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_medical_records(self):
        """显示我的病历"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="我的病历", font=("SimHei", 16, "bold")).pack(pady=10)

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建表格
        columns = ("record_id", "doctor_name", "department_name", "record_time", "diagnosis", "操作")
        self.record_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.record_tree.heading("record_id", text="病历ID")
        self.record_tree.heading("doctor_name", text="医生姓名")
        self.record_tree.heading("department_name", text="科室")
        self.record_tree.heading("record_time", text="记录时间")
        self.record_tree.heading("diagnosis", text="诊断结果")
        self.record_tree.heading("操作", text="操作")

        # 设置列宽
        self.record_tree.column("record_id", width=80)
        self.record_tree.column("doctor_name", width=100)
        self.record_tree.column("department_name", width=100)
        self.record_tree.column("record_time", width=150)
        self.record_tree.column("diagnosis", width=200)
        self.record_tree.column("操作", width=100)

        self.record_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.record_tree.yview)
        self.record_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.record_tree.bind("<Double-1>", self.on_record_double_click)

        # 加载病历数据
        self.load_medical_records()

    def load_medical_records(self):
        """加载病历数据"""
        # 清除表格
        for item in self.record_tree.get_children():
            self.record_tree.delete(item)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    mr.record_id,
                    u.name AS doctor_name,
                    d.department_name,
                    mr.record_time,
                    mr.diagnosis
                FROM MedicalRecords mr
                JOIN Doctors doc ON mr.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON doc.department_id = d.department_id
                WHERE mr.patient_id = %s
                ORDER BY mr.record_time DESC
                """
                cursor.execute(sql, (self.current_user_id,))
                records = cursor.fetchall()

                for record in records:
                    self.record_tree.insert("", tk.END, values=(
                        record['record_id'],
                        record['doctor_name'],
                        record['department_name'],
                        record['record_time'],
                        (record['diagnosis'] or "")[:50] + ("..." if len(record['diagnosis'] or "") > 50 else ""),
                        "查看详情"
                    ))

        except Exception as e:
            messagebox.showerror("错误", f"加载病历信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_record_double_click(self, event):
        """处理病历双击事件"""
        item = self.record_tree.selection()[0]
        values = self.record_tree.item(item, "values")
        record_id = values[0]

        # 查看病历详情
        self.view_medical_record_detail(record_id)

    def view_medical_record(self, appointment_id):
        """查看预约关联的病历"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT record_id FROM MedicalRecords WHERE appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))
                record = cursor.fetchone()

                if record:
                    self.view_medical_record_detail(record['record_id'])
                else:
                    messagebox.showinfo("提示", "该预约尚未生成病历")

        except Exception as e:
            messagebox.showerror("错误", f"查看病历失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def view_medical_record_detail(self, record_id):
        """查看病历详情"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取病历信息
                sql = """
                SELECT 
                    mr.*,
                    u.name AS doctor_name,
                    d.department_name
                FROM MedicalRecords mr
                JOIN Doctors doc ON mr.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON doc.department_id = d.department_id
                WHERE mr.record_id = %s
                """
                cursor.execute(sql, (record_id,))
                record = cursor.fetchone()

                if not record:
                    messagebox.showerror("错误", "病历不存在")
                    return

                # 获取药品信息
                sql = """
                SELECT 
                    m.name,
                    mrm.dosage,
                    mrm.frequency,
                    mrm.duration
                FROM MedicalRecordMedications mrm
                JOIN Medications m ON mrm.medication_id = m.medication_id
                WHERE mrm.record_id = %s
                """
                cursor.execute(sql, (record_id,))
                medications = cursor.fetchall()

                # 创建病历窗口
                record_window = tk.Toplevel(self.root)
                record_window.title(f"病历详情 - {record['record_time']}")
                record_window.geometry("700x600")
                record_window.resizable(True, True)

                # 基本信息框架
                info_frame = ttk.LabelFrame(record_window, text="基本信息")
                info_frame.pack(fill=tk.X, padx=10, pady=10)

                ttk.Label(info_frame, text=f"医生: {record['doctor_name']}").grid(row=0, column=0, sticky="w", padx=10,
                                                                                  pady=5)
                ttk.Label(info_frame, text=f"科室: {record['department_name']}").grid(row=0, column=1, sticky="w",
                                                                                      padx=10, pady=5)
                ttk.Label(info_frame, text=f"记录时间: {record['record_time']}").grid(row=1, column=0, sticky="w",
                                                                                      padx=10, pady=5)

                # 诊断信息框架
                diagnosis_frame = ttk.LabelFrame(record_window, text="诊断信息")
                diagnosis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

                # 症状
                ttk.Label(diagnosis_frame, text="症状:").grid(row=0, column=0, sticky="nw", padx=10, pady=5)
                symptoms_text = tk.Text(diagnosis_frame, height=3, width=60)
                symptoms_text.grid(row=0, column=1, sticky="nw", padx=10, pady=5)
                symptoms_text.insert("1.0", record['symptoms'] or "")
                symptoms_text.config(state=tk.DISABLED)

                # 诊断结果
                ttk.Label(diagnosis_frame, text="诊断结果:").grid(row=1, column=0, sticky="nw", padx=10, pady=5)
                diagnosis_text = tk.Text(diagnosis_frame, height=3, width=60)
                diagnosis_text.grid(row=1, column=1, sticky="nw", padx=10, pady=5)
                diagnosis_text.insert("1.0", record['diagnosis'] or "")
                diagnosis_text.config(state=tk.DISABLED)

                # 治疗方案
                ttk.Label(diagnosis_frame, text="治疗方案:").grid(row=2, column=0, sticky="nw", padx=10, pady=5)
                treatment_text = tk.Text(diagnosis_frame, height=3, width=60)
                treatment_text.grid(row=2, column=1, sticky="nw", padx=10, pady=5)
                treatment_text.insert("1.0", record['treatment_plan'] or "")
                treatment_text.config(state=tk.DISABLED)

                # 检查结果
                ttk.Label(diagnosis_frame, text="检查结果:").grid(row=3, column=0, sticky="nw", padx=10, pady=5)
                examination_text = tk.Text(diagnosis_frame, height=3, width=60)
                examination_text.grid(row=3, column=1, sticky="nw", padx=10, pady=5)
                examination_text.insert("1.0", record['examination_results'] or "")
                examination_text.config(state=tk.DISABLED)

                # 药品信息框架
                med_frame = ttk.LabelFrame(record_window, text="药品信息")
                med_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

                # 创建药品表格
                med_columns = ("name", "dosage", "frequency", "duration")
                med_tree = ttk.Treeview(med_frame, columns=med_columns, show="headings")

                # 设置列标题
                med_tree.heading("name", text="药品名称")
                med_tree.heading("dosage", text="剂量")
                med_tree.heading("frequency", text="频率")
                med_tree.heading("duration", text="疗程")

                # 设置列宽
                med_tree.column("name", width=200)
                med_tree.column("dosage", width=150)
                med_tree.column("frequency", width=150)
                med_tree.column("duration", width=150)

                med_tree.pack(fill=tk.BOTH, expand=True)

                # 添加滚动条
                med_scrollbar = ttk.Scrollbar(med_frame, orient=tk.VERTICAL, command=med_tree.yview)
                med_tree.configure(yscroll=med_scrollbar.set)
                med_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

                # 添加药品数据
                for med in medications:
                    med_tree.insert("", tk.END, values=(
                        med['name'],
                        med['dosage'],
                        med['frequency'],
                        med['duration']
                    ))

                ttk.Button(record_window, text="关闭", command=record_window.destroy).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"查看病历详情失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_personal_info(self):
        """显示个人信息"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="个人信息", font=("SimHei", 16, "bold")).pack(pady=10)

        # 加载个人信息
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询个人信息
                sql = """
                SELECT u.*, p.medical_history, p.allergies 
                FROM Users u
                JOIN Patients p ON u.user_id = p.patient_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                user = cursor.fetchone()

                if not user:
                    messagebox.showerror("错误", "无法获取个人信息")
                    return

                # 创建信息框架
                info_frame = ttk.LabelFrame(self.content_frame, text="基本信息")
                info_frame.pack(fill=tk.X, padx=20, pady=10)

                # 显示个人信息
                ttk.Label(info_frame, text=f"用户名: {user['username']}").grid(row=0, column=0, sticky="w", padx=10,
                                                                               pady=5)
                ttk.Label(info_frame, text=f"姓名: {user['name']}").grid(row=0, column=1, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame,
                          text=f"性别: {'男' if user['gender'] == 'M' else '女' if user['gender'] == 'F' else '其他'}").grid(
                    row=1, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"出生日期: {user['birth_date'] or '未设置'}").grid(row=1, column=1,
                                                                                               sticky="w", padx=10,
                                                                                               pady=5)
                ttk.Label(info_frame, text=f"联系电话: {user['contact_phone'] or '未设置'}").grid(row=2, column=0,
                                                                                                  sticky="w", padx=10,
                                                                                                  pady=5)
                ttk.Label(info_frame, text=f"电子邮箱: {user['email'] or '未设置'}").grid(row=2, column=1, sticky="w",
                                                                                          padx=10, pady=5)

                # 医疗信息框架
                medical_frame = ttk.LabelFrame(self.content_frame, text="医疗信息")
                medical_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                ttk.Label(medical_frame, text="过敏史:").grid(row=0, column=0, sticky="nw", padx=10, pady=5)
                allergies_text = tk.Text(medical_frame, height=3, width=60)
                allergies_text.grid(row=0, column=1, sticky="nw", padx=10, pady=5)
                allergies_text.insert("1.0", user['allergies'] or "")
                allergies_text.config(state=tk.DISABLED)

                ttk.Label(medical_frame, text="病史:").grid(row=1, column=0, sticky="nw", padx=10, pady=5)
                history_text = tk.Text(medical_frame, height=5, width=60)
                history_text.grid(row=1, column=1, sticky="nw", padx=10, pady=5)
                history_text.insert("1.0", user['medical_history'] or "")
                history_text.config(state=tk.DISABLED)

                # 编辑按钮
                ttk.Button(self.content_frame, text="编辑个人信息", command=self.edit_personal_info).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载个人信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def edit_personal_info(self):
        """编辑个人信息"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询个人信息
                sql = """
                SELECT u.*, p.medical_history, p.allergies 
                FROM Users u
                JOIN Patients p ON u.user_id = p.patient_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                user = cursor.fetchone()

                if not user:
                    messagebox.showerror("错误", "无法获取个人信息")
                    return

                # 创建编辑窗口
                edit_window = tk.Toplevel(self.root)
                edit_window.title("编辑个人信息")
                edit_window.geometry("600x500")
                edit_window.resizable(True, True)

                # 表单框架
                form_frame = ttk.Frame(edit_window)
                form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

                # 姓名
                ttk.Label(form_frame, text="姓名:").grid(row=0, column=0, sticky="e", pady=10)
                name_entry = ttk.Entry(form_frame, width=30)
                name_entry.grid(row=0, column=1, sticky="w", pady=10)
                name_entry.insert(0, user['name'])

                # 性别
                ttk.Label(form_frame, text="性别:").grid(row=1, column=0, sticky="e", pady=10)
                gender_var = tk.StringVar()
                gender_var.set(user['gender'])
                ttk.Radiobutton(form_frame, text="男", variable=gender_var, value="M").grid(row=1, column=1, sticky="w",
                                                                                            pady=10)
                ttk.Radiobutton(form_frame, text="女", variable=gender_var, value="F").grid(row=1, column=1, sticky="",
                                                                                            pady=10)

                # 出生日期
                ttk.Label(form_frame, text="出生日期 (YYYY-MM-DD):").grid(row=2, column=0, sticky="e", pady=10)
                birth_date_entry = ttk.Entry(form_frame, width=30)
                birth_date_entry.grid(row=2, column=1, sticky="w", pady=10)
                birth_date_entry.insert(0, user['birth_date'] or "")

                # 联系电话
                ttk.Label(form_frame, text="联系电话:").grid(row=3, column=0, sticky="e", pady=10)
                phone_entry = ttk.Entry(form_frame, width=30)
                phone_entry.grid(row=3, column=1, sticky="w", pady=10)
                phone_entry.insert(0, user['contact_phone'] or "")

                # 电子邮箱
                ttk.Label(form_frame, text="电子邮箱:").grid(row=4, column=0, sticky="e", pady=10)
                email_entry = ttk.Entry(form_frame, width=30)
                email_entry.grid(row=4, column=1, sticky="w", pady=10)
                email_entry.insert(0, user['email'] or "")

                # 过敏史
                ttk.Label(form_frame, text="过敏史:").grid(row=5, column=0, sticky="ne", pady=10)
                allergies_text = tk.Text(form_frame, height=3, width=30)
                allergies_text.grid(row=5, column=1, sticky="nw", pady=10)
                allergies_text.insert("1.0", user['allergies'] or "")

                # 病史
                ttk.Label(form_frame, text="病史:").grid(row=6, column=0, sticky="ne", pady=10)
                history_text = tk.Text(form_frame, height=5, width=30)
                history_text.grid(row=6, column=1, sticky="nw", pady=10)
                history_text.insert("1.0", user['medical_history'] or "")

                # 保存按钮
                def save_changes():
                    try:
                        name = name_entry.get().strip()
                        gender = gender_var.get()
                        birth_date = birth_date_entry.get().strip()
                        phone = phone_entry.get().strip()
                        email = email_entry.get().strip()
                        allergies = allergies_text.get("1.0", tk.END).strip()
                        medical_history = history_text.get("1.0", tk.END).strip()

                        if not name or not gender:
                            messagebox.showerror("错误", "姓名和性别不能为空")
                            return

                        if birth_date:
                            try:
                                datetime.strptime(birth_date, "%Y-%m-%d")
                            except ValueError:
                                messagebox.showerror("错误", "出生日期格式不正确，请使用YYYY-MM-DD格式")
                                return

                        if email and "@" not in email:
                            messagebox.showerror("错误", "请输入有效的电子邮箱地址")
                            return

                        conn = pymysql.connect(**self.db_config)
                        try:
                            with conn.cursor() as cursor:
                                # 开始事务
                                conn.begin()

                                # 更新用户表
                                sql = """
                                UPDATE Users 
                                SET name = %s, gender = %s, birth_date = %s, contact_phone = %s, email = %s
                                WHERE user_id = %s
                                """
                                cursor.execute(sql, (
                                    name,
                                    gender,
                                    birth_date if birth_date else None,
                                    phone if phone else None,
                                    email if email else None,
                                    self.current_user_id
                                ))

                                # 更新病人表
                                sql = """
                                UPDATE Patients 
                                SET medical_history = %s, allergies = %s
                                WHERE patient_id = %s
                                """
                                cursor.execute(sql, (
                                    medical_history if medical_history else None,
                                    allergies if allergies else None,
                                    self.current_user_id
                                ))

                                # 提交事务
                                conn.commit()

                                messagebox.showinfo("成功", "个人信息更新成功")
                                edit_window.destroy()
                                self.show_personal_info()

                        except Exception as e:
                            conn.rollback()
                            raise e
                        finally:
                            conn.close()

                    except Exception as e:
                        messagebox.showerror("错误", f"更新个人信息失败: {str(e)}")

                ttk.Button(form_frame, text="保存修改", command=save_changes).grid(row=7, column=0, columnspan=2,
                                                                                   pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载编辑页面失败: {str(e)}")
        finally:
            if conn:
                conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = PatientAppointmentSystem(root)
    root.mainloop()
    import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from datetime import datetime, timedelta
import hashlib

class PatientAppointmentSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("医院门诊预约系统 - 病人端")
        self.root.geometry("1000x600")
        self.root.minsize(800, 500)

        # 数据库配置
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '123456',
            'database': 'hospital_appointment',
            'charset': 'utf8mb4',
            'cursorclass': pymysql.cursors.DictCursor
        }

        # 当前登录用户ID
        self.current_user_id = None

        # 创建主框架
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # 创建登录界面
        self.create_login_ui()

    def create_login_ui(self):
        """创建登录界面"""
        self.clear_main_frame()

        # 标题
        title_label = ttk.Label(self.main_frame, text="病人登录/注册", font=("SimHei", 24, "bold"))
        title_label.pack(pady=50)

        # 登录表单框架
        login_frame = ttk.Frame(self.main_frame)
        login_frame.pack(pady=30)

        # 用户名
        ttk.Label(login_frame, text="用户名:").grid(row=0, column=0, sticky="e", pady=10)
        self.username_entry = ttk.Entry(login_frame, width=30)
        self.username_entry.grid(row=0, column=1, sticky="w", pady=10)

        # 密码
        ttk.Label(login_frame, text="密码:").grid(row=1, column=0, sticky="e", pady=10)
        self.password_entry = ttk.Entry(login_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky="w", pady=10)

        # 登录按钮
        ttk.Button(login_frame, text="登录", command=self.login).grid(row=2, column=0, columnspan=2, pady=20)

        # 注册按钮
        ttk.Button(login_frame, text="注册新账户", command=self.show_register_ui).grid(row=3, column=0, columnspan=2, pady=10)

    def login(self):
        """处理登录逻辑"""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("错误", "请输入用户名和密码")
            return

        try:
            # 计算密码的SHA256哈希
            hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询用户
                sql = "SELECT user_id, password_hash, role FROM Users WHERE username = %s"
                cursor.execute(sql, (username,))
                user = cursor.fetchone()

                if user and user['password_hash'] == hashed_password:
                    if user['role'] == 'patient':
                        self.current_user_id = user['user_id']
                        self.create_main_ui()
                    else:
                        messagebox.showerror("错误", "该账户不是病人账户")
                else:
                    messagebox.showerror("错误", "用户名或密码错误")

            conn.close()
        except Exception as e:
            messagebox.showerror("错误", f"数据库连接错误: {str(e)}")

    def show_register_ui(self):
        """显示注册界面"""
        self.clear_main_frame()

        # 标题
        title_label = ttk.Label(self.main_frame, text="新病人注册", font=("SimHei", 24, "bold"))
        title_label.pack(pady=30)

        # 注册表单框架
        register_frame = ttk.Frame(self.main_frame)
        register_frame.pack(pady=20)

        # 用户名
        ttk.Label(register_frame, text="用户名:").grid(row=0, column=0, sticky="e", pady=5)
        self.reg_username_entry = ttk.Entry(register_frame, width=30)
        self.reg_username_entry.grid(row=0, column=1, sticky="w", pady=5)

        # 密码
        ttk.Label(register_frame, text="密码:").grid(row=1, column=0, sticky="e", pady=5)
        self.reg_password_entry = ttk.Entry(register_frame, width=30, show="*")
        self.reg_password_entry.grid(row=1, column=1, sticky="w", pady=5)

        # 确认密码
        ttk.Label(register_frame, text="确认密码:").grid(row=2, column=0, sticky="e", pady=5)
        self.reg_confirm_password_entry = ttk.Entry(register_frame, width=30, show="*")
        self.reg_confirm_password_entry.grid(row=2, column=1, sticky="w", pady=5)

        # 姓名
        ttk.Label(register_frame, text="姓名:").grid(row=3, column=0, sticky="e", pady=5)
        self.reg_name_entry = ttk.Entry(register_frame, width=30)
        self.reg_name_entry.grid(row=3, column=1, sticky="w", pady=5)

        # 性别
        ttk.Label(register_frame, text="性别:").grid(row=4, column=0, sticky="e", pady=5)
        self.reg_gender_var = tk.StringVar(value="M")
        ttk.Radiobutton(register_frame, text="男", variable=self.reg_gender_var, value="M").grid(row=4, column=1, sticky="w", pady=5)
        ttk.Radiobutton(register_frame, text="女", variable=self.reg_gender_var, value="F").grid(row=4, column=1, sticky="", pady=5)

        # 出生日期
        ttk.Label(register_frame, text="出生日期 (YYYY-MM-DD):").grid(row=5, column=0, sticky="e", pady=5)
        self.reg_birth_date_entry = ttk.Entry(register_frame, width=30)
        self.reg_birth_date_entry.grid(row=5, column=1, sticky="w", pady=5)

        # 联系电话
        ttk.Label(register_frame, text="联系电话:").grid(row=6, column=0, sticky="e", pady=5)
        self.reg_phone_entry = ttk.Entry(register_frame, width=30)
        self.reg_phone_entry.grid(row=6, column=1, sticky="w", pady=5)

        # 电子邮箱
        ttk.Label(register_frame, text="电子邮箱:").grid(row=7, column=0, sticky="e", pady=5)
        self.reg_email_entry = ttk.Entry(register_frame, width=30)
        self.reg_email_entry.grid(row=7, column=1, sticky="w", pady=5)

        # 过敏史
        ttk.Label(register_frame, text="过敏史:").grid(row=8, column=0, sticky="e", pady=5)
        self.reg_allergies_entry = ttk.Entry(register_frame, width=30)
        self.reg_allergies_entry.grid(row=8, column=1, sticky="w", pady=5)

        # 病史
        ttk.Label(register_frame, text="病史:").grid(row=9, column=0, sticky="e", pady=5)
        self.reg_medical_history_entry = ttk.Entry(register_frame, width=30)
        self.reg_medical_history_entry.grid(row=9, column=1, sticky="w", pady=5)

        # 注册按钮
        ttk.Button(register_frame, text="注册", command=self.register).grid(row=10, column=0, columnspan=2, pady=20)

        # 返回登录按钮
        ttk.Button(register_frame, text="返回登录", command=self.create_login_ui).grid(row=11, column=0, columnspan=2, pady=10)

    def register(self):
        """处理注册逻辑"""
        username = self.reg_username_entry.get()
        password = self.reg_password_entry.get()
        confirm_password = self.reg_confirm_password_entry.get()
        name = self.reg_name_entry.get()
        gender = self.reg_gender_var.get()
        birth_date = self.reg_birth_date_entry.get()
        phone = self.reg_phone_entry.get()
        email = self.reg_email_entry.get()
        allergies = self.reg_allergies_entry.get()
        medical_history = self.reg_medical_history_entry.get()

        # 验证输入
        if not username or not password or not confirm_password or not name or not gender:
            messagebox.showerror("错误", "请填写必填字段（用户名、密码、姓名、性别）")
            return

        if password != confirm_password:
            messagebox.showerror("错误", "两次输入的密码不一致")
            return

        if birth_date:
            try:
                datetime.strptime(birth_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "出生日期格式不正确，请使用YYYY-MM-DD格式")
                return

        if email and "@" not in email:
            messagebox.showerror("错误", "请输入有效的电子邮箱地址")
            return

        try:
            # 计算密码哈希
            hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 检查用户名是否已存在
                sql = "SELECT user_id FROM Users WHERE username = %s"
                cursor.execute(sql, (username,))
                if cursor.fetchone():
                    messagebox.showerror("错误", "用户名已存在")
                    return

                # 开始事务
                conn.begin()

                # 插入用户表
                sql = """
                INSERT INTO Users (username, password_hash, role, name, gender, birth_date, contact_phone, email)
                VALUES (%s, %s, 'patient', %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    username,
                    hashed_password,
                    name,
                    gender,
                    birth_date if birth_date else None,
                    phone if phone else None,
                    email if email else None
                ))

                # 获取新用户ID
                patient_id = cursor.lastrowid

                # 插入病人表
                sql = """
                INSERT INTO Patients (patient_id, medical_history, allergies)
                VALUES (%s, %s, %s)
                """
                cursor.execute(sql, (
                    patient_id,
                    medical_history if medical_history else None,
                    allergies if allergies else None
                ))

                # 提交事务
                conn.commit()

                messagebox.showinfo("成功", "注册成功！请使用新账户登录")
                self.create_login_ui()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("错误", f"注册失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def create_main_ui(self):
        """创建主界面"""
        self.clear_main_frame()

        # 获取病人信息
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询病人信息
                sql = """
                SELECT u.name, p.medical_history, p.allergies 
                FROM Users u
                JOIN Patients p ON u.user_id = p.patient_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                patient = cursor.fetchone()

                if not patient:
                    messagebox.showerror("错误", "无法获取病人信息")
                    self.create_login_ui()
                    return

                # 顶部信息栏
                top_frame = ttk.Frame(self.main_frame)
                top_frame.pack(fill=tk.X, padx=20, pady=10)

                # 欢迎信息
                welcome_label = ttk.Label(top_frame, text=f"欢迎，{patient['name']} 患者", font=("SimHei", 14))
                welcome_label.pack(side=tk.LEFT, padx=10)

                # 退出按钮
                ttk.Button(top_frame, text="退出登录", command=self.logout).pack(side=tk.RIGHT, padx=10)

                # 菜单框架
                menu_frame = ttk.Frame(self.main_frame)
                menu_frame.pack(fill=tk.X, padx=20, pady=10)

                # 菜单按钮
                ttk.Button(menu_frame, text="预约挂号", command=lambda: self.show_appointment_ui()).pack(side=tk.LEFT, padx=5)
                ttk.Button(menu_frame, text="我的预约", command=lambda: self.show_my_appointments()).pack(side=tk.LEFT, padx=5)
                ttk.Button(menu_frame, text="我的病历", command=lambda: self.show_medical_records()).pack(side=tk.LEFT, padx=5)
                ttk.Button(menu_frame, text="个人信息", command=lambda: self.show_personal_info()).pack(side=tk.LEFT, padx=5)

                # 内容框架
                self.content_frame = ttk.Frame(self.main_frame)
                self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                # 默认显示预约挂号界面
                self.show_appointment_ui()

        except Exception as e:
            messagebox.showerror("错误", f"加载主界面失败: {str(e)}")
            self.create_login_ui()
        finally:
            if conn:
                conn.close()

    def logout(self):
        """退出登录"""
        self.current_user_id = None
        self.create_login_ui()

    def clear_main_frame(self):
        """清除主内容区"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_appointment_ui(self):
        """显示预约挂号界面"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="预约挂号", font=("SimHei", 16, "bold")).pack(pady=10)

        # 查询条件框架
        filter_frame = ttk.Frame(self.content_frame)
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        # 科室选择
        ttk.Label(filter_frame, text="科室:").grid(row=0, column=0, sticky="e", padx=5)
        self.department_combo = ttk.Combobox(filter_frame, width=20)
        self.department_combo.grid(row=0, column=1, sticky="w", padx=5)

        # 医生选择
        ttk.Label(filter_frame, text="医生:").grid(row=0, column=2, sticky="e", padx=5)
        self.doctor_combo = ttk.Combobox(filter_frame, width=20)
        self.doctor_combo.grid(row=0, column=3, sticky="w", padx=5)

        # 日期选择
        ttk.Label(filter_frame, text="日期:").grid(row=0, column=4, sticky="e", padx=5)
        self.date_entry = ttk.Entry(filter_frame, width=12)
        self.date_entry.grid(row=0, column=5, sticky="w", padx=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # 查询按钮
        ttk.Button(filter_frame, text="查询", command=self.load_available_schedules).grid(row=0, column=6, padx=10)

        # 加载科室数据
        self.load_departments()

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建表格
        columns = ("schedule_id", "doctor_name", "department_name", "schedule_date", "start_time", "end_time", "available_slots", "操作")
        self.schedule_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.schedule_tree.heading("schedule_id", text="排班ID")
        self.schedule_tree.heading("doctor_name", text="医生姓名")
        self.schedule_tree.heading("department_name", text="科室")
        self.schedule_tree.heading("schedule_date", text="日期")
        self.schedule_tree.heading("start_time", text="开始时间")
        self.schedule_tree.heading("end_time", text="结束时间")
        self.schedule_tree.heading("available_slots", text="剩余号数")
        self.schedule_tree.heading("操作", text="操作")

        # 设置列宽
        self.schedule_tree.column("schedule_id", width=80)
        self.schedule_tree.column("doctor_name", width=100)
        self.schedule_tree.column("department_name", width=100)
        self.schedule_tree.column("schedule_date", width=100)
        self.schedule_tree.column("start_time", width=80)
        self.schedule_tree.column("end_time", width=80)
        self.schedule_tree.column("available_slots", width=80)
        self.schedule_tree.column("操作", width=100)

        self.schedule_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.schedule_tree.yview)
        self.schedule_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.schedule_tree.bind("<Double-1>", self.on_schedule_double_click)

    def load_departments(self):
        """加载科室数据"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = "SELECT department_id, department_name FROM Departments ORDER BY department_name"
                cursor.execute(sql)
                departments = cursor.fetchall()
                self.department_combo['values'] = [f"{d['department_id']}. {d['department_name']}" for d in departments]
                self.department_combo.current(0)
                self.load_doctors()
        except Exception as e:
            messagebox.showerror("错误", f"加载科室数据失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def load_doctors(self):
        """加载医生数据"""
        try:
            department_id = self.department_combo.get().split('.')[0]
            if not department_id:
                return

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT d.doctor_id, u.name, d.title 
                FROM Doctors d
                JOIN Users u ON d.doctor_id = u.user_id
                WHERE d.department_id = %s AND d.is_accepting_patients = 1
                ORDER BY u.name
                """
                cursor.execute(sql, (department_id,))
                doctors = cursor.fetchall()
                self.doctor_combo['values'] = [f"{d['doctor_id']}. {d['name']} {d['title']}" for d in doctors]
                if doctors:
                    self.doctor_combo.current(0)
                else:
                    self.doctor_combo.set('')
        except Exception as e:
            messagebox.showerror("错误", f"加载医生数据失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def load_available_schedules(self):
        """加载可预约的排班"""
        department_id = self.department_combo.get().split('.')[0] if self.department_combo.get() else None
        doctor_id = self.doctor_combo.get().split('.')[0] if self.doctor_combo.get() else None
        schedule_date = self.date_entry.get()

        try:
            datetime.strptime(schedule_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "请输入正确的日期格式 (YYYY-MM-DD)")
            return

        # 清除表格
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    s.schedule_id,
                    u.name AS doctor_name,
                    d.department_name,
                    s.schedule_date,
                    s.start_time,
                    s.end_time,
                    s.available_slots
                FROM Schedules s
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE s.schedule_date = %s
                AND s.status = 'available'
                AND s.available_slots > 0
                """
                params = [schedule_date]

                if department_id:
                    sql += " AND s.department_id = %s"
                    params.append(department_id)

                if doctor_id:
                    sql += " AND s.doctor_id = %s"
                    params.append(doctor_id)

                sql += " ORDER BY s.schedule_date, s.start_time"

                cursor.execute(sql, tuple(params))
                schedules = cursor.fetchall()

                for schedule in schedules:
                    self.schedule_tree.insert("", tk.END, values=(
                        schedule['schedule_id'],
                        schedule['doctor_name'],
                        schedule['department_name'],
                        schedule['schedule_date'],
                        schedule['start_time'],
                        schedule['end_time'],
                        schedule['available_slots'],
                        "预约"
                    ))

        except Exception as e:
            messagebox.showerror("错误", f"加载排班信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_schedule_double_click(self, event):
        """处理排班双击事件"""
        item = self.schedule_tree.selection()[0]
        values = self.schedule_tree.item(item, "values")
        schedule_id = values[0]

        # 获取排班详情
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    s.schedule_id,
                    u.name AS doctor_name,
                    d.department_name,
                    s.schedule_date,
                    s.start_time,
                    s.end_time,
                    doc.title,
                    doc.consultation_fee
                FROM Schedules s
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE s.schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))
                schedule = cursor.fetchone()

                if not schedule:
                    messagebox.showerror("错误", "无法获取排班信息")
                    return

                # 创建预约窗口
                appointment_window = tk.Toplevel(self.root)
                appointment_window.title("预约挂号")
                appointment_window.geometry("500x400")
                appointment_window.resizable(False, False)

                # 预约信息框架
                info_frame = ttk.LabelFrame(appointment_window, text="预约信息")
                info_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

                # 显示排班信息
                ttk.Label(info_frame, text=f"医生: {schedule['doctor_name']} {schedule['title']}").grid(row=0, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"科室: {schedule['department_name']}").grid(row=1, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"日期: {schedule['schedule_date']}").grid(row=2, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"时间: {schedule['start_time']} - {schedule['end_time']}").grid(row=3, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"挂号费: ¥{schedule['consultation_fee']}").grid(row=4, column=0, sticky="w", padx=10, pady=5)

                # 预约时间选择
                ttk.Label(info_frame, text="选择具体时间:").grid(row=5, column=0, sticky="w", padx=10, pady=5)

                # 计算可用的时间段
                start_time = datetime.strptime(schedule['start_time'], "%H:%M:%S")
                end_time = datetime.strptime(schedule['end_time'], "%H:%M:%S")
                slot_duration = 30  # 30分钟一个时段

                time_slots = []
                current_time = start_time
                while current_time + timedelta(minutes=slot_duration) <= end_time:
                    time_slots.append(current_time.strftime("%H:%M"))
                    current_time += timedelta(minutes=slot_duration)

                self.time_slot_combo = ttk.Combobox(info_frame, values=time_slots)
                self.time_slot_combo.grid(row=5, column=1, sticky="w", padx=10, pady=5)
                if time_slots:
                    self.time_slot_combo.current(0)

                # 症状描述
                ttk.Label(info_frame, text="症状描述:").grid(row=6, column=0, sticky="nw", padx=10, pady=5)
                self.symptoms_entry = tk.Text(info_frame, height=3, width=30)
                self.symptoms_entry.grid(row=6, column=1, sticky="nw", padx=10, pady=5)

                # 预约按钮
                ttk.Button(info_frame, text="确认预约", command=lambda: self.book_appointment(schedule_id, schedule['schedule_date'], appointment_window)).grid(row=7, column=0, columnspan=2, pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"获取排班详情失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def book_appointment(self, schedule_id, schedule_date, window):
        """处理预约挂号"""
        time_slot = self.time_slot_combo.get()
        symptoms = self.symptoms_entry.get("1.0", tk.END).strip()

        if not time_slot:
            messagebox.showerror("错误", "请选择具体时间")
            return

        try:
            # 构造完整的预约时间
            appointment_time = f"{schedule_date} {time_slot}:00"
            datetime.strptime(appointment_time, "%Y-%m-%d %H:%M:%S")

            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 检查是否已有该排班的预约
                sql = """
                SELECT appointment_id 
                FROM Appointments 
                WHERE patient_id = %s AND schedule_id = %s AND status IN ('pending', 'confirmed')
                """
                cursor.execute(sql, (self.current_user_id, schedule_id))
                if cursor.fetchone():
                    messagebox.showerror("错误", "您已预约该医生的该时段")
                    return

                # 检查时间段是否已被占用
                sql = """
                SELECT appointment_id 
                FROM Appointments 
                WHERE schedule_id = %s AND appointment_time = %s AND status IN ('pending', 'confirmed')
                """
                cursor.execute(sql, (schedule_id, appointment_time))
                if cursor.fetchone():
                    messagebox.showerror("错误", "该时段已被其他患者预约")
                    return

                # 开始事务
                conn.begin()

                # 创建预约记录
                sql = """
                INSERT INTO Appointments (patient_id, schedule_id, appointment_time, status, notes)
                VALUES (%s, %s, %s, 'pending', %s)
                """
                cursor.execute(sql, (
                    self.current_user_id,
                    schedule_id,
                    appointment_time,
                    symptoms if symptoms else None
                ))

                # 更新排班可用名额
                sql = """
                UPDATE Schedules 
                SET available_slots = available_slots - 1
                WHERE schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))

                # 检查是否已满
                sql = """
                SELECT available_slots FROM Schedules WHERE schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))
                available_slots = cursor.fetchone()['available_slots']
                if available_slots == 0:
                    sql = """
                    UPDATE Schedules 
                    SET status = 'full'
                    WHERE schedule_id = %s
                    """
                    cursor.execute(sql, (schedule_id,))

                # 创建预约提醒
                sql = """
                INSERT INTO AppointmentReminders (appointment_id, reminder_type, reminder_time)
                VALUES (LAST_INSERT_ID(), 'sms', %s)
                """
                cursor.execute(sql, (appointment_time,))

                # 提交事务
                conn.commit()

                messagebox.showinfo("成功", "预约成功！")
                window.destroy()
                self.show_my_appointments()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("错误", f"预约失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_my_appointments(self):
        """显示我的预约"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="我的预约", font=("SimHei", 16, "bold")).pack(pady=10)

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建表格
        columns = ("appointment_id", "doctor_name", "department_name", "appointment_time", "status", "操作")
        self.appointment_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.appointment_tree.heading("appointment_id", text="预约ID")
        self.appointment_tree.heading("doctor_name", text="医生姓名")
        self.appointment_tree.heading("department_name", text="科室")
        self.appointment_tree.heading("appointment_time", text="预约时间")
        self.appointment_tree.heading("status", text="状态")
        self.appointment_tree.heading("操作", text="操作")

        # 设置列宽
        self.appointment_tree.column("appointment_id", width=80)
        self.appointment_tree.column("doctor_name", width=100)
        self.appointment_tree.column("department_name", width=100)
        self.appointment_tree.column("appointment_time", width=150)
        self.appointment_tree.column("status", width=80)
        self.appointment_tree.column("操作", width=100)

        self.appointment_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.appointment_tree.yview)
        self.appointment_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.appointment_tree.bind("<Double-1>", self.on_appointment_double_click)

        # 加载预约数据
        self.load_my_appointments()

    def load_my_appointments(self):
        """加载我的预约数据"""
        # 清除表格
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    a.appointment_id,
                    u.name AS doctor_name,
                    d.department_name,
                    a.appointment_time,
                    a.status
                FROM Appointments a
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE a.patient_id = %s
                ORDER BY a.appointment_time DESC
                """
                cursor.execute(sql, (self.current_user_id,))
                appointments = cursor.fetchall()

                for appointment in appointments:
                    # 确定操作按钮文本
                    if appointment['status'] == 'pending':
                        action = "取消预约"
                    elif appointment['status'] == 'confirmed':
                        action = "取消预约"
                    elif appointment['status'] == 'completed':
                        action = "查看病历"
                    else:
                        action = "无操作"

                    self.appointment_tree.insert("", tk.END, values=(
                        appointment['appointment_id'],
                        appointment['doctor_name'],
                        appointment['department_name'],
                        appointment['appointment_time'],
                        appointment['status'],
                        action
                    ))

        except Exception as e:
            messagebox.showerror("错误", f"加载预约信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_appointment_double_click(self, event):
        """处理预约双击事件"""
        item = self.appointment_tree.selection()[0]
        values = self.appointment_tree.item(item, "values")
        appointment_id = values[0]
        status = values[4]
        action = values[5]

        if action == "取消预约":
            self.cancel_appointment(appointment_id)
        elif action == "查看病历":
            self.view_medical_record(appointment_id)

    def cancel_appointment(self, appointment_id):
        """取消预约"""
        if not messagebox.askyesno("确认", "确定要取消此预约吗？"):
            return

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 开始事务
                conn.begin()

                # 获取排班ID
                sql = "SELECT schedule_id FROM Appointments WHERE appointment_id = %s"
                cursor.execute(sql, (appointment_id,))
                result = cursor.fetchone()
                if not result:
                    messagebox.showerror("错误", "预约不存在")
                    return

                schedule_id = result['schedule_id']

                # 更新预约状态
                sql = """
                UPDATE Appointments 
                SET status = 'cancelled', 
                    cancellation_reason = '患者主动取消'
                WHERE appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))

                # 更新排班可用名额
                sql = """
                UPDATE Schedules 
                SET available_slots = available_slots + 1,
                    status = CASE
                        WHEN available_slots + 1 > 0 THEN 'available'
                        ELSE status
                    END
                WHERE schedule_id = %s
                """
                cursor.execute(sql, (schedule_id,))

                # 更新预约提醒状态
                sql = """
                UPDATE AppointmentReminders 
                SET is_sent = TRUE,
                    sent_time = NOW()
                WHERE appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))

                # 提交事务
                conn.commit()

                messagebox.showinfo("成功", "预约已取消")
                self.load_my_appointments()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("错误", f"取消预约失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_medical_records(self):
        """显示我的病历"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="我的病历", font=("SimHei", 16, "bold")).pack(pady=10)

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建表格
        columns = ("record_id", "doctor_name", "department_name", "record_time", "diagnosis", "操作")
        self.record_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.record_tree.heading("record_id", text="病历ID")
        self.record_tree.heading("doctor_name", text="医生姓名")
        self.record_tree.heading("department_name", text="科室")
        self.record_tree.heading("record_time", text="记录时间")
        self.record_tree.heading("diagnosis", text="诊断结果")
        self.record_tree.heading("操作", text="操作")

        # 设置列宽
        self.record_tree.column("record_id", width=80)
        self.record_tree.column("doctor_name", width=100)
        self.record_tree.column("department_name", width=100)
        self.record_tree.column("record_time", width=150)
        self.record_tree.column("diagnosis", width=200)
        self.record_tree.column("操作", width=100)

        self.record_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.record_tree.yview)
        self.record_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.record_tree.bind("<Double-1>", self.on_record_double_click)

        # 加载病历数据
        self.load_medical_records()

    def load_medical_records(self):
        """加载病历数据"""
        # 清除表格
        for item in self.record_tree.get_children():
            self.record_tree.delete(item)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT 
                    mr.record_id,
                    u.name AS doctor_name,
                    d.department_name,
                    mr.record_time,
                    mr.diagnosis
                FROM MedicalRecords mr
                JOIN Doctors doc ON mr.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON doc.department_id = d.department_id
                WHERE mr.patient_id = %s
                ORDER BY mr.record_time DESC
                """
                cursor.execute(sql, (self.current_user_id,))
                records = cursor.fetchall()

                for record in records:
                    self.record_tree.insert("", tk.END, values=(
                        record['record_id'],
                        record['doctor_name'],
                        record['department_name'],
                        record['record_time'],
                        (record['diagnosis'] or "")[:50] + ("..." if len(record['diagnosis'] or "") > 50 else ""),
                        "查看详情"
                    ))

        except Exception as e:
            messagebox.showerror("错误", f"加载病历信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_record_double_click(self, event):
        """处理病历双击事件"""
        item = self.record_tree.selection()[0]
        values = self.record_tree.item(item, "values")
        record_id = values[0]

        # 查看病历详情
        self.view_medical_record_detail(record_id)

    def view_medical_record(self, appointment_id):
        """查看预约关联的病历"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT record_id FROM MedicalRecords WHERE appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))
                record = cursor.fetchone()

                if record:
                    self.view_medical_record_detail(record['record_id'])
                else:
                    messagebox.showinfo("提示", "该预约尚未生成病历")

        except Exception as e:
            messagebox.showerror("错误", f"查看病历失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def view_medical_record_detail(self, record_id):
        """查看病历详情"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取病历信息
                sql = """
                SELECT 
                    mr.*,
                    u.name AS doctor_name,
                    d.department_name
                FROM MedicalRecords mr
                JOIN Doctors doc ON mr.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON doc.department_id = d.department_id
                WHERE mr.record_id = %s
                """
                cursor.execute(sql, (record_id,))
                record = cursor.fetchone()

                if not record:
                    messagebox.showerror("错误", "病历不存在")
                    return

                # 获取药品信息
                sql = """
                SELECT 
                    m.name,
                    mrm.dosage,
                    mrm.frequency,
                    mrm.duration
                FROM MedicalRecordMedications mrm
                JOIN Medications m ON mrm.medication_id = m.medication_id
                WHERE mrm.record_id = %s
                """
                cursor.execute(sql, (record_id,))
                medications = cursor.fetchall()

                # 创建病历窗口
                record_window = tk.Toplevel(self.root)
                record_window.title(f"病历详情 - {record['record_time']}")
                record_window.geometry("700x600")
                record_window.resizable(True, True)

                # 基本信息框架
                info_frame = ttk.LabelFrame(record_window, text="基本信息")
                info_frame.pack(fill=tk.X, padx=10, pady=10)

                ttk.Label(info_frame, text=f"医生: {record['doctor_name']}").grid(row=0, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"科室: {record['department_name']}").grid(row=0, column=1, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"记录时间: {record['record_time']}").grid(row=1, column=0, sticky="w", padx=10, pady=5)

                # 诊断信息框架
                diagnosis_frame = ttk.LabelFrame(record_window, text="诊断信息")
                diagnosis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

                # 症状
                ttk.Label(diagnosis_frame, text="症状:").grid(row=0, column=0, sticky="nw", padx=10, pady=5)
                symptoms_text = tk.Text(diagnosis_frame, height=3, width=60)
                symptoms_text.grid(row=0, column=1, sticky="nw", padx=10, pady=5)
                symptoms_text.insert("1.0", record['symptoms'] or "")
                symptoms_text.config(state=tk.DISABLED)

                # 诊断结果
                ttk.Label(diagnosis_frame, text="诊断结果:").grid(row=1, column=0, sticky="nw", padx=10, pady=5)
                diagnosis_text = tk.Text(diagnosis_frame, height=3, width=60)
                diagnosis_text.grid(row=1, column=1, sticky="nw", padx=10, pady=5)
                diagnosis_text.insert("1.0", record['diagnosis'] or "")
                diagnosis_text.config(state=tk.DISABLED)

                # 治疗方案
                ttk.Label(diagnosis_frame, text="治疗方案:").grid(row=2, column=0, sticky="nw", padx=10, pady=5)
                treatment_text = tk.Text(diagnosis_frame, height=3, width=60)
                treatment_text.grid(row=2, column=1, sticky="nw", padx=10, pady=5)
                treatment_text.insert("1.0", record['treatment_plan'] or "")
                treatment_text.config(state=tk.DISABLED)

                # 检查结果
                ttk.Label(diagnosis_frame, text="检查结果:").grid(row=3, column=0, sticky="nw", padx=10, pady=5)
                examination_text = tk.Text(diagnosis_frame, height=3, width=60)
                examination_text.grid(row=3, column=1, sticky="nw", padx=10, pady=5)
                examination_text.insert("1.0", record['examination_results'] or "")
                examination_text.config(state=tk.DISABLED)

                # 药品信息框架
                med_frame = ttk.LabelFrame(record_window, text="药品信息")
                med_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

                # 创建药品表格
                med_columns = ("name", "dosage", "frequency", "duration")
                med_tree = ttk.Treeview(med_frame, columns=med_columns, show="headings")

                # 设置列标题
                med_tree.heading("name", text="药品名称")
                med_tree.heading("dosage", text="剂量")
                med_tree.heading("frequency", text="频率")
                med_tree.heading("duration", text="疗程")

                # 设置列宽
                med_tree.column("name", width=200)
                med_tree.column("dosage", width=150)
                med_tree.column("frequency", width=150)
                med_tree.column("duration", width=150)

                med_tree.pack(fill=tk.BOTH, expand=True)

                # 添加滚动条
                med_scrollbar = ttk.Scrollbar(med_frame, orient=tk.VERTICAL, command=med_tree.yview)
                med_tree.configure(yscroll=med_scrollbar.set)
                med_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

                # 添加药品数据
                for med in medications:
                    med_tree.insert("", tk.END, values=(
                        med['name'],
                        med['dosage'],
                        med['frequency'],
                        med['duration']
                    ))

                ttk.Button(record_window, text="关闭", command=record_window.destroy).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"查看病历详情失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_personal_info(self):
        """显示个人信息"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="个人信息", font=("SimHei", 16, "bold")).pack(pady=10)

        # 加载个人信息
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询个人信息
                sql = """
                SELECT u.*, p.medical_history, p.allergies 
                FROM Users u
                JOIN Patients p ON u.user_id = p.patient_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                user = cursor.fetchone()

                if not user:
                    messagebox.showerror("错误", "无法获取个人信息")
                    return

                # 创建信息框架
                info_frame = ttk.LabelFrame(self.content_frame, text="基本信息")
                info_frame.pack(fill=tk.X, padx=20, pady=10)

                # 显示个人信息
                ttk.Label(info_frame, text=f"用户名: {user['username']}").grid(row=0, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"姓名: {user['name']}").grid(row=0, column=1, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"性别: {'男' if user['gender'] == 'M' else '女' if user['gender'] == 'F' else '其他'}").grid(row=1, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"出生日期: {user['birth_date'] or '未设置'}").grid(row=1, column=1, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"联系电话: {user['contact_phone'] or '未设置'}").grid(row=2, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"电子邮箱: {user['email'] or '未设置'}").grid(row=2, column=1, sticky="w", padx=10, pady=5)

                # 医疗信息框架
                medical_frame = ttk.LabelFrame(self.content_frame, text="医疗信息")
                medical_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                ttk.Label(medical_frame, text="过敏史:").grid(row=0, column=0, sticky="nw", padx=10, pady=5)
                allergies_text = tk.Text(medical_frame, height=3, width=60)
                allergies_text.grid(row=0, column=1, sticky="nw", padx=10, pady=5)
                allergies_text.insert("1.0", user['allergies'] or "")
                allergies_text.config(state=tk.DISABLED)

                ttk.Label(medical_frame, text="病史:").grid(row=1, column=0, sticky="nw", padx=10, pady=5)
                history_text = tk.Text(medical_frame, height=5, width=60)
                history_text.grid(row=1, column=1, sticky="nw", padx=10, pady=5)
                history_text.insert("1.0", user['medical_history'] or "")
                history_text.config(state=tk.DISABLED)

                # 编辑按钮
                ttk.Button(self.content_frame, text="编辑个人信息", command=self.edit_personal_info).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载个人信息失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def edit_personal_info(self):
        """编辑个人信息"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询个人信息
                sql = """
                SELECT u.*, p.medical_history, p.allergies 
                FROM Users u
                JOIN Patients p ON u.user_id = p.patient_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                user = cursor.fetchone()

                if not user:
                    messagebox.showerror("错误", "无法获取个人信息")
                    return

                # 创建编辑窗口
                edit_window = tk.Toplevel(self.root)
                edit_window.title("编辑个人信息")
                edit_window.geometry("600x500")
                edit_window.resizable(True, True)

                # 表单框架
                form_frame = ttk.Frame(edit_window)
                form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

                # 姓名
                ttk.Label(form_frame, text="姓名:").grid(row=0, column=0, sticky="e", pady=10)
                name_entry = ttk.Entry(form_frame, width=30)
                name_entry.grid(row=0, column=1, sticky="w", pady=10)
                name_entry.insert(0, user['name'])

                # 性别
                ttk.Label(form_frame, text="性别:").grid(row=1, column=0, sticky="e", pady=10)
                gender_var = tk.StringVar()
                gender_var.set(user['gender'])
                ttk.Radiobutton(form_frame, text="男", variable=gender_var, value="M").grid(row=1, column=1, sticky="w", pady=10)
                ttk.Radiobutton(form_frame, text="女", variable=gender_var, value="F").grid(row=1, column=1, sticky="", pady=10)

                # 出生日期
                ttk.Label(form_frame, text="出生日期 (YYYY-MM-DD):").grid(row=2, column=0, sticky="e", pady=10)
                birth_date_entry = ttk.Entry(form_frame, width=30)
                birth_date_entry.grid(row=2, column=1, sticky="w", pady=10)
                birth_date_entry.insert(0, user['birth_date'] or "")

                # 联系电话
                ttk.Label(form_frame, text="联系电话:").grid(row=3, column=0, sticky="e", pady=10)
                phone_entry = ttk.Entry(form_frame, width=30)
                phone_entry.grid(row=3, column=1, sticky="w", pady=10)
                phone_entry.insert(0, user['contact_phone'] or "")

                # 电子邮箱
                ttk.Label(form_frame, text="电子邮箱:").grid(row=4, column=0, sticky="e", pady=10)
                email_entry = ttk.Entry(form_frame, width=30)
                email_entry.grid(row=4, column=1, sticky="w", pady=10)
                email_entry.insert(0, user['email'] or "")

                # 过敏史
                ttk.Label(form_frame, text="过敏史:").grid(row=5, column=0, sticky="ne", pady=10)
                allergies_text = tk.Text(form_frame, height=3, width=30)
                allergies_text.grid(row=5, column=1, sticky="nw", pady=10)
                allergies_text.insert("1.0", user['allergies'] or "")

                # 病史
                ttk.Label(form_frame, text="病史:").grid(row=6, column=0, sticky="ne", pady=10)
                history_text = tk.Text(form_frame, height=5, width=30)
                history_text.grid(row=6, column=1, sticky="nw", pady=10)
                history_text.insert("1.0", user['medical_history'] or "")

                # 保存按钮
                def save_changes():
                    try:
                        name = name_entry.get().strip()
                        gender = gender_var.get()
                        birth_date = birth_date_entry.get().strip()
                        phone = phone_entry.get().strip()
                        email = email_entry.get().strip()
                        allergies = allergies_text.get("1.0", tk.END).strip()
                        medical_history = history_text.get("1.0", tk.END).strip()

                        if not name or not gender:
                            messagebox.showerror("错误", "姓名和性别不能为空")
                            return

                        if birth_date:
                            try:
                                datetime.strptime(birth_date, "%Y-%m-%d")
                            except ValueError:
                                messagebox.showerror("错误", "出生日期格式不正确，请使用YYYY-MM-DD格式")
                                return

                        if email and "@" not in email:
                            messagebox.showerror("错误", "请输入有效的电子邮箱地址")
                            return

                        conn = pymysql.connect(**self.db_config)
                        try:
                            with conn.cursor() as cursor:
                                # 开始事务
                                conn.begin()

                                # 更新用户表
                                sql = """
                                UPDATE Users 
                                SET name = %s, gender = %s, birth_date = %s, contact_phone = %s, email = %s
                                WHERE user_id = %s
                                """
                                cursor.execute(sql, (
                                    name,
                                    gender,
                                    birth_date if birth_date else None,
                                    phone if phone else None,
                                    email if email else None,
                                    self.current_user_id
                                ))

                                # 更新病人表
                                sql = """
                                UPDATE Patients 
                                SET medical_history = %s, allergies = %s
                                WHERE patient_id = %s
                                """
                                cursor.execute(sql, (
                                    medical_history if medical_history else None,
                                    allergies if allergies else None,
                                    self.current_user_id
                                ))

                                # 提交事务
                                conn.commit()

                                messagebox.showinfo("成功", "个人信息更新成功")
                                edit_window.destroy()
                                self.show_personal_info()

                        except Exception as e:
                            conn.rollback()
                            raise e
                        finally:
                            conn.close()

                    except Exception as e:
                        messagebox.showerror("错误", f"更新个人信息失败: {str(e)}")

                ttk.Button(form_frame, text="保存修改", command=save_changes).grid(row=7, column=0, columnspan=2, pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载编辑页面失败: {str(e)}")
        finally:
            if conn:
                conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = PatientAppointmentSystem(root)
    root.mainloop()