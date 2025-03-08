import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import pymysql
from datetime import datetime, timedelta


class DoctorAppointmentSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("医院门诊预约系统 - 医生端")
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
        title_label = ttk.Label(self.main_frame, text="医生登录", font=("SimHei", 24, "bold"))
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

    def login(self):
        """处理登录逻辑"""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("错误", "请输入用户名和密码")
            return

        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询用户
                sql = "SELECT user_id, password_hash, role FROM Users WHERE username = %s"
                cursor.execute(sql, (username,))
                user = cursor.fetchone()

                if user:
                    # 使用SHA256哈希输入密码并与数据库比较
                    cursor.execute("SELECT SHA2(%s, 256) AS hashed_password", (password,))
                    hashed_password = cursor.fetchone()['hashed_password']

                    if user['password_hash'] == hashed_password:
                        if user['role'] == 'doctor':
                            self.current_user_id = user['user_id']
                            self.create_main_ui()
                        else:
                            messagebox.showerror("错误", "该账户不是医生账户")
                    else:
                        messagebox.showerror("错误", "用户名或密码错误")
                else:
                    messagebox.showerror("错误", "用户名或密码错误")

            conn.close()
        except Exception as e:
            messagebox.showerror("错误", f"数据库连接错误: {str(e)}")

    def create_main_ui(self):
        """创建主界面"""
        self.clear_main_frame()

        # 获取医生信息
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 查询医生信息
                sql = """
                SELECT u.name, d.title, dept.department_name 
                FROM Users u
                JOIN Doctors d ON u.user_id = d.doctor_id
                JOIN Departments dept ON d.department_id = dept.department_id
                WHERE u.user_id = %s
                """
                cursor.execute(sql, (self.current_user_id,))
                doctor = cursor.fetchone()

                if not doctor:
                    messagebox.showerror("错误", "无法获取医生信息")
                    self.create_login_ui()
                    return

                # 顶部信息栏
                top_frame = ttk.Frame(self.main_frame)
                top_frame.pack(fill=tk.X, padx=20, pady=10)

                # 欢迎信息
                welcome_label = ttk.Label(top_frame,
                                          text=f"欢迎，{doctor['name']} {doctor['title']} - {doctor['department_name']}",
                                          font=("SimHei", 14))
                welcome_label.pack(side=tk.LEFT, padx=10)

                # 退出按钮
                ttk.Button(top_frame, text="退出登录", command=self.logout).pack(side=tk.RIGHT, padx=10)

                # 菜单框架
                menu_frame = ttk.Frame(self.main_frame)
                menu_frame.pack(fill=tk.X, padx=20, pady=10)

                # 菜单按钮
                ttk.Button(menu_frame, text="今日预约", command=lambda: self.show_today_appointments()).pack(
                    side=tk.LEFT, padx=5)
                ttk.Button(menu_frame, text="我的排班", command=lambda: self.show_my_schedules()).pack(side=tk.LEFT,
                                                                                                       padx=5)
                ttk.Button(menu_frame, text="创建排班", command=lambda: self.create_schedule()).pack(side=tk.LEFT,
                                                                                                     padx=5)
                ttk.Button(menu_frame, text="个人信息", command=lambda: self.show_personal_info()).pack(side=tk.LEFT,
                                                                                                        padx=5)

                # 内容框架
                self.content_frame = ttk.Frame(self.main_frame)
                self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                # 默认显示今日预约
                self.show_today_appointments()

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

    def show_today_appointments(self):
        """显示今日预约"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="今日预约", font=("SimHei", 16, "bold")).pack(pady=10)

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # 创建表格
        columns = ("appointment_id", "patient_name", "appointment_time", "status", "操作")
        self.appointment_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        self.appointment_tree.heading("appointment_id", text="预约ID")
        self.appointment_tree.heading("patient_name", text="患者姓名")
        self.appointment_tree.heading("appointment_time", text="预约时间")
        self.appointment_tree.heading("status", text="状态")
        self.appointment_tree.heading("操作", text="操作")

        # 设置列宽
        self.appointment_tree.column("appointment_id", width=100)
        self.appointment_tree.column("patient_name", width=150)
        self.appointment_tree.column("appointment_time", width=200)
        self.appointment_tree.column("status", width=100)
        self.appointment_tree.column("操作", width=200)

        self.appointment_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.appointment_tree.yview)
        self.appointment_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 加载今日预约数据
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                today = datetime.now().strftime("%Y-%m-%d")
                sql = """
                SELECT a.appointment_id, u.name AS patient_name, a.appointment_time, a.status 
                FROM Appointments a
                JOIN Patients p ON a.patient_id = p.patient_id
                JOIN Users u ON p.patient_id = u.user_id
                JOIN Schedules s ON a.schedule_id = s.schedule_id
                WHERE s.doctor_id = %s AND DATE(a.appointment_time) = %s
                ORDER BY a.appointment_time ASC
                """
                cursor.execute(sql, (self.current_user_id, today))
                appointments = cursor.fetchall()

                for appointment in appointments:
                    # 确定操作按钮文本
                    if appointment['status'] == 'pending':
                        action = "确认预约"
                    elif appointment['status'] == 'confirmed':
                        action = "开始就诊"
                    elif appointment['status'] == 'completed':
                        action = "查看病历"
                    else:
                        action = "无操作"

                    self.appointment_tree.insert("", tk.END, values=(
                        appointment['appointment_id'],
                        appointment['patient_name'],
                        appointment['appointment_time'],
                        appointment['status'],
                        action
                    ))

            # 绑定双击事件
            self.appointment_tree.bind("<Double-1>", self.on_appointment_double_click)

        except Exception as e:
            messagebox.showerror("错误", f"加载今日预约失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def on_appointment_double_click(self, event):
        """处理预约双击事件"""
        item = self.appointment_tree.selection()[0]
        values = self.appointment_tree.item(item, "values")

        appointment_id = values[0]
        status = values[3]
        action = values[4]

        if action == "确认预约":
            self.confirm_appointment(appointment_id)
        elif action == "开始就诊":
            self.start_consultation(appointment_id)
        elif action == "查看病历":
            self.view_medical_record(appointment_id)

    def confirm_appointment(self, appointment_id):
        """确认预约"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 更新预约状态为confirmed
                sql = "UPDATE Appointments SET status = 'confirmed' WHERE appointment_id = %s AND status = 'pending'"
                cursor.execute(sql, (appointment_id,))
                conn.commit()

                messagebox.showinfo("成功", "预约已确认")
                self.show_today_appointments()

        except Exception as e:
            messagebox.showerror("错误", f"确认预约失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def start_consultation(self, appointment_id):
        """开始就诊"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取患者信息
                sql = """
                SELECT u.name, p.medical_history, p.allergies 
                FROM Appointments a
                JOIN Patients p ON a.patient_id = p.patient_id
                JOIN Users u ON p.patient_id = u.user_id
                WHERE a.appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))
                patient = cursor.fetchone()

                if not patient:
                    messagebox.showerror("错误", "无法获取患者信息")
                    return

                # 创建就诊窗口
                consultation_window = tk.Toplevel(self.root)
                consultation_window.title(f"为 {patient['name']} 就诊")
                consultation_window.geometry("700, 600")
                consultation_window.resizable(True, True)

                # 患者信息框架
                info_frame = ttk.LabelFrame(consultation_window, text="患者信息")
                info_frame.pack(fill=tk.X, padx=10, pady=10)

                ttk.Label(info_frame, text=f"姓名: {patient['name']}").grid(row=0, column=0, sticky="w", padx=10,
                                                                            pady=5)
                ttk.Label(info_frame, text=f"过敏史: {patient['allergies']}").grid(row=0, column=1, sticky="w", padx=10,
                                                                                   pady=5)
                ttk.Label(info_frame, text=f"病史: {patient['medical_history']}").grid(row=1, column=0, columnspan=2,
                                                                                       sticky="w", padx=10, pady=5)

                # 诊断信息框架
                diagnosis_frame = ttk.LabelFrame(consultation_window, text="诊断信息")
                diagnosis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

                # 症状
                ttk.Label(diagnosis_frame, text="症状:").grid(row=0, column=0, sticky="nw", padx=10, pady=5)
                symptoms_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                symptoms_text.grid(row=0, column=1, sticky="nw", padx=10, pady=5)

                # 诊断结果
                ttk.Label(diagnosis_frame, text="诊断结果:").grid(row=1, column=0, sticky="nw", padx=10, pady=5)
                diagnosis_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                diagnosis_text.grid(row=1, column=1, sticky="nw", padx=10, pady=5)

                # 治疗方案
                ttk.Label(diagnosis_frame, text="治疗方案:").grid(row=2, column=0, sticky="nw", padx=10, pady=5)
                treatment_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                treatment_text.grid(row=2, column=1, sticky="nw", padx=10, pady=5)

                # 检查结果
                ttk.Label(diagnosis_frame, text="检查结果:").grid(row=3, column=0, sticky="nw", padx=10, pady=5)
                examination_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                examination_text.grid(row=3, column=1, sticky="nw", padx=10, pady=5)

                # 药品选择
                ttk.Label(diagnosis_frame, text="药品:").grid(row=4, column=0, sticky="nw", padx=10, pady=5)

                # 获取药品列表
                sql = "SELECT medication_id, name FROM Medications WHERE is_active = 1"
                cursor.execute(sql)
                medications = cursor.fetchall()

                medication_combo = ttk.Combobox(diagnosis_frame, width=20)
                medication_combo['values'] = [f"{med['medication_id']}. {med['name']}" for med in medications]
                medication_combo.grid(row=4, column=1, sticky="nw", padx=10, pady=5)

                ttk.Label(diagnosis_frame, text="剂量:").grid(row=5, column=0, sticky="nw", padx=10, pady=5)
                dosage_entry = ttk.Entry(diagnosis_frame, width=20)
                dosage_entry.grid(row=5, column=1, sticky="nw", padx=10, pady=5)

                ttk.Label(diagnosis_frame, text="频率:").grid(row=6, column=0, sticky="nw", padx=10, pady=5)
                frequency_entry = ttk.Entry(diagnosis_frame, width=20)
                frequency_entry.grid(row=6, column=1, sticky="nw", padx=10, pady=5)

                ttk.Label(diagnosis_frame, text="疗程:").grid(row=7, column=0, sticky="nw", padx=10, pady=5)
                duration_entry = ttk.Entry(diagnosis_frame, width=20)
                duration_entry.grid(row=7, column=1, sticky="nw", padx=10, pady=5)

                # 药品列表
                ttk.Label(diagnosis_frame, text="已添加药品:").grid(row=8, column=0, sticky="nw", padx=10, pady=5)
                medication_listbox = tk.Listbox(diagnosis_frame, width=60, height=3)
                medication_listbox.grid(row=8, column=1, sticky="nw", padx=10, pady=5)

                # 添加药品按钮
                def add_medication():
                    medication = medication_combo.get()
                    dosage = dosage_entry.get()
                    frequency = frequency_entry.get()
                    duration = duration_entry.get()

                    if not medication or not dosage or not frequency or not duration:
                        messagebox.showerror("错误", "请填写完整药品信息")
                        return

                    medication_id = medication.split('.')[0]
                    medication_name = medication.split('.')[1].strip()

                    medication_listbox.insert(tk.END,
                                              f"{medication_name} - {dosage} - {frequency} - {duration} ({medication_id})")

                ttk.Button(diagnosis_frame, text="添加药品", command=add_medication).grid(row=9, column=1, sticky="nw",
                                                                                          padx=10, pady=5)

                # 保存病历按钮
                def save_medical_record():
                    symptoms = symptoms_text.get("1.0", tk.END).strip()
                    diagnosis = diagnosis_text.get("1.0", tk.END).strip()
                    treatment = treatment_text.get("1.0", tk.END).strip()
                    examination = examination_text.get("1.0", tk.END).strip()

                    if not symptoms or not diagnosis or not treatment:
                        messagebox.showerror("错误", "请填写完整诊断信息")
                        return

                    try:
                        # 开始事务
                        conn.begin()

                        # 更新预约状态为completed
                        sql = "UPDATE Appointments SET status = 'completed' WHERE appointment_id = %s AND status = 'confirmed'"
                        cursor.execute(sql, (appointment_id,))

                        # 自动创建病历的触发器应该已经执行，但我们也可以手动确认
                        sql = "SELECT record_id FROM MedicalRecords WHERE appointment_id = %s"
                        cursor.execute(sql, (appointment_id,))
                        record = cursor.fetchone()

                        if not record:
                            # 如果病历不存在，则创建
                            sql = """
                            INSERT INTO MedicalRecords (patient_id, doctor_id, appointment_id, symptoms, diagnosis, treatment_plan, examination_results)
                            SELECT 
                                a.patient_id,
                                s.doctor_id,
                                a.appointment_id,
                                %s, %s, %s, %s
                            FROM Appointments a
                            JOIN Schedules s ON a.schedule_id = s.schedule_id
                            WHERE a.appointment_id = %s
                            """
                            cursor.execute(sql, (symptoms, diagnosis, treatment, examination, appointment_id))

                            record_id = cursor.lastrowid
                        else:
                            # 如果病历已存在，则更新
                            record_id = record['record_id']
                            sql = """
                            UPDATE MedicalRecords 
                            SET symptoms = %s, diagnosis = %s, treatment_plan = %s, examination_results = %s
                            WHERE record_id = %s
                            """
                            cursor.execute(sql, (symptoms, diagnosis, treatment, examination, record_id))

                        # 添加药品记录
                        for i in range(medication_listbox.size()):
                            item = medication_listbox.get(i)
                            parts = item.split(' - ')
                            medication_id = parts[-1].strip('()')
                            dosage = parts[1]
                            frequency = parts[2]
                            duration = parts[3].split(' ')[0]

                            sql = """
                            INSERT INTO MedicalRecordMedications (record_id, medication_id, dosage, frequency, duration)
                            VALUES (%s, %s, %s, %s, %s)
                            """
                            cursor.execute(sql, (record_id, medication_id, dosage, frequency, duration))

                        # 提交事务
                        conn.commit()

                        messagebox.showinfo("成功", "病历已保存")
                        consultation_window.destroy()
                        self.show_today_appointments()

                    except Exception as e:
                        # 回滚事务
                        conn.rollback()
                        messagebox.showerror("错误", f"保存病历失败: {str(e)}")

                ttk.Button(consultation_window, text="保存病历", command=save_medical_record).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"开始就诊失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def view_medical_record(self, appointment_id):
        """查看病历"""
        try:
            conn = pymysql.connect(**self.db_config)
            with conn.cursor() as cursor:
                # 获取病历信息
                sql = """
                SELECT mr.*, u.name AS patient_name 
                FROM MedicalRecords mr
                JOIN Appointments a ON mr.appointment_id = a.appointment_id
                JOIN Patients p ON a.patient_id = p.patient_id
                JOIN Users u ON p.patient_id = u.user_id
                WHERE a.appointment_id = %s
                """
                cursor.execute(sql, (appointment_id,))
                record = cursor.fetchone()

                if not record:
                    messagebox.showinfo("提示", "该预约尚未生成病历")
                    return

                # 获取药品信息
                sql = """
                SELECT m.name, mr.dosage, mr.frequency, mr.duration 
                FROM MedicalRecordMedications mr
                JOIN Medications m ON mr.medication_id = m.medication_id
                WHERE mr.record_id = %s
                """
                cursor.execute(sql, (record['record_id'],))
                medications = cursor.fetchall()

                # 创建病历窗口
                record_window = tk.Toplevel(self.root)
                record_window.title(f"{record['patient_name']} 的病历")
                record_window.geometry("700x600")
                record_window.resizable(True, True)

                # 患者信息框架
                info_frame = ttk.LabelFrame(record_window, text="患者信息")
                info_frame.pack(fill=tk.X, padx=10, pady=10)

                ttk.Label(info_frame, text=f"姓名: {record['patient_name']}").grid(row=0, column=0, sticky="w", padx=10,
                                                                                   pady=5)
                ttk.Label(info_frame, text=f"病历ID: {record['record_id']}").grid(row=0, column=1, sticky="w", padx=10,
                                                                                  pady=5)
                ttk.Label(info_frame, text=f"记录时间: {record['record_time']}").grid(row=1, column=0, sticky="w",
                                                                                      padx=10, pady=5)

                # 诊断信息框架
                diagnosis_frame = ttk.LabelFrame(record_window, text="诊断信息")
                diagnosis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

                # 症状
                ttk.Label(diagnosis_frame, text="症状:").grid(row=0, column=0, sticky="nw", padx=10, pady=5)
                symptoms_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                symptoms_text.grid(row=0, column=1, sticky="nw", padx=10, pady=5)
                symptoms_text.insert("1.0", record['symptoms'] or "")
                symptoms_text.config(state=tk.DISABLED)

                # 诊断结果
                ttk.Label(diagnosis_frame, text="诊断结果:").grid(row=1, column=0, sticky="nw", padx=10, pady=5)
                diagnosis_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                diagnosis_text.grid(row=1, column=1, sticky="nw", padx=10, pady=5)
                diagnosis_text.insert("1.0", record['diagnosis'] or "")
                diagnosis_text.config(state=tk.DISABLED)

                # 治疗方案
                ttk.Label(diagnosis_frame, text="治疗方案:").grid(row=2, column=0, sticky="nw", padx=10, pady=5)
                treatment_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
                treatment_text.grid(row=2, column=1, sticky="nw", padx=10, pady=5)
                treatment_text.insert("1.0", record['treatment_plan'] or "")
                treatment_text.config(state=tk.DISABLED)

                # 检查结果
                ttk.Label(diagnosis_frame, text="检查结果:").grid(row=3, column=0, sticky="nw", padx=10, pady=5)
                examination_text = scrolledtext.ScrolledText(diagnosis_frame, width=60, height=3)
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
            messagebox.showerror("错误", f"查看病历失败: {str(e)}")
        finally:
            if conn:
                conn.close()

    def show_my_schedules(self):
        """显示我的排班"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # 标题
        ttk.Label(self.content_frame, text="我的排班", font=("SimHei", 16, "bold")).pack(pady=10)

        # 日期选择框架
        date_frame = ttk.Frame(self.content_frame)
        date_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(date_frame, text="开始日期:").pack(side=tk.LEFT, padx=5)
        start_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        start_date_entry = ttk.Entry(date_frame, textvariable=start_date_var, width=12)
        start_date_entry.pack(side=tk.LEFT, padx=5)

        ttk.Label(date_frame, text="结束日期:").pack(side=tk.LEFT, padx=5)
        end_date_var = tk.StringVar(value=(datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"))
        end_date_entry = ttk.Entry(date_frame, textvariable=end_date_var, width=12)
        end_date_entry.pack(side=tk.LEFT, padx=5)

        def search_schedules():
            start_date = start_date_var.get()
            end_date = end_date_var.get()

            try:
                datetime.strptime(start_date, "%Y-%m-%d")
                datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "请输入正确的日期格式 (YYYY-MM-DD)")
                return

            # 清除表格
            for item in schedule_tree.get_children():
                schedule_tree.delete(item)

            try:
                conn = pymysql.connect(**self.db_config)
                with conn.cursor() as cursor:
                    sql = """
                    SELECT s.schedule_id, s.schedule_date, s.start_time, s.end_time, 
                           s.total_slots, s.available_slots, s.status
                    FROM Schedules s
                    WHERE s.doctor_id = %s
                    AND s.schedule_date BETWEEN %s AND %s
                    ORDER BY s.schedule_date ASC, s.start_time ASC
                    """
                    cursor.execute(sql, (self.current_user_id, start_date, end_date))
                    schedules = cursor.fetchall()

                    for schedule in schedules:
                        schedule_tree.insert("", tk.END, values=(
                            schedule['schedule_id'],
                            schedule['schedule_date'],
                            schedule['start_time'],
                            schedule['end_time'],
                            schedule['total_slots'],
                            schedule['available_slots'],
                            schedule['status']
                        ))

            except Exception as e:
                messagebox.showerror("错误", f"加载排班信息失败: {str(e)}")
            finally:
                if conn:
                    conn.close()

        ttk.Button(date_frame, text="查询", command=search_schedules).pack(side=tk.LEFT, padx=10)

        # 表格框架
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # 创建表格
        columns = ("schedule_id", "schedule_date", "start_time", "end_time", "total_slots", "available_slots", "status")
        schedule_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        schedule_tree.heading("schedule_id", text="排班ID")
        schedule_tree.heading("schedule_date", text="日期")
        schedule_tree.heading("start_time", text="开始时间")
        schedule_tree.heading("end_time", text="结束时间")
        schedule_tree.heading("total_slots", text="总号数")
        schedule_tree.heading("available_slots", text="剩余号数")
        schedule_tree.heading("status", text="状态")

        # 设置列宽
        schedule_tree.column("schedule_id", width=80)
        schedule_tree.column("schedule_date", width=120)
        schedule_tree.column("start_time", width=100)
        schedule_tree.column("end_time", width=100)
        schedule_tree.column("total_slots", width=80)
        schedule_tree.column("available_slots", width=80)
        schedule_tree.column("status", width=100)

        schedule_tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=schedule_tree.yview)
        schedule_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 初始加载数据
        search_schedules()

    def create_schedule(self):
        """创建排班"""
        schedule_window = tk.Toplevel(self.root)
        schedule_window.title("创建排班")
        schedule_window.geometry("500x300")
        schedule_window.resizable(False, False)

        # 排班表单框架
        form_frame = ttk.Frame(schedule_window)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 日期
        ttk.Label(form_frame, text="日期:").grid(row=0, column=0, sticky="e", pady=10)
        date_entry = ttk.Entry(form_frame, width=20)
        date_entry.grid(row=0, column=1, sticky="w", pady=10)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # 开始时间
        ttk.Label(form_frame, text="开始时间:").grid(row=1, column=0, sticky="e", pady=10)
        start_time_entry = ttk.Entry(form_frame, width=20)
        start_time_entry.grid(row=1, column=1, sticky="w", pady=10)
        start_time_entry.insert(0, "09:00:00")

        # 结束时间
        ttk.Label(form_frame, text="结束时间:").grid(row=2, column=0, sticky="e", pady=10)
        end_time_entry = ttk.Entry(form_frame, width=20)
        end_time_entry.grid(row=2, column=1, sticky="w", pady=10)
        end_time_entry.insert(0, "17:00:00")

        # 总号数
        ttk.Label(form_frame, text="总号数:").grid(row=3, column=0, sticky="e", pady=10)
        total_slots_entry = ttk.Entry(form_frame, width=20)
        total_slots_entry.grid(row=3, column=1, sticky="w", pady=10)
        total_slots_entry.insert(0, "16")

        def save_schedule():
            try:
                schedule_date = date_entry.get()
                start_time = start_time_entry.get()
                end_time = end_time_entry.get()
                total_slots = int(total_slots_entry.get())

                # 验证输入
                datetime.strptime(schedule_date, "%Y-%m-%d")
                datetime.strptime(start_time, "%H:%M:%S")
                datetime.strptime(end_time, "%H:%M:%S")

                if total_slots <= 0:
                    messagebox.showerror("错误", "总号数必须大于0")
                    return

                # 检查日期是否在未来
                schedule_datetime = datetime.strptime(schedule_date, "%Y-%m-%d")
                if schedule_datetime < datetime.now().replace(hour=0, minute=0, second=0, microsecond=0):
                    messagebox.showerror("错误", "排班日期不能早于今天")
                    return

                # 检查开始时间是否早于结束时间
                if start_time >= end_time:
                    messagebox.showerror("错误", "开始时间必须早于结束时间")
                    return

                # 获取科室ID
                conn = pymysql.connect(**self.db_config)
                try:
                    with conn.cursor() as cursor:
                        # 查询医生科室
                        sql = "SELECT department_id FROM Doctors WHERE doctor_id = %s"
                        cursor.execute(sql, (self.current_user_id,))
                        result = cursor.fetchone()

                        if not result:
                            messagebox.showerror("错误", "无法获取医生科室信息")
                            return

                        department_id = result['department_id']

                        # 检查是否已有相同排班
                        sql = """
                        SELECT schedule_id FROM Schedules 
                        WHERE doctor_id = %s AND schedule_date = %s AND start_time = %s
                        """
                        cursor.execute(sql, (self.current_user_id, schedule_date, start_time))
                        existing_schedule = cursor.fetchone()

                        if existing_schedule:
                            messagebox.showerror("错误", "该时段已有排班")
                            return

                        # 创建排班
                        sql = """
                        INSERT INTO Schedules (doctor_id, department_id, schedule_date, start_time, end_time, 
                                              total_slots, available_slots, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'available')
                        """
                        cursor.execute(sql, (
                            self.current_user_id,
                            department_id,
                            schedule_date,
                            start_time,
                            end_time,
                            total_slots,
                            total_slots
                        ))

                        conn.commit()
                        messagebox.showinfo("成功", "排班创建成功")
                        schedule_window.destroy()
                        self.show_my_schedules()

                except Exception as e:
                    conn.rollback()
                    raise e
                finally:
                    conn.close()

            except ValueError as ve:
                messagebox.showerror("错误", f"输入格式错误: {str(ve)}")
            except Exception as e:
                messagebox.showerror("错误", f"创建排班失败: {str(e)}")

        # 保存按钮
        ttk.Button(form_frame, text="保存", command=save_schedule).grid(row=4, column=0, columnspan=2, pady=20)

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
                SELECT u.*, d.title, d.introduction, dept.department_name 
                FROM Users u
                JOIN Doctors d ON u.user_id = d.doctor_id
                JOIN Departments dept ON d.department_id = dept.department_id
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
                ttk.Label(info_frame, text=f"姓名: {user['name']}").grid(row=0, column=0, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame,
                          text=f"性别: {'男' if user['gender'] == 'M' else '女' if user['gender'] == 'F' else '其他'}").grid(
                    row=0, column=1, sticky="w", padx=10, pady=5)
                ttk.Label(info_frame, text=f"出生日期: {user['birth_date'] or '未设置'}").grid(row=1, column=0,
                                                                                               sticky="w", padx=10,
                                                                                               pady=5)
                ttk.Label(info_frame, text=f"联系电话: {user['contact_phone'] or '未设置'}").grid(row=1, column=1,
                                                                                                  sticky="w", padx=10,
                                                                                                  pady=5)
                ttk.Label(info_frame, text=f"电子邮箱: {user['email'] or '未设置'}").grid(row=2, column=0, sticky="w",
                                                                                          padx=10, pady=5)
                ttk.Label(info_frame, text=f"科室: {user['department_name']}").grid(row=2, column=1, sticky="w",
                                                                                    padx=10, pady=5)
                ttk.Label(info_frame, text=f"职称: {user['title'] or '未设置'}").grid(row=3, column=0, sticky="w",
                                                                                      padx=10, pady=5)

                # 简介
                intro_frame = ttk.LabelFrame(self.content_frame, text="个人简介")
                intro_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                intro_text = scrolledtext.ScrolledText(intro_frame, width=80, height=5)
                intro_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                intro_text.insert("1.0", user['introduction'] or "")
                intro_text.config(state=tk.DISABLED)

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
                SELECT u.*, d.title, d.introduction 
                FROM Users u
                JOIN Doctors d ON u.user_id = d.doctor_id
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
                ttk.Radiobutton(form_frame, text="其他", variable=gender_var, value="O").grid(row=1, column=1,
                                                                                              sticky="e", pady=10)

                # 出生日期
                ttk.Label(form_frame, text="出生日期:").grid(row=2, column=0, sticky="e", pady=10)
                birth_date_entry = ttk.Entry(form_frame, width=30)
                birth_date_entry.grid(row=2, column=1, sticky="w", pady=10)
                birth_date_entry.insert(0, user['birth_date'] or "")

                # 联系电话
                ttk.Label(form_frame, text="联系电话:").grid(row=3, column=0, sticky="e", pady=10)
                contact_phone_entry = ttk.Entry(form_frame, width=30)
                contact_phone_entry.grid(row=3, column=1, sticky="w", pady=10)
                contact_phone_entry.insert(0, user['contact_phone'] or "")

                # 电子邮箱
                ttk.Label(form_frame, text="电子邮箱:").grid(row=4, column=0, sticky="e", pady=10)
                email_entry = ttk.Entry(form_frame, width=30)
                email_entry.grid(row=4, column=1, sticky="w", pady=10)
                email_entry.insert(0, user['email'] or "")

                # 职称
                ttk.Label(form_frame, text="职称:").grid(row=5, column=0, sticky="e", pady=10)
                title_entry = ttk.Entry(form_frame, width=30)
                title_entry.grid(row=5, column=1, sticky="w", pady=10)
                title_entry.insert(0, user['title'] or "")

                # 简介
                ttk.Label(form_frame, text="简介:").grid(row=6, column=0, sticky="ne", pady=10)
                introduction_text = scrolledtext.ScrolledText(form_frame, height=5, width=30)
                introduction_text.grid(row=6, column=1, sticky="nw", pady=10)
                introduction_text.insert("1.0", user['introduction'] or "")

                # 保存按钮
                def save_changes():
                    try:
                        name = name_entry.get().strip()
                        gender = gender_var.get()
                        birth_date = birth_date_entry.get().strip()
                        contact_phone = contact_phone_entry.get().strip()
                        email = email_entry.get().strip()
                        title = title_entry.get().strip()
                        introduction = introduction_text.get("1.0", tk.END).strip()

                        if not name or not gender:
                            messagebox.showerror("错误", "姓名和性别不能为空")
                            return

                        # 检查邮箱格式
                        if email and "@" not in email:
                            messagebox.showerror("错误", "请输入有效的电子邮箱地址")
                            return

                        conn = pymysql.connect(**self.db_config)
                        try:
                            with conn.cursor() as cursor:
                                # 更新用户表
                                sql = """
                                UPDATE Users 
                                SET name = %s, gender = %s, birth_date = %s, contact_phone = %s, email = %s
                                WHERE user_id = %s
                                """
                                cursor.execute(sql, (
                                name, gender, birth_date or None, contact_phone or None, email or None,
                                self.current_user_id))

                                # 更新医生表
                                sql = """
                                UPDATE Doctors 
                                SET title = %s, introduction = %s
                                WHERE doctor_id = %s
                                """
                                cursor.execute(sql, (title or None, introduction or None, self.current_user_id))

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
    app = DoctorAppointmentSystem(root)
    root.mainloop()