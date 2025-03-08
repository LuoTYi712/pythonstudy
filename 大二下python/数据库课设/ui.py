import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from tkinter import font
import datetime


class HospitalAppointmentSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("医院门诊预约系统")
        self.root.geometry("1000x600")
        self.root.minsize(1000, 600)

        # 数据库配置
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '123456',  # 您的MySQL密码
            'database': 'hospital_appointment',
            'charset': 'utf8mb4',
            'cursorclass': pymysql.cursors.DictCursor,
        }

        # 当前用户信息
        self.current_user_id = None
        self.current_username = None
        self.current_role = None

        # 创建登录界面
        self.create_login_ui()

    def create_login_ui(self):
        """创建登录界面"""
        # 清除现有界面
        for widget in self.root.winfo_children():
            widget.destroy()

        # 设置中文字体
        font_config = font.Font(family="SimHei", size=12)
        title_font = font.Font(family="SimHei", size=24, weight="bold")

        # 创建登录框架
        login_frame = ttk.Frame(self.root, padding="50")
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        # 标题
        ttk.Label(login_frame, text="医院门诊预约系统", font=title_font).grid(row=0, column=0, columnspan=2, pady=20)

        # 用户名
        ttk.Label(login_frame, text="用户名:", font=font_config).grid(row=1, column=0, sticky="e", pady=10)
        self.username_entry = ttk.Entry(login_frame, font=font_config, width=20)
        self.username_entry.grid(row=1, column=1, pady=10)

        # 密码
        ttk.Label(login_frame, text="密码:", font=font_config).grid(row=2, column=0, sticky="e", pady=10)
        self.password_entry = ttk.Entry(login_frame, show="*", font=font_config, width=20)
        self.password_entry.grid(row=2, column=1, pady=10)

        # 登录按钮
        ttk.Button(login_frame, text="登录", command=self.login, style='Accent.TButton').grid(row=3, column=0,
                                                                                              columnspan=2, pady=20)

        # 设置样式
        style = ttk.Style()
        style.configure('Accent.TButton', font=('SimHei', 12))

        # 聚焦到用户名输入框
        self.username_entry.focus()

    def login(self):
        """处理登录逻辑"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("错误", "用户名和密码不能为空")
            return

        try:
            # 连接数据库（使用优化后的配置）
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询用户信息（注意：你的数据库中密码使用SHA2(256)加密）
                sql = "SELECT user_id, username, role, password_hash FROM Users WHERE username = %s"
                cursor.execute(sql, (username,))
                user = cursor.fetchone()

                if user:
                    # 计算输入密码的哈希值（使用SHA256，与数据库一致）
                    import hashlib
                    input_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()

                    # 比较哈希值
                    if input_hash == user['password_hash']:
                        self.current_user_id = user['user_id']
                        self.current_username = user['username']
                        self.current_role = user['role']

                        # 登录成功，显示主界面
                        conn.close()
                        self.create_main_ui()
                    else:
                        messagebox.showerror("错误", "密码不正确")
                else:
                    messagebox.showerror("错误", "用户不存在")

        except pymysql.Error as e:
            # 捕获具体的数据库错误
            error_code = e.args[0]
            error_msg = e.args[1]
            if error_code == 1045:  # 访问被拒绝（用户名/密码错误）
                messagebox.showerror("认证失败", "用户名或密码错误，请检查后重试")
            elif error_code == 1049:  # 数据库不存在
                messagebox.showerror("数据库错误", "找不到指定数据库，请确认已创建hospital_appointment")
            elif error_code == 2003:  # 无法连接到MySQL服务器
                messagebox.showerror("连接失败", "无法连接到MySQL服务器，请确认MySQL已启动")
            else:
                messagebox.showerror("数据库错误", f"连接失败: {error_msg}")
        except Exception as e:
            messagebox.showerror("系统错误", f"登录过程中发生异常: {str(e)}")

    def create_main_ui(self):
        """创建主界面"""
        # 清除现有界面
        for widget in self.root.winfo_children():
            widget.destroy()

        # 创建顶部栏
        self.create_top_bar()

        # 创建侧边栏
        self.create_sidebar()

        # 创建主内容区
        self.create_main_frame()

        # 根据用户角色显示不同的初始内容
        if self.current_role == 'admin':
            self.show_admin_dashboard()
        elif self.current_role == 'doctor':
            self.show_doctor_dashboard()
        elif self.current_role == 'patient':
            self.show_patient_dashboard()

    def create_top_bar(self):
        """创建顶部栏"""
        top_bar = ttk.Frame(self.root, height=50)
        top_bar.pack(fill="x")

        # 左侧标题
        ttk.Label(top_bar, text="医院门诊预约系统", font=("SimHei", 16, "bold")).pack(side="left", padx=20, pady=10)

        # 右侧用户信息和退出按钮
        user_info_frame = ttk.Frame(top_bar)
        user_info_frame.pack(side="right", padx=20, pady=10)

        ttk.Label(user_info_frame, text=f"欢迎，{self.current_username} ({self.current_role})",
                  font=("SimHei", 10)).pack(side="left", padx=10)
        ttk.Button(user_info_frame, text="退出", command=self.logout).pack(side="left")

    def create_sidebar(self):
        """创建侧边栏导航"""
        self.sidebar = ttk.Frame(self.root, width=200)
        self.sidebar.pack(side="left", fill="y")

        # 根据用户角色显示不同的导航项
        if self.current_role == 'admin':
            self.create_admin_sidebar()
        elif self.current_role == 'doctor':
            self.create_doctor_sidebar()
        elif self.current_role == 'patient':
            self.create_patient_sidebar()

    def create_admin_sidebar(self):
        """创建管理员侧边栏"""
        sidebar_items = [
            "系统概览",
            "科室管理",
            "医生管理",
            "患者管理",
            "排班管理",
            "预约统计"
        ]

        for item in sidebar_items:
            ttk.Button(self.sidebar, text=item, width=20, command=lambda x=item: self.navigate(x)).pack(pady=10)

    def create_doctor_sidebar(self):
        """创建医生侧边栏"""
        sidebar_items = {
            "医生概览": self.show_doctor_dashboard,
            "排班管理": self.show_schedule_management,
            "查看预约": self.show_doctor_appointments,
            "创建病历": self.show_create_medical_record,
            "查看病历": self.show_medical_records
        }

        for text, command in sidebar_items.items():
            ttk.Button(self.sidebar, text=text, width=20, command=command).pack(pady=10)

    def create_patient_sidebar(self):
        """创建患者侧边栏"""
        sidebar_items = [
            "患者概览",
            "预约挂号",
            "我的预约",
            "我的病历",
            "个人信息"
        ]

        for item in sidebar_items:
            ttk.Button(self.sidebar, text=item, width=20, command=lambda x=item: self.navigate(x)).pack(pady=10)

    def create_main_frame(self):
        """创建主内容区"""
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(side="right", fill="both", expand=True)

    def navigate(self, page):
        """导航到不同页面"""
        if self.current_role == 'admin':
            if page == "系统概览":
                self.show_admin_dashboard()
            elif page == "科室管理":
                self.show_department_management()
            elif page == "医生管理":
                self.show_doctor_management()
            elif page == "患者管理":
                self.show_patient_management()
            elif page == "排班管理":
                self.show_schedule_management()
            elif page == "预约统计":
                self.show_appointment_statistics()

        elif self.current_role == 'patient':
            if page == "患者概览":
                self.show_patient_dashboard()
            elif page == "预约挂号":
                self.show_make_appointment()
            elif page == "我的预约":
                self.show_patient_appointments()
            elif page == "我的病历":
                self.show_patient_medical_records()
            elif page == "个人信息":
                self.show_patient_info()

    def logout(self):
        """退出登录"""
        self.current_user_id = None
        self.current_username = None
        self.current_role = None
        self.create_login_ui()

    # ===== 管理员界面方法 =====
    def show_admin_dashboard(self):
        """显示管理员仪表盘"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="管理员仪表盘", font=("SimHei", 16, "bold")).pack(pady=20)

        # 添加一些统计信息
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取医生数量
                cursor.execute("SELECT COUNT(*) as count FROM Doctors")
                doctors = cursor.fetchone()['count']

                # 获取患者数量
                cursor.execute("SELECT COUNT(*) as count FROM Patients")
                patients = cursor.fetchone()['count']

                # 获取今日预约数量
                today = datetime.date.today()
                cursor.execute(
                    "SELECT COUNT(*) as count FROM Appointments WHERE appointment_time >= %s AND appointment_time < %s AND status != 'cancelled'",
                    (today, today + datetime.timedelta(days=1)))
                today_appointments = cursor.fetchone()['count']

                # 获取科室数量
                cursor.execute("SELECT COUNT(*) as count FROM Departments")
                departments = cursor.fetchone()['count']

            conn.close()

            # 显示统计卡片
            stats_frame = ttk.Frame(self.main_frame)
            stats_frame.pack(fill="x", padx=20, pady=20)

            self.create_stat_card(stats_frame, "医生数量", doctors, "#4CAF50")
            self.create_stat_card(stats_frame, "患者数量", patients, "#2196F3")
            self.create_stat_card(stats_frame, "今日预约", today_appointments, "#FFC107")
            self.create_stat_card(stats_frame, "科室数量", departments, "#9C27B0")

        except Exception as e:
            messagebox.showerror("错误", f"获取统计信息失败: {str(e)}")

    def create_stat_card(self, parent, title, value, color):
        """创建统计卡片"""
        card = ttk.Frame(parent, padding=10, relief="solid", borderwidth=1)
        card.pack(side="left", fill="both", expand=True, padx=10)

        ttk.Label(card, text=title, font=("SimHei", 12)).pack(anchor="w")
        ttk.Label(card, text=str(value), font=("SimHei", 24, "bold")).pack(anchor="e")

    def show_department_management(self):
        """显示科室管理界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="科室管理", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM Departments")
                departments = cursor.fetchall()

            conn.close()

            if departments:
                columns = ("科室ID", "科室名称", "描述", "上级科室ID", "创建时间")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    tree.column(col, width=150, anchor="center")

                for department in departments:
                    tree.insert("", "end", values=(
                        department['department_id'],
                        department['department_name'],
                        department['description'],
                        department['parent_department_id'],
                        department['create_time']
                    ))

                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无科室信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载科室信息失败: {str(e)}")

    def show_doctor_management(self):
        """显示医生管理界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="医生管理", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT d.*, u.name, dept.department_name
                FROM Doctors d
                JOIN Users u ON d.doctor_id = u.user_id
                JOIN Departments dept ON d.department_id = dept.department_id
                """
                cursor.execute(sql)
                doctors = cursor.fetchall()

            conn.close()

            if doctors:
                columns = ("医生ID", "姓名", "科室", "职称", "介绍", "教育背景", "专业领域", "咨询费用", "是否接收患者", "创建时间")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    if col in ["介绍", "教育背景", "专业领域"]:
                        tree.column(col, width=200, anchor="center")
                    else:
                        tree.column(col, width=120, anchor="center")

                for doctor in doctors:
                    tree.insert("", "end", values=(
                        doctor['doctor_id'],
                        doctor['name'],
                        doctor['department_name'],
                        doctor['title'],
                        doctor['introduction'],
                        doctor['education'],
                        doctor['expertise'],
                        doctor['consultation_fee'],
                        doctor['is_accepting_patients'],
                        doctor['create_time']
                    ))

                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无医生信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载医生信息失败: {str(e)}")

    def show_patient_management(self):
        """显示患者管理界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="患者管理", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT p.*, u.name
                FROM Patients p
                JOIN Users u ON p.patient_id = u.user_id
                """
                cursor.execute(sql)
                patients = cursor.fetchall()

            conn.close()

            if patients:
                columns = ("患者ID", "姓名", "病史", "过敏史", "保险信息", "紧急联系人姓名", "紧急联系人电话", "创建时间")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    if col in ["病史", "过敏史", "保险信息"]:
                        tree.column(col, width=200, anchor="center")
                    else:
                        tree.column(col, width=120, anchor="center")

                for patient in patients:
                    tree.insert("", "end", values=(
                        patient['patient_id'],
                        patient['name'],
                        patient['medical_history'],
                        patient['allergies'],
                        patient['insurance_info'],
                        patient['emergency_contact_name'],
                        patient['emergency_contact_phone'],
                        patient['create_time']
                    ))

                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无患者信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载患者信息失败: {str(e)}")

    def show_schedule_management(self):
        """显示排班管理界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="排班管理", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取医生列表
                cursor.execute("SELECT doctor_id, u.name FROM Doctors d JOIN Users u ON d.doctor_id = u.user_id")
                doctors = cursor.fetchall()

                # 获取科室列表
                cursor.execute("SELECT department_id, department_name FROM Departments")
                departments = cursor.fetchall()

            conn.close()

            # 创建排班表单
            form_frame = ttk.Frame(self.main_frame)
            form_frame.pack(fill="x", padx=20, pady=10)

            ttk.Label(form_frame, text="医生:").grid(row=0, column=0, padx=5, pady=5)
            doctor_combo = ttk.Combobox(form_frame, values=[f"{d['doctor_id']} - {d['name']}" for d in doctors])
            doctor_combo.grid(row=0, column=1, padx=5, pady=5)

            ttk.Label(form_frame, text="科室:").grid(row=0, column=2, padx=5, pady=5)
            department_combo = ttk.Combobox(form_frame,
                                            values=[f"{d['department_id']} - {d['department_name']}" for d in
                                                    departments])
            department_combo.grid(row=0, column=3, padx=5, pady=5)

            ttk.Label(form_frame, text="日期:").grid(row=0, column=4, padx=5, pady=5)
            date_entry = ttk.Entry(form_frame)
            date_entry.grid(row=0, column=5, padx=5, pady=5)
            date_entry.insert(0, datetime.date.today().strftime("%Y-%m-%d"))

            ttk.Label(form_frame, text="开始时间:").grid(row=1, column=0, padx=5, pady=5)
            start_time_entry = ttk.Entry(form_frame)
            start_time_entry.grid(row=1, column=1, padx=5, pady=5)
            start_time_entry.insert(0, "09:00:00")

            ttk.Label(form_frame, text="结束时间:").grid(row=1, column=2, padx=5, pady=5)
            end_time_entry = ttk.Entry(form_frame)
            end_time_entry.grid(row=1, column=3, padx=5, pady=5)
            end_time_entry.insert(0, "17:00:00")

            ttk.Label(form_frame, text="总号源:").grid(row=1, column=4, padx=5, pady=5)
            slots_entry = ttk.Entry(form_frame)
            slots_entry.grid(row=1, column=5, padx=5, pady=5)
            slots_entry.insert(0, "16")

            ttk.Button(form_frame, text="添加排班", command=lambda: self.add_schedule(
                doctor_combo.get().split(' - ')[0],
                department_combo.get().split(' - ')[0],
                date_entry.get(),
                start_time_entry.get(),
                end_time_entry.get(),
                slots_entry.get()
            )).grid(row=1, column=6, padx=5, pady=5)

            # 显示现有排班
            self.load_schedules()

        except Exception as e:
            messagebox.showerror("错误", f"加载排班信息失败: {str(e)}")

    def add_schedule(self, doctor_id, department_id, date, start_time, end_time, total_slots):
        """添加排班"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 插入排班
                sql = """
                INSERT INTO Schedules (doctor_id, department_id, schedule_date, start_time, end_time, available_slots, total_slots)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (doctor_id, department_id, date, start_time, end_time, total_slots, total_slots))
                conn.commit()

            conn.close()
            messagebox.showinfo("成功", "排班添加成功")
            self.load_schedules()

        except Exception as e:
            messagebox.showerror("错误", f"添加排班失败: {str(e)}")

    def load_schedules(self):
        """加载并显示排班信息"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取排班信息
                sql = """
                SELECT s.*, u.name AS doctor_name, d.department_name
                FROM Schedules s
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                ORDER BY s.schedule_date DESC, s.start_time
                """
                cursor.execute(sql)
                schedules = cursor.fetchall()

            conn.close()

            # 创建表格
            columns = ("排班ID", "医生", "科室", "日期", "开始时间", "结束时间", "总号源", "剩余号源", "状态")
            tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100, anchor="center")

            # 填充数据
            for schedule in schedules:
                tree.insert("", "end", values=(
                    schedule['schedule_id'],
                    schedule['doctor_name'],
                    schedule['department_name'],
                    schedule['schedule_date'],
                    schedule['start_time'],
                    schedule['end_time'],
                    schedule['total_slots'],
                    schedule['available_slots'],
                    schedule['status']
                ))

            tree.pack(fill="both", expand=True, padx=20, pady=10)

        except Exception as e:
            messagebox.showerror("错误", f"加载排班信息失败: {str(e)}")

    def show_appointment_statistics(self):
        """显示预约统计界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="预约统计", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取总预约数
                cursor.execute("SELECT COUNT(*) as count FROM Appointments")
                total_appointments = cursor.fetchone()['count']

                # 获取已完成预约数
                cursor.execute("SELECT COUNT(*) as count FROM Appointments WHERE status = 'completed'")
                completed_appointments = cursor.fetchone()['count']

                # 获取取消预约数
                cursor.execute("SELECT COUNT(*) as count FROM Appointments WHERE status = 'cancelled'")
                cancelled_appointments = cursor.fetchone()['count']

                # 获取待确认预约数
                cursor.execute("SELECT COUNT(*) as count FROM Appointments WHERE status = 'pending'")
                pending_appointments = cursor.fetchone()['count']

            conn.close()

            # 显示统计卡片
            stats_frame = ttk.Frame(self.main_frame)
            stats_frame.pack(fill="x", padx=20, pady=20)

            self.create_stat_card(stats_frame, "总预约数", total_appointments, "#4CAF50")
            self.create_stat_card(stats_frame, "已完成预约数", completed_appointments, "#2196F3")
            self.create_stat_card(stats_frame, "取消预约数", cancelled_appointments, "#FFC107")
            self.create_stat_card(stats_frame, "待确认预约数", pending_appointments, "#9C27B0")

        except Exception as e:
            messagebox.showerror("错误", f"获取预约统计信息失败: {str(e)}")

    # ===== 医生界面方法 =====
    def show_doctor_dashboard(self):
        """显示医生仪表盘"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="医生工作台", font=("SimHei", 16, "bold")).pack(pady=20)

        # 显示今日预约
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取今日日期
                today = datetime.date.today()

                # 获取医生今日预约
                sql = """
                SELECT a.*, p.name AS patient_name, p.gender, p.birth_date
                FROM Appointments a
                JOIN Patients p ON a.patient_id = p.patient_id
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                WHERE s.doctor_id = %s
                AND DATE(a.appointment_time) = %s
                AND a.status IN ('pending', 'confirmed')
                ORDER BY a.appointment_time
                """
                cursor.execute(sql, (self.current_user_id, today))
                appointments = cursor.fetchall()

            conn.close()

            if appointments:
                ttk.Label(self.main_frame, text="今日预约", font=("SimHei", 14, "bold")).pack(pady=10)

                # 创建表格
                columns = ("预约ID", "患者姓名", "性别", "年龄", "预约时间", "状态")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    tree.column(col, width=120, anchor="center")

                # 填充数据
                for app in appointments:
                    # 计算年龄
                    birth_date = app['birth_date']
                    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

                    tree.insert("", "end", values=(
                        app['appointment_id'],
                        app['patient_name'],
                        "男" if app['gender'] == 'M' else "女",
                        age,
                        app['appointment_time'].strftime("%H:%M"),
                        app['status']
                    ))

                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="今日无预约", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"获取今日预约失败: {str(e)}")

    def show_doctor_appointments(self):
        """显示医生预约界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="我的预约", font=("SimHei", 16, "bold")).pack(pady=20)

        # 日期选择框
        date_frame = ttk.Frame(self.main_frame)
        date_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(date_frame, text="选择日期:").pack(side="left", padx=5)
        date_entry = ttk.Entry(date_frame)
        date_entry.pack(side="left", padx=5)
        date_entry.insert(0, datetime.date.today().strftime("%Y-%m-%d"))

        ttk.Button(date_frame, text="查询", command=lambda: self.load_doctor_appointments(date_entry.get())).pack(
            side="left", padx=5)

        # 初始加载今日预约
        self.load_doctor_appointments(date_entry.get())

    def load_doctor_appointments(self, date):
        """加载并显示医生的预约信息"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取医生预约信息
                sql = """
                SELECT a.*, p.name AS patient_name, p.gender, p.birth_date
                FROM Appointments a
                JOIN Patients p ON a.patient_id = p.patient_id
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                WHERE s.doctor_id = %s
                AND DATE(a.appointment_time) = %s
                ORDER BY a.appointment_time
                """
                cursor.execute(sql, (self.current_user_id, date))
                appointments = cursor.fetchall()

            conn.close()

            # 清除现有表格
            for widget in self.main_frame.winfo_children():
                if isinstance(widget, ttk.Treeview):
                    widget.destroy()

            if appointments:
                # 创建表格
                columns = ("预约ID", "患者姓名", "性别", "年龄", "预约时间", "状态", "操作")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    if col == "操作":
                        tree.column(col, width=120, anchor="center")
                    else:
                        tree.column(col, width=100, anchor="center")

                # 填充数据
                for app in appointments:
                    # 计算年龄
                    birth_date = app['birth_date']
                    today = datetime.date.today()
                    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

                    # 创建操作按钮
                    if app['status'] == 'completed':
                        buttons = "已完成"
                    elif app['status'] == 'cancelled':
                        buttons = "已取消"
                    else:
                        buttons = f"完成(<a href='complete_{app['appointment_id']}'>完成</a>)"

                    tree.insert("", "end", values=(
                        app['appointment_id'],
                        app['patient_name'],
                        "男" if app['gender'] == 'M' else "女",
                        age,
                        app['appointment_time'].strftime("%H:%M"),
                        app['status'],
                        buttons
                    ))

                # 绑定操作按钮事件
                tree.bind("<Button-1>", self.on_tree_click)

                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="该日无预约", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"获取预约信息失败: {str(e)}")

    def on_tree_click(self, event):
        """处理表格中的按钮点击事件"""
        tree = event.widget
        region = tree.identify_region(event.x, event.y)

        if region == "cell":
            item = tree.identify_row(event.y)
            col = tree.identify_column(event.x)

            if col == "#7":  # 操作列
                value = tree.item(item, "values")[6]

                if "complete_" in value:
                    appointment_id = value.split("_")[1].replace("'>完成</a>", "")
                    self.complete_appointment(appointment_id)

    def complete_appointment(self, appointment_id):
        """完成预约并创建病历"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 更新预约状态
                sql = "UPDATE Appointments SET status = 'completed' WHERE appointment_id = %s"
                cursor.execute(sql, (appointment_id,))

                # 获取预约信息
                sql = """
                SELECT a.*, s.doctor_id, p.patient_id
                FROM Appointments a
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                JOIN Patients p ON a.patient_id = p.patient_id
                WHERE a.appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))
                appointment = cursor.fetchone()

                # 创建病历
                sql = """
                INSERT INTO MedicalRecords (patient_id, doctor_id, appointment_id)
                VALUES (%s, %s, %s)
                """
                cursor.execute(sql, (appointment['patient_id'], appointment['doctor_id'], appointment_id))

                conn.commit()

            conn.close()
            messagebox.showinfo("成功", "预约已完成，病历已创建")
            self.load_doctor_appointments(datetime.date.today().strftime("%Y-%m-%d"))

        except Exception as e:
            messagebox.showerror("错误", f"完成预约失败: {str(e)}")

    def show_create_medical_record(self):
        """显示创建病历界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="创建病历", font=("SimHei", 16, "bold")).pack(pady=20)

        # 患者选择
        patient_frame = ttk.Frame(self.main_frame)
        patient_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(patient_frame, text="选择患者:").pack(side="left", padx=5)
        patient_combo = ttk.Combobox(patient_frame)
        patient_combo.pack(side="left", padx=5)

        # 加载患者列表
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = "SELECT patient_id, u.name FROM Patients p JOIN Users u ON p.patient_id = u.user_id"
                cursor.execute(sql)
                patients = cursor.fetchall()

            conn.close()

            patient_combo['values'] = [f"{p['patient_id']} - {p['name']}" for p in patients]

        except Exception as e:
            messagebox.showerror("错误", f"加载患者列表失败: {str(e)}")

        # 病历表单
        form_frame = ttk.Frame(self.main_frame)
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ttk.Label(form_frame, text="症状:").grid(row=0, column=0, sticky="nw", padx=5, pady=5)
        symptoms_text = tk.Text(form_frame, height=3, width=60)
        symptoms_text.grid(row=0, column=1, sticky="nw", padx=5, pady=5)

        ttk.Label(form_frame, text="诊断结果:").grid(row=1, column=0, sticky="nw", padx=5, pady=5)
        diagnosis_text = tk.Text(form_frame, height=3, width=60)
        diagnosis_text.grid(row=1, column=1, sticky="nw", padx=5, pady=5)

        ttk.Label(form_frame, text="治疗方案:").grid(row=2, column=0, sticky="nw", padx=5, pady=5)
        treatment_text = tk.Text(form_frame, height=5, width=60)
        treatment_text.grid(row=2, column=1, sticky="nw", padx=5, pady=5)

        ttk.Label(form_frame, text="处方:").grid(row=3, column=0, sticky="nw", padx=5, pady=5)
        prescription_text = tk.Text(form_frame, height=5, width=60)
        prescription_text.grid(row=3, column=1, sticky="nw", padx=5, pady=5)

        ttk.Button(form_frame, text="保存病历", command=lambda: self.save_medical_record(
            patient_combo.get().split(' - ')[0],
            symptoms_text.get("1.0", tk.END).strip(),
            diagnosis_text.get("1.0", tk.END).strip(),
            treatment_text.get("1.0", tk.END).strip(),
            prescription_text.get("1.0", tk.END).strip()
        )).grid(row=4, column=0, columnspan=2, pady=20)

    def save_medical_record(self, patient_id, symptoms, diagnosis, treatment, prescription):
        """保存病历"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                INSERT INTO MedicalRecords (patient_id, doctor_id, symptoms, diagnosis, treatment, prescription)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (patient_id, self.current_user_id, symptoms, diagnosis, treatment, prescription))
                conn.commit()

            conn.close()
            messagebox.showinfo("成功", "病历保存成功")
            self.show_medical_records()

        except Exception as e:
            messagebox.showerror("错误", f"保存病历失败: {str(e)}")

    def show_medical_records(self):
        """显示医生查看病历界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="查看病历", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT mr.*, p.name AS patient_name
                FROM MedicalRecords mr
                JOIN Patients p ON mr.patient_id = p.patient_id
                WHERE mr.doctor_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                medical_records = cursor.fetchall()

            conn.close()

            if medical_records:
                columns = ("病历ID", "患者姓名", "症状", "诊断结果", "治疗方案", "处方", "操作")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    if col in ["症状", "诊断结果", "治疗方案", "处方"]:
                        tree.column(col, width=200, anchor="center")
                    elif col == "操作":
                        tree.column(col, width=120, anchor="center")
                    else:
                        tree.column(col, width=100, anchor="center")

                for record in medical_records:
                    tree.insert("", "end", values=(
                        record['record_id'],
                        record['patient_name'],
                        record['symptoms'],
                        record['diagnosis'],
                        record['treatment'],
                        record['prescription'],
                        f"查看(<a href='view_{record['record_id']}'>查看</a>)"
                    ))

                tree.bind("<Button-1>", self.on_medical_record_tree_click)
                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无病历信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"获取病历信息失败: {str(e)}")

    def on_medical_record_tree_click(self, event):
        """处理病历表格中的按钮点击事件"""
        tree = event.widget
        region = tree.identify_region(event.x, event.y)

        if region == "cell":
            item = tree.identify_row(event.y)
            col = tree.identify_column(event.x)

            if col == "#7":  # 操作列
                value = tree.item(item, "values")[6]

                if "view_" in value:
                    record_id = value.split("_")[1].replace("'>查看</a>", "")
                    self.view_medical_record(record_id)

    def view_medical_record(self, record_id):
        """查看病历详情"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = "SELECT * FROM MedicalRecords WHERE record_id = %s"
                cursor.execute(sql, (record_id,))
                record = cursor.fetchone()

            conn.close()

            if record:
                details_window = tk.Toplevel(self.root)
                details_window.title("病历详情")

                ttk.Label(details_window, text=f"病历ID: {record['record_id']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"患者ID: {record['patient_id']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"医生ID: {record['doctor_id']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"症状: {record['symptoms']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"诊断结果: {record['diagnosis']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"治疗方案: {record['treatment']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"处方: {record['prescription']}", font=("SimHei", 12)).pack(pady=10)
            else:
                messagebox.showerror("错误", "未找到该病历信息")

        except Exception as e:
            messagebox.showerror("错误", f"查看病历详情失败: {str(e)}")

    # ===== 患者界面方法 =====
    def show_patient_dashboard(self):
        """显示患者仪表盘"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="患者概览", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取患者基本信息
                sql = "SELECT p.*, u.name FROM Patients p JOIN Users u ON p.patient_id = u.user_id WHERE p.patient_id = %s"
                cursor.execute(sql, (self.current_user_id,))
                patient = cursor.fetchone()

                # 获取患者预约信息
                sql = "SELECT a.*, s.doctor_id, u.name AS doctor_name FROM Appointments a JOIN Schedules s ON a.schedule_id = s.schedule_id JOIN Users u ON s.doctor_id = u.user_id WHERE a.patient_id = %s ORDER BY a.appointment_time DESC"
                cursor.execute(sql, (self.current_user_id,))
                appointments = cursor.fetchall()

            conn.close()

            if patient:
                info_frame = ttk.Frame(self.main_frame)
                info_frame.pack(fill="x", padx=20, pady=10)

                ttk.Label(info_frame, text=f"姓名: {patient['name']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"病史: {patient['medical_history']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"过敏史: {patient['allergies']}", font=("SimHei", 12)).pack(side="left", padx=10)

            if appointments:
                ttk.Label(self.main_frame, text="最近预约", font=("SimHei", 14, "bold")).pack(pady=10)

                columns = ("预约ID", "医生姓名", "预约时间", "状态")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    tree.column(col, width=150, anchor="center")

                for app in appointments:
                    tree.insert("", "end", values=(
                        app['appointment_id'],
                        app['doctor_name'],
                        app['appointment_time'].strftime("%Y-%m-%d %H:%M"),
                        app['status']
                    ))

                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无预约信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"患者概览信息加载失败: {str(e)}")

    def show_make_appointment(self):
        """显示患者预约挂号界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="预约挂号", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取科室列表
                cursor.execute("SELECT department_id, department_name FROM Departments")
                departments = cursor.fetchall()

                # 获取可预约的排班信息
                sql = """
                SELECT s.*, u.name AS doctor_name, d.department_name
                FROM Schedules s
                JOIN Doctors doc ON s.doctor_id = doc.doctor_id
                JOIN Users u ON doc.doctor_id = u.user_id
                JOIN Departments d ON s.department_id = d.department_id
                WHERE s.available_slots > 0 AND s.schedule_date >= CURDATE()
                ORDER BY s.schedule_date, s.start_time
                """
                cursor.execute(sql)
                schedules = cursor.fetchall()

            conn.close()

            # 科室选择
            department_frame = ttk.Frame(self.main_frame)
            department_frame.pack(fill="x", padx=20, pady=10)

            ttk.Label(department_frame, text="选择科室:").pack(side="left", padx=5)
            department_combo = ttk.Combobox(department_frame, values=[f"{d['department_id']} - {d['department_name']}" for d in departments])
            department_combo.pack(side="left", padx=5)

            # 排班选择
            schedule_frame = ttk.Frame(self.main_frame)
            schedule_frame.pack(fill="x", padx=20, pady=10)

            ttk.Label(schedule_frame, text="选择排班:").pack(side="left", padx=5)
            schedule_combo = ttk.Combobox(schedule_frame, values=[f"{s['schedule_id']} - {s['doctor_name']} - {s['schedule_date']} {s['start_time']}" for s in schedules])
            schedule_combo.pack(side="left", padx=5)

            ttk.Button(schedule_frame, text="预约", command=lambda: self.make_appointment(
                department_combo.get().split(' - ')[0],
                schedule_combo.get().split(' - ')[0]
            )).pack(side="left", padx=5)

        except Exception as e:
            messagebox.showerror("错误", f"加载预约信息失败: {str(e)}")

    def make_appointment(self, department_id, schedule_id):
        """患者进行预约挂号"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 检查排班是否还有剩余号源
                sql = "SELECT available_slots FROM Schedules WHERE schedule_id = %s"
                cursor.execute(sql, (schedule_id,))
                schedule = cursor.fetchone()

                if schedule and schedule['available_slots'] > 0:
                    # 插入预约记录
                    sql = "INSERT INTO Appointments (patient_id, schedule_id, status) VALUES (%s, %s, 'pending')"
                    cursor.execute(sql, (self.current_user_id, schedule_id))

                    # 更新排班剩余号源
                    sql = "UPDATE Schedules SET available_slots = available_slots - 1 WHERE schedule_id = %s"
                    cursor.execute(sql, (schedule_id,))

                    conn.commit()
                    messagebox.showinfo("成功", "预约挂号成功")
                    self.show_patient_appointments()
                else:
                    messagebox.showerror("错误", "该排班已无剩余号源，无法预约")

            conn.close()

        except Exception as e:
            messagebox.showerror("错误", f"预约挂号失败: {str(e)}")

    def show_patient_appointments(self):
        """显示患者我的预约界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="我的预约", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT a.*, s.doctor_id, u.name AS doctor_name
                FROM Appointments a
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                JOIN Users u ON s.doctor_id = u.user_id
                WHERE a.patient_id = %s
                ORDER BY a.appointment_time DESC
                """
                cursor.execute(sql, (self.current_user_id,))
                appointments = cursor.fetchall()

            conn.close()

            if appointments:
                columns = ("预约ID", "医生姓名", "预约时间", "状态", "操作")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    if col == "操作":
                        tree.column(col, width=120, anchor="center")
                    else:
                        tree.column(col, width=150, anchor="center")

                for app in appointments:
                    if app['status'] in ['completed', 'cancelled']:
                        buttons = app['status']
                    else:
                        buttons = f"取消(<a href='cancel_{app['appointment_id']}'>取消</a>)"

                    tree.insert("", "end", values=(
                        app['appointment_id'],
                        app['doctor_name'],
                        app['appointment_time'].strftime("%Y-%m-%d %H:%M"),
                        app['status'],
                        buttons
                    ))

                tree.bind("<Button-1>", self.on_patient_appointment_tree_click)
                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无预约信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载我的预约信息失败: {str(e)}")

    def on_patient_appointment_tree_click(self, event):
        """处理患者预约表格中的按钮点击事件"""
        tree = event.widget
        region = tree.identify_region(event.x, event.y)

        if region == "cell":
            item = tree.identify_row(event.y)
            col = tree.identify_column(event.x)

            if col == "#5":  # 操作列
                value = tree.item(item, "values")[4]

                if "cancel_" in value:
                    appointment_id = value.split("_")[1].replace("'>取消</a>", "")
                    self.cancel_appointment(appointment_id)

    def cancel_appointment(self, appointment_id):
        """患者取消预约"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取预约对应的排班ID
                sql = "SELECT schedule_id FROM Appointments WHERE appointment_id = %s"
                cursor.execute(sql, (appointment_id,))
                appointment = cursor.fetchone()

                if appointment:
                    schedule_id = appointment['schedule_id']

                    # 更新预约状态为已取消
                    sql = "UPDATE Appointments SET status = 'cancelled' WHERE appointment_id = %s"
                    cursor.execute(sql, (appointment_id,))

                    # 更新排班剩余号源
                    sql = "UPDATE Schedules SET available_slots = available_slots + 1 WHERE schedule_id = %s"
                    cursor.execute(sql, (schedule_id,))

                    conn.commit()
                    messagebox.showinfo("成功", "预约已取消")
                    self.show_patient_appointments()
                else:
                    messagebox.showerror("错误", "未找到该预约信息")

            conn.close()

        except Exception as e:
            messagebox.showerror("错误", f"取消预约失败: {str(e)}")

    def show_patient_medical_records(self):
        """显示患者我的病历界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="我的病历", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = """
                SELECT mr.*, u.name AS doctor_name
                FROM MedicalRecords mr
                JOIN Users u ON mr.doctor_id = u.user_id
                WHERE mr.patient_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                medical_records = cursor.fetchall()

            conn.close()

            if medical_records:
                columns = ("病历ID", "医生姓名", "症状", "诊断结果", "治疗方案", "处方", "操作")
                tree = ttk.Treeview(self.main_frame, columns=columns, show="headings")

                for col in columns:
                    tree.heading(col, text=col)
                    if col in ["症状", "诊断结果", "治疗方案", "处方"]:
                        tree.column(col, width=200, anchor="center")
                    elif col == "操作":
                        tree.column(col, width=120, anchor="center")
                    else:
                        tree.column(col, width=100, anchor="center")

                for record in medical_records:
                    tree.insert("", "end", values=(
                        record['record_id'],
                        record['doctor_name'],
                        record['symptoms'],
                        record['diagnosis'],
                        record['treatment'],
                        record['prescription'],
                        f"查看(<a href='view_{record['record_id']}'>查看</a>)"
                    ))

                tree.bind("<Button-1>", self.on_patient_medical_record_tree_click)
                tree.pack(fill="both", expand=True, padx=20, pady=10)
            else:
                ttk.Label(self.main_frame, text="暂无病历信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载我的病历信息失败: {str(e)}")

    def on_patient_medical_record_tree_click(self, event):
        """处理患者病历表格中的按钮点击事件"""
        tree = event.widget
        region = tree.identify_region(event.x, event.y)

        if region == "cell":
            item = tree.identify_row(event.y)
            col = tree.identify_column(event.x)

            if col == "#7":  # 操作列
                value = tree.item(item, "values")[6]

                if "view_" in value:
                    record_id = value.split("_")[1].replace("'>查看</a>", "")
                    self.view_patient_medical_record(record_id)

    def view_patient_medical_record(self, record_id):
        """患者查看病历详情"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = "SELECT * FROM MedicalRecords WHERE record_id = %s"
                cursor.execute(sql, (record_id,))
                record = cursor.fetchone()

            conn.close()

            if record:
                details_window = tk.Toplevel(self.root)
                details_window.title("病历详情")

                ttk.Label(details_window, text=f"病历ID: {record['record_id']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"医生ID: {record['doctor_id']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"症状: {record['symptoms']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"诊断结果: {record['diagnosis']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"治疗方案: {record['treatment']}", font=("SimHei", 12)).pack(pady=10)
                ttk.Label(details_window, text=f"处方: {record['prescription']}", font=("SimHei", 12)).pack(pady=10)
            else:
                messagebox.showerror("错误", "未找到该病历信息")

        except Exception as e:
            messagebox.showerror("错误", f"查看病历详情失败: {str(e)}")

    def show_patient_info(self):
        """显示患者个人信息界面"""
        self.clear_main_frame()
        ttk.Label(self.main_frame, text="个人信息", font=("SimHei", 16, "bold")).pack(pady=20)

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                sql = "SELECT p.*, u.name FROM Patients p JOIN Users u ON p.patient_id = u.user_id WHERE p.patient_id = %s"
                cursor.execute(sql, (self.current_user_id,))
                patient = cursor.fetchone()

            conn.close()

            if patient:
                info_frame = ttk.Frame(self.main_frame)
                info_frame.pack(fill="x", padx=20, pady=10)

                ttk.Label(info_frame, text=f"姓名: {patient['name']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"病史: {patient['medical_history']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"过敏史: {patient['allergies']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"保险信息: {patient['insurance_info']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"紧急联系人姓名: {patient['emergency_contact_name']}", font=("SimHei", 12)).pack(side="left", padx=10)
                ttk.Label(info_frame, text=f"紧急联系人电话: {patient['emergency_contact_phone']}", font=("SimHei", 12)).pack(side="left", padx=10)
            else:
                ttk.Label(self.main_frame, text="未找到个人信息", font=("SimHei", 12)).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"加载个人信息失败: {str(e)}")

    def clear_main_frame(self):
        """清除主内容区的所有控件"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalAppointmentSystem(root)
    root.mainloop()
