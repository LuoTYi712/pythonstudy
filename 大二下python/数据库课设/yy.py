import pymysql
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import hashlib


class HospitalAppointmentSystem:
    def __init__(self):
        # 数据库连接配置
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '123456',
            'database': 'hospital_appointment',
            'charset': 'utf8mb4',
            'cursorclass': pymysql.cursors.DictCursor
        }

        # 当前登录用户信息
        self.current_user = None

        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("医院门诊预约系统")
        self.root.geometry("1000x700")

        # 创建登录界面
        self.create_login_frame()

        self.root.mainloop()

    def connect_db(self):
        """连接到MySQL数据库"""
        try:
            connection = pymysql.connect(**self.db_config)
            return connection
        except pymysql.Error as e:
            messagebox.showerror("数据库错误", f"无法连接到数据库: {e}")
            return None

    def create_login_frame(self):
        """创建登录界面"""
        self.clear_window()

        self.login_frame = ttk.Frame(self.root, padding="20")
        self.login_frame.pack(expand=True)

        ttk.Label(self.login_frame, text="医院门诊预约系统", font=('Arial', 16)).grid(row=0, column=0, columnspan=2,
                                                                                      pady=10)

        ttk.Label(self.login_frame, text="用户名:").grid(row=1, column=0, sticky=tk.E, pady=5)
        self.username_entry = ttk.Entry(self.login_frame)
        self.username_entry.grid(row=1, column=1, pady=5)

        ttk.Label(self.login_frame, text="密码:").grid(row=2, column=0, sticky=tk.E, pady=5)
        self.password_entry = ttk.Entry(self.login_frame, show="*")
        self.password_entry.grid(row=2, column=1, pady=5)

        ttk.Button(self.login_frame, text="登录", command=self.login).grid(row=3, column=0, columnspan=2, pady=10)

        # 测试用快速填充
        self.username_entry.insert(0, "patient1")
        self.password_entry.insert(0, "123456")

    def login(self):
        """用户登录"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("输入错误", "用户名和密码不能为空")
            return

        # 计算密码哈希
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = "SELECT * FROM Users WHERE username = %s AND password_hash = %s"
                    cursor.execute(sql, (username, password_hash))
                    user = cursor.fetchone()

                    if user:
                        self.current_user = user

                        # 更新最后登录时间
                        sql = "UPDATE Users SET last_login_time = NOW() WHERE user_id = %s"
                        cursor.execute(sql, (user['user_id'],))
                        connection.commit()

                        # 根据用户角色跳转到不同界面
                        if user['role'] == 'patient':
                            self.create_patient_main_frame()
                        elif user['role'] == 'doctor':
                            self.create_doctor_main_frame()
                        elif user['role'] == 'admin':
                            self.create_admin_main_frame()
                    else:
                        messagebox.showerror("登录失败", "用户名或密码错误")
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"登录失败: {e}")
            finally:
                connection.close()

    def logout(self):
        """用户注销"""
        self.current_user = None
        self.create_login_frame()

    def clear_window(self):
        """清除窗口中的所有内容"""
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_patient_main_frame(self):
        """创建患者主界面"""
        self.clear_window()

        # 主框架
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # 顶部信息栏
        top_frame = ttk.Frame(self.main_frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(top_frame, text=f"欢迎, {self.current_user['name']} (患者)", font=('Arial', 12)).pack(side=tk.LEFT)
        ttk.Button(top_frame, text="注销", command=self.logout).pack(side=tk.RIGHT)

        # 选项卡
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 预约挂号标签页
        appointment_frame = ttk.Frame(notebook)
        notebook.add(appointment_frame, text="预约挂号")

        # 科室选择
        ttk.Label(appointment_frame, text="选择科室:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.department_combobox = ttk.Combobox(appointment_frame, state="readonly")
        self.department_combobox.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        # 医生选择
        ttk.Label(appointment_frame, text="选择医生:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.doctor_combobox = ttk.Combobox(appointment_frame, state="readonly")
        self.doctor_combobox.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)

        # 日期选择
        ttk.Label(appointment_frame, text="选择日期:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.date_combobox = ttk.Combobox(appointment_frame, state="readonly")
        self.date_combobox.grid(row=2, column=1, padx=5, pady=5, sticky=tk.W)

        # 时间选择
        ttk.Label(appointment_frame, text="选择时间:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.time_combobox = ttk.Combobox(appointment_frame, state="readonly")
        self.time_combobox.grid(row=3, column=1, padx=5, pady=5, sticky=tk.W)

        # 预约按钮
        ttk.Button(appointment_frame, text="预约", command=self.book_appointment).grid(row=4, column=0, columnspan=2,
                                                                                       pady=10)

        # 加载科室数据
        self.load_departments()

        # 绑定事件
        self.department_combobox.bind("<<ComboboxSelected>>", self.on_department_selected)
        self.doctor_combobox.bind("<<ComboboxSelected>>", self.on_doctor_selected)
        self.date_combobox.bind("<<ComboboxSelected>>", self.on_date_selected)

        # 预约记录标签页
        records_frame = ttk.Frame(notebook)
        notebook.add(records_frame, text="我的预约")

        # 预约记录表格
        columns = ("id", "doctor", "department", "time", "status")
        self.appointments_tree = ttk.Treeview(
            records_frame, columns=columns, show="headings", selectmode="browse"
        )

        # 设置列标题
        self.appointments_tree.heading("id", text="预约ID")
        self.appointments_tree.heading("doctor", text="医生")
        self.appointments_tree.heading("department", text="科室")
        self.appointments_tree.heading("time", text="预约时间")
        self.appointments_tree.heading("status", text="状态")

        # 设置列宽
        self.appointments_tree.column("id", width=80)
        self.appointments_tree.column("doctor", width=150)
        self.appointments_tree.column("department", width=150)
        self.appointments_tree.column("time", width=200)
        self.appointments_tree.column("status", width=100)

        self.appointments_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 取消预约按钮
        ttk.Button(records_frame, text="取消预约", command=self.cancel_appointment).pack(pady=5)

        # 加载预约记录
        self.load_patient_appointments()

        # 病历记录标签页
        medical_frame = ttk.Frame(notebook)
        notebook.add(medical_frame, text="我的病历")

        # 病历记录表格
        columns = ("id", "doctor", "time", "diagnosis")
        self.medical_records_tree = ttk.Treeview(
            medical_frame, columns=columns, show="headings", selectmode="browse"
        )

        # 设置列标题
        self.medical_records_tree.heading("id", text="病历ID")
        self.medical_records_tree.heading("doctor", text="医生")
        self.medical_records_tree.heading("time", text="就诊时间")
        self.medical_records_tree.heading("diagnosis", text="诊断")

        # 设置列宽
        self.medical_records_tree.column("id", width=80)
        self.medical_records_tree.column("doctor", width=150)
        self.medical_records_tree.column("time", width=200)
        self.medical_records_tree.column("diagnosis", width=400)

        self.medical_records_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 查看详情按钮
        ttk.Button(medical_frame, text="查看详情", command=self.view_medical_record).pack(pady=5)

        # 加载病历记录
        self.load_patient_medical_records()

    def load_departments(self):
        """加载科室数据"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = "SELECT department_id, department_name FROM Departments ORDER BY department_name"
                    cursor.execute(sql)
                    departments = cursor.fetchall()

                    # 转换为Combobox需要的格式 (ID, 名称)
                    department_list = [(d['department_id'], d['department_name']) for d in departments]

                    # 更新Combobox
                    self.department_combobox['values'] = [d[1] for d in department_list]
                    self.department_combobox.department_data = department_list
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载科室数据失败: {e}")
            finally:
                connection.close()

    def on_department_selected(self, event):
        """科室选择事件处理"""
        selected_index = self.department_combobox.current()
        if selected_index >= 0:
            department_id = self.department_combobox.department_data[selected_index][0]
            self.load_doctors(department_id)

    def load_doctors(self, department_id):
        """加载指定科室的医生数据"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = """
                    SELECT d.doctor_id, u.name, d.title 
                    FROM Doctors d
                    JOIN Users u ON d.doctor_id = u.user_id
                    WHERE d.department_id = %s AND d.is_accepting_patients = 1
                    ORDER BY u.name
                    """
                    cursor.execute(sql, (department_id,))
                    doctors = cursor.fetchall()

                    # 转换为Combobox需要的格式 (ID, 名称+职称)
                    doctor_list = [(d['doctor_id'], f"{d['name']} ({d['title']})") for d in doctors]

                    # 更新Combobox
                    self.doctor_combobox['values'] = [d[1] for d in doctor_list]
                    self.doctor_combobox.doctor_data = doctor_list
                    self.doctor_combobox.set('')

                    # 清空日期和时间选择
                    self.date_combobox.set('')
                    self.date_combobox['values'] = []
                    self.time_combobox.set('')
                    self.time_combobox['values'] = []
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载医生数据失败: {e}")
            finally:
                connection.close()

    def on_doctor_selected(self, event):
        """医生选择事件处理"""
        selected_index = self.doctor_combobox.current()
        if selected_index >= 0:
            doctor_id = self.doctor_combobox.doctor_data[selected_index][0]
            self.load_available_dates(doctor_id)

    def load_available_dates(self, doctor_id):
        """加载医生可预约日期"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    # 获取未来14天的排班
                    sql = """
                    SELECT DISTINCT schedule_date 
                    FROM Schedules 
                    WHERE doctor_id = %s 
                    AND schedule_date >= CURDATE() 
                    AND schedule_date <= DATE_ADD(CURDATE(), INTERVAL 14 DAY)
                    AND status = 'available'
                    ORDER BY schedule_date
                    """
                    cursor.execute(sql, (doctor_id,))
                    dates = cursor.fetchall()

                    # 转换为日期字符串
                    date_list = [d['schedule_date'].strftime('%Y-%m-%d (%A)') for d in dates]

                    # 更新Combobox
                    self.date_combobox['values'] = date_list
                    self.date_combobox.date_data = dates
                    self.date_combobox.set('')

                    # 清空时间选择
                    self.time_combobox.set('')
                    self.time_combobox['values'] = []
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载可预约日期失败: {e}")
            finally:
                connection.close()

    def on_date_selected(self, event):
        """日期选择事件处理"""
        selected_index = self.date_combobox.current()
        if selected_index >= 0:
            schedule_date = self.date_combobox.date_data[selected_index]['schedule_date']
            selected_index = self.doctor_combobox.current()
            if selected_index >= 0:
                doctor_id = self.doctor_combobox.doctor_data[selected_index][0]
                self.load_available_times(doctor_id, schedule_date)

    def load_available_times(self, doctor_id, schedule_date):
        """加载可预约时间段"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = """
                    SELECT schedule_id, start_time, end_time, available_slots
                    FROM Schedules
                    WHERE doctor_id = %s 
                    AND schedule_date = %s
                    AND status = 'available'
                    """
                    cursor.execute(sql, (doctor_id, schedule_date))
                    schedule = cursor.fetchone()

                    if schedule:
                        # 生成时间段列表 (每30分钟一个时段)
                        start_time = schedule['start_time']
                        end_time = schedule['end_time']

                        # 计算时间段
                        time_slots = []
                        current_time = datetime.combine(schedule_date, start_time)
                        end_datetime = datetime.combine(schedule_date, end_time)

                        while current_time + timedelta(minutes=30) <= end_datetime:
                            time_slots.append(current_time.strftime('%H:%M'))
                            current_time += timedelta(minutes=30)

                        # 排除已被预约的时间段
                        sql = """
                        SELECT TIME(appointment_time) as booked_time
                        FROM Appointments
                        WHERE schedule_id = %s
                        AND status IN ('pending', 'confirmed')
                        """
                        cursor.execute(sql, (schedule['schedule_id'],))
                        booked_times = [t['booked_time'].strftime('%H:%M') for t in cursor.fetchall()]

                        available_times = [t for t in time_slots if t not in booked_times]

                        # 更新Combobox
                        self.time_combobox['values'] = available_times
                        self.time_combobox.schedule_id = schedule['schedule_id']
                    else:
                        self.time_combobox['values'] = []
                        messagebox.showwarning("提示", "该医生在选定日期没有排班")
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载可预约时间失败: {e}")
            finally:
                connection.close()

    def book_appointment(self):
        """预约挂号"""
        # 检查是否选择了所有必要信息
        if not all([
            self.department_combobox.get(),
            self.doctor_combobox.get(),
            self.date_combobox.get(),
            self.time_combobox.get()
        ]):
            messagebox.showwarning("输入不完整", "请选择科室、医生、日期和时间")
            return

        # 获取预约时间
        selected_date = self.date_combobox.date_data[self.date_combobox.current()]['schedule_date']
        time_str = self.time_combobox.get()
        appointment_time = datetime.strptime(f"{selected_date} {time_str}", "%Y-%m-%d %H:%M")

        # 确认预约
        if not messagebox.askyesno("确认预约",
                                   f"确认预约 {self.doctor_combobox.get()} 医生的 {appointment_time} 时段？"):
            return

        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    # 调用存储过程进行预约
                    cursor.callproc('BookAppointment', (
                        self.current_user['user_id'],
                        self.time_combobox.schedule_id,
                        appointment_time,
                        0,  # 输出参数占位符
                        ''  # 输出参数占位符
                    ))

                    # 获取存储过程输出参数
                    result = cursor.fetchone()
                    if result and result['success']:
                        messagebox.showinfo("预约成功", result['message'])
                        # 刷新预约记录
                        self.load_patient_appointments()
                    else:
                        messagebox.showerror("预约失败", result['message'] if result else "预约失败")

                    connection.commit()
            except pymysql.Error as e:
                connection.rollback()
                messagebox.showerror("数据库错误", f"预约失败: {e}")
            finally:
                connection.close()

    def load_patient_appointments(self):
        """加载患者的预约记录"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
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
                    cursor.execute(sql, (self.current_user['user_id'],))
                    appointments = cursor.fetchall()

                    # 清空现有数据
                    for item in self.appointments_tree.get_children():
                        self.appointments_tree.delete(item)

                    # 添加新数据
                    for app in appointments:
                        self.appointments_tree.insert('', 'end', values=(
                            app['appointment_id'],
                            app['doctor_name'],
                            app['department_name'],
                            app['appointment_time'].strftime('%Y-%m-%d %H:%M'),
                            self.get_status_text(app['status'])
                        ))
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载预约记录失败: {e}")
            finally:
                connection.close()

    def get_status_text(self, status):
        """获取状态文本"""
        status_map = {
            'pending': '待确认',
            'confirmed': '已确认',
            'completed': '已完成',
            'cancelled': '已取消',
            'no_show': '未就诊',
            'rescheduled': '已改期'
        }
        return status_map.get(status, status)

    def cancel_appointment(self):
        """取消预约"""
        selected_item = self.appointments_tree.selection()
        if not selected_item:
            messagebox.showwarning("选择错误", "请选择要取消的预约记录")
            return

        item_data = self.appointments_tree.item(selected_item[0])
        appointment_id = item_data['values'][0]
        status = item_data['values'][4]

        if status not in ['待确认', '已确认']:
            messagebox.showwarning("操作失败", "只能取消待确认或已确认的预约")
            return

        # 获取取消原因
        reason = tk.simpledialog.askstring("取消预约", "请输入取消原因:")
        if not reason:
            return

        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    # 调用存储过程取消预约
                    cursor.callproc('CancelAppointment', (
                        appointment_id,
                        reason,
                        0,  # 输出参数占位符
                        ''  # 输出参数占位符
                    ))

                    # 获取存储过程输出参数
                    result = cursor.fetchone()
                    if result and result['success']:
                        messagebox.showinfo("取消成功", result['message'])
                        # 刷新预约记录
                        self.load_patient_appointments()
                    else:
                        messagebox.showerror("取消失败", result['message'] if result else "取消失败")

                    connection.commit()
            except pymysql.Error as e:
                connection.rollback()
                messagebox.showerror("数据库错误", f"取消预约失败: {e}")
            finally:
                connection.close()

    def load_patient_medical_records(self):
        """加载患者的病历记录"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = """
                    SELECT 
                        mr.record_id,
                        u.name AS doctor_name,
                        mr.record_time,
                        mr.diagnosis
                    FROM MedicalRecords mr
                    JOIN Doctors d ON mr.doctor_id = d.doctor_id
                    JOIN Users u ON d.doctor_id = u.user_id
                    WHERE mr.patient_id = %s
                    ORDER BY mr.record_time DESC
                    """
                    cursor.execute(sql, (self.current_user['user_id'],))
                    records = cursor.fetchall()

                    # 清空现有数据
                    for item in self.medical_records_tree.get_children():
                        self.medical_records_tree.delete(item)

                    # 添加新数据
                    for rec in records:
                        self.medical_records_tree.insert('', 'end', values=(
                            rec['record_id'],
                            rec['doctor_name'],
                            rec['record_time'].strftime('%Y-%m-%d %H:%M'),
                            rec['diagnosis'][:50] + '...' if rec['diagnosis'] and len(rec['diagnosis']) > 50 else rec[
                                'diagnosis']
                        ))
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载病历记录失败: {e}")
            finally:
                connection.close()

    def view_medical_record(self):
        """查看病历详情"""
        selected_item = self.medical_records_tree.selection()
        if not selected_item:
            messagebox.showwarning("选择错误", "请选择要查看的病历记录")
            return

        item_data = self.medical_records_tree.item(selected_item[0])
        record_id = item_data['values'][0]

        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    # 获取病历详情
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

                    if record:
                        # 获取关联的药品
                        sql = """
                        SELECT m.name, mrm.dosage, mrm.frequency, mrm.duration, mrm.instructions
                        FROM MedicalRecordMedications mrm
                        JOIN Medications m ON mrm.medication_id = m.medication_id
                        WHERE mrm.record_id = %s
                        """
                        cursor.execute(sql, (record_id,))
                        medications = cursor.fetchall()

                        # 显示详情窗口
                        self.show_medical_record_detail(record, medications)
                    else:
                        messagebox.showwarning("记录不存在", "找不到指定的病历记录")
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载病历详情失败: {e}")
            finally:
                connection.close()

    def show_medical_record_detail(self, record, medications):
        """显示病历详情窗口"""
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"病历详情 - ID: {record['record_id']}")
        detail_window.geometry("800x600")

        # 基本信息框架
        info_frame = ttk.LabelFrame(detail_window, text="基本信息", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(info_frame, text=f"就诊时间: {record['record_time'].strftime('%Y-%m-%d %H:%M')}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"医生: {record['doctor_name']}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"科室: {record['department_name']}").pack(anchor=tk.W)

        # 诊断信息框架
        diagnosis_frame = ttk.LabelFrame(detail_window, text="诊断信息", padding=10)
        diagnosis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        diagnosis_text = tk.Text(diagnosis_frame, wrap=tk.WORD, height=8)
        diagnosis_text.pack(fill=tk.BOTH, expand=True)
        diagnosis_text.insert(tk.END, record['diagnosis'] or "无")
        diagnosis_text.config(state=tk.DISABLED)

        # 治疗方案框架
        treatment_frame = ttk.LabelFrame(detail_window, text="治疗方案", padding=10)
        treatment_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        treatment_text = tk.Text(treatment_frame, wrap=tk.WORD, height=8)
        treatment_text.pack(fill=tk.BOTH, expand=True)
        treatment_text.insert(tk.END, record['treatment_plan'] or "无")
        treatment_text.config(state=tk.DISABLED)

        # 药品信息框架
        if medications:
            medication_frame = ttk.LabelFrame(detail_window, text="处方药品", padding=10)
            medication_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

            columns = ("name", "dosage", "frequency", "duration", "instructions")
            tree = ttk.Treeview(medication_frame, columns=columns, show="headings")

            tree.heading("name", text="药品名称")
            tree.heading("dosage", text="剂量")
            tree.heading("frequency", text="频率")
            tree.heading("duration", text="持续时间")
            tree.heading("instructions", text="用法说明")

            tree.column("name", width=150)
            tree.column("dosage", width=80)
            tree.column("frequency", width=80)
            tree.column("duration", width=80)
            tree.column("instructions", width=300)

            for med in medications:
                tree.insert('', 'end', values=(
                    med['name'],
                    med['dosage'],
                    med['frequency'],
                    med['duration'],
                    med['instructions']
                ))

            tree.pack(fill=tk.BOTH, expand=True)

    def create_doctor_main_frame(self):
        """创建医生主界面"""
        self.clear_window()

        # 主框架
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # 顶部信息栏
        top_frame = ttk.Frame(self.main_frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(top_frame, text=f"欢迎, {self.current_user['name']} (医生)", font=('Arial', 12)).pack(side=tk.LEFT)
        ttk.Button(top_frame, text="注销", command=self.logout).pack(side=tk.RIGHT)

        # 选项卡
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 今日预约标签页
        today_frame = ttk.Frame(notebook)
        notebook.add(today_frame, text="今日预约")

        # 今日预约表格
        columns = ("id", "patient", "time", "status")
        self.today_appointments_tree = ttk.Treeview(
            today_frame, columns=columns, show="headings", selectmode="browse"
        )

        self.today_appointments_tree.heading("id", text="预约ID")
        self.today_appointments_tree.heading("patient", text="患者姓名")
        self.today_appointments_tree.heading("time", text="预约时间")
        self.today_appointments_tree.heading("status", text="状态")

        self.today_appointments_tree.column("id", width=80)
        self.today_appointments_tree.column("patient", width=150)
        self.today_appointments_tree.column("time", width=200)
        self.today_appointments_tree.column("status", width=100)

        self.today_appointments_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 操作按钮框架
        button_frame = ttk.Frame(today_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(button_frame, text="开始就诊", command=self.start_consultation).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="标记未就诊", command=self.mark_no_show).pack(side=tk.LEFT, padx=5)

        # 加载今日预约
        self.load_doctor_today_appointments()

        # 所有预约标签页
        all_appointments_frame = ttk.Frame(notebook)
        notebook.add(all_appointments_frame, text="所有预约")

        # 所有预约表格
        columns = ("id", "patient", "date", "time", "status")
        self.all_appointments_tree = ttk.Treeview(
            all_appointments_frame, columns=columns, show="headings", selectmode="browse"
        )

        self.all_appointments_tree.heading("id", text="预约ID")
        self.all_appointments_tree.heading("patient", text="患者姓名")
        self.all_appointments_tree.heading("date", text="预约日期")
        self.all_appointments_tree.heading("time", text="预约时间")
        self.all_appointments_tree.heading("status", text="状态")

        self.all_appointments_tree.column("id", width=80)
        self.all_appointments_tree.column("patient", width=150)
        self.all_appointments_tree.column("date", width=150)
        self.all_appointments_tree.column("time", width=150)
        self.all_appointments_tree.column("status", width=100)

        self.all_appointments_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 加载所有预约
        self.load_doctor_all_appointments()

        # 病历管理标签页
        records_frame = ttk.Frame(notebook)
        notebook.add(records_frame, text="病历管理")

        # 病历表格
        columns = ("id", "patient", "time", "diagnosis")
        self.doctor_records_tree = ttk.Treeview(
            records_frame, columns=columns, show="headings", selectmode="browse"
        )

        self.doctor_records_tree.heading("id", text="病历ID")
        self.doctor_records_tree.heading("patient", text="患者姓名")
        self.doctor_records_tree.heading("time", text="就诊时间")
        self.doctor_records_tree.heading("diagnosis", text="诊断")

        self.doctor_records_tree.column("id", width=80)
        self.doctor_records_tree.column("patient", width=150)
        self.doctor_records_tree.column("time", width=200)
        self.doctor_records_tree.column("diagnosis", width=400)

        self.doctor_records_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 操作按钮
        ttk.Button(records_frame, text="查看/编辑病历", command=self.doctor_view_edit_record).pack(pady=5)

        # 加载病历记录
        self.load_doctor_medical_records()

    def load_doctor_today_appointments(self):
        """加载医生今日预约"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = """
                    SELECT 
                        a.appointment_id,
                        u.name AS patient_name,
                        a.appointment_time,
                        a.status
                    FROM Appointments a
                    JOIN Patients p ON a.patient_id = p.patient_id
                    JOIN Users u ON p.patient_id = u.user_id
                    JOIN Schedules s ON a.schedule_id = s.schedule_id
                    WHERE s.doctor_id = %s
                    AND DATE(a.appointment_time) = CURDATE()
                    ORDER BY a.appointment_time
                    """
                    cursor.execute(sql, (self.current_user['user_id'],))
                    appointments = cursor.fetchall()

                    # 清空现有数据
                    for item in self.today_appointments_tree.get_children():
                        self.today_appointments_tree.delete(item)

                    # 添加新数据
                    for app in appointments:
                        self.today_appointments_tree.insert('', 'end', values=(
                            app['appointment_id'],
                            app['patient_name'],
                            app['appointment_time'].strftime('%H:%M'),
                            self.get_status_text(app['status'])
                        ))
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载今日预约失败: {e}")
            finally:
                connection.close()

    def load_doctor_all_appointments(self):
        """加载医生所有预约"""
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = """
                    SELECT 
                        a.appointment_id,
                        u.name AS patient_name,
                        DATE(a.appointment_time) AS appointment_date,
                        TIME(a.appointment_time) AS appointment_time,
                        a.status
                    FROM Appointments a
                    JOIN Patients p ON a.patient_id = p.patient_id
                    JOIN Users u ON p.patient_id = u.user_id
                    JOIN Schedules s ON a.schedule_id = s.schedule_id
                    WHERE s.doctor_id = %s
                    ORDER BY a.appointment_time DESC
                    """
                    cursor.execute(sql, (self.current_user['user_id'],))
                    appointments = cursor.fetchall()

                    # 清空现有数据
                    for item in self.all_appointments_tree.get_children():
                        self.all_appointments_tree.delete(item)

                    # 添加新数据
                    for app in appointments:
                        self.all_appointments_tree.insert('', 'end', values=(
                            app['appointment_id'],
                            app['patient_name'],
                            app['appointment_date'],
                            app['appointment_time'],
                            self.get_status_text(app['status'])
                        ))
            except pymysql.Error as e:
                messagebox.showerror("数据库错误", f"加载所有预约失败: {e}")
            finally:
                connection.close()

    def start_consultation(self):
        """开始就诊"""
        selected_item = self.today_appointments_tree.selection()
        if not selected_item:
            messagebox.showwarning("选择错误", "请选择要开始就诊的预约记录")
            return

        item_data = self.today_appointments_tree.item(selected_item[0])
        appointment_id = item_data['values'][0]
        status = item_data['values'][3]

        if status != '已确认':
            messagebox.showwarning("操作失败", "只能开始已确认的预约")
            return

        # 更新预约状态为已完成
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = "UPDATE Appointments SET status = 'completed' WHERE appointment_id = %s"
                    cursor.execute(sql, (appointment_id,))
                    connection.commit()

                    # 刷新预约列表
                    self.load_doctor_today_appointments()

                    # 打开病历编辑窗口
                    self.create_or_edit_medical_record(appointment_id)
            except pymysql.Error as e:
                connection.rollback()
                messagebox.showerror("数据库错误", f"更新预约状态失败: {e}")
            finally:
                connection.close()

    def mark_no_show(self):
        """标记未就诊"""
        selected_item = self.today_appointments_tree.selection()
        if not selected_item:
            messagebox.showwarning("选择错误", "请选择要标记的预约记录")
            return

        item_data = self.today_appointments_tree.item(selected_item[0])
        appointment_id = item_data['values'][0]
        status = item_data['values'][3]

        if status != '已确认':
            messagebox.showwarning("操作失败", "只能标记已确认的预约")
            return

        # 更新预约状态为未就诊
        connection = self.connect_db()
        if connection:
            try:
                with connection.cursor() as cursor:
                    sql = "UPDATE Appointments SET status = 'no_show' WHERE appointment_id = %s"
                    cursor.execute(sql, (appointment_id,))
                    connection.commit()

                    # 刷新预约列表
                    self.load_doctor_today_appointments()
                    messagebox.showinfo("操作成功", "已标记为未就诊")
            except pymysql.Error as e:
                connection.rollback()
                messagebox.showerror("数据库错误", f"更新预约状态失败: {e}")
            finally:
                connection.close()
if __name__ == '__main__':
    try:
        HospitalAppointmentSystem()
    except Exception as e:
        import traceback
        traceback.print_exc()
        input("程序异常退出，按回车键关闭...")
