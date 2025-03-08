import shutil
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from collections import defaultdict
import numpy as np

# 设置matplotlib支持中文显示
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题


class Flight:
    """航班类，存储航班基本信息"""

    def __init__(self, flight_id, departure_city, arrival_city, departure_time, arrival_time,
                 price, discount, total_seats, available_seats):
        self.flight_id = flight_id  # 航班号
        self.departure_city = departure_city  # 出发城市
        self.arrival_city = arrival_city  # 到达城市
        self.departure_time = departure_time  # 出发时间
        self.arrival_time = arrival_time  # 到达时间
        self.price = price  # 票价
        self.discount = discount  # 折扣
        self.total_seats = total_seats  # 总座位数
        self.available_seats = available_seats  # 可用座位数

    def to_dict(self):
        """将航班对象转换为字典，便于存储"""
        return {
            "flight_id": self.flight_id,
            "departure_city": self.departure_city,
            "arrival_city": self.arrival_city,
            "departure_time": self.departure_time,
            "arrival_time": self.arrival_time,
            "price": self.price,
            "discount": self.discount,
            "total_seats": self.total_seats,
            "available_seats": self.available_seats
        }


class Customer:
    """客户类，存储客户基本信息"""

    def __init__(self, customer_id, name, id_number):
        self.customer_id = customer_id  # 客户ID
        self.name = name  # 客户姓名
        self.id_number = id_number  # 证件号

    def to_dict(self):
        """将客户对象转换为字典，便于存储"""
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "id_number": self.id_number
        }


class Order:
    """订单类，存储订单信息"""

    def __init__(self, order_id, customer_id, flight_id, ticket_count, order_time):
        self.order_id = order_id  # 订单编号
        self.customer_id = customer_id  # 客户ID
        self.flight_id = flight_id  # 航班号
        self.ticket_count = ticket_count  # 订票数量
        self.order_time = order_time  # 订单时间
        self.status = "active"  # 订单状态（active: 有效，cancelled: 已取消）

    def to_dict(self):
        """将订单对象转换为字典，便于存储"""
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "flight_id": self.flight_id,
            "ticket_count": self.ticket_count,
            "order_time": self.order_time,
            "status": self.status
        }


class AirlineTicketSystem:
    """飞机订票系统类，管理所有业务逻辑"""

    def __init__(self, flights_file="flights.json", customers_file="customers.json", orders_file="orders.json"):
        self.flights_file = flights_file
        self.customers_file = customers_file
        self.orders_file = orders_file

        # 数据存储
        self.flights = {}  # 航班字典，键为航班号，值为Flight对象
        self.customers = {}  # 客户字典，键为客户ID，值为Customer对象
        self.orders = {}  # 订单字典，键为订单编号，值为Order对象

        # 加载已有数据
        self.load_data()

    def load_data(self):
        """从文件加载数据"""
        # 加载航班数据
        if os.path.exists(self.flights_file):
            try:
                with open(self.flights_file, 'r', encoding='utf-8') as f:
                    flights_data = json.load(f)
                    for flight_data in flights_data:
                        flight = Flight(
                            flight_data["flight_id"],
                            flight_data["departure_city"],
                            flight_data["arrival_city"],
                            flight_data["departure_time"],
                            flight_data["arrival_time"],
                            flight_data["price"],
                            flight_data["discount"],
                            flight_data["total_seats"],
                            flight_data["available_seats"]
                        )
                        self.flights[flight.flight_id] = flight
            except Exception as e:
                print(f"加载航班数据失败: {e}")

        # 加载客户数据
        if os.path.exists(self.customers_file):
            try:
                with open(self.customers_file, 'r', encoding='utf-8') as f:
                    customers_data = json.load(f)
                    for customer_data in customers_data:
                        customer = Customer(
                            customer_data["customer_id"],
                            customer_data["name"],
                            customer_data["id_number"]
                        )
                        self.customers[customer.customer_id] = customer
            except Exception as e:
                print(f"加载客户数据失败: {e}")

        # 加载订单数据
        if os.path.exists(self.orders_file):
            try:
                with open(self.orders_file, 'r', encoding='utf-8') as f:
                    orders_data = json.load(f)
                    for order_data in orders_data:
                        order = Order(
                            order_data["order_id"],
                            order_data["customer_id"],
                            order_data["flight_id"],
                            order_data["ticket_count"],
                            order_data["order_time"]
                        )
                        order.status = order_data["status"]
                        self.orders[order.order_id] = order
            except Exception as e:
                print(f"加载订单数据失败: {e}")

    def save_data(self):
        """保存数据到文件"""
        # 保存航班数据
        try:
            with open(self.flights_file, 'w', encoding='utf-8') as f:
                flights_data = [flight.to_dict() for flight in self.flights.values()]
                json.dump(flights_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存航班数据失败: {e}")

        # 保存客户数据
        try:
            with open(self.customers_file, 'w', encoding='utf-8') as f:
                customers_data = [customer.to_dict() for customer in self.customers.values()]
                json.dump(customers_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存客户数据失败: {e}")

        # 保存订单数据
        try:
            with open(self.orders_file, 'w', encoding='utf-8') as f:
                orders_data = [order.to_dict() for order in self.orders.values()]
                json.dump(orders_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存订单数据失败: {e}")

    def add_flight(self, flight_id, departure_city, arrival_city, departure_time, arrival_time,
                   price, discount, total_seats):
        """添加航班"""
        if flight_id in self.flights:
            return False, f"航班号 {flight_id} 已存在"

        # 检查时间格式
        try:
            datetime.strptime(departure_time, "%Y-%m-%d %H:%M")
            datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
        except ValueError:
            return False, "时间格式不正确，应为YYYY-MM-DD HH:MM"

        flight = Flight(flight_id, departure_city, arrival_city, departure_time, arrival_time,
                        price, discount, total_seats, total_seats)
        self.flights[flight_id] = flight
        self.save_data()
        return True, f"航班 {flight_id} 添加成功"

    def modify_flight(self, flight_id, departure_city=None, arrival_city=None,
                      departure_time=None, arrival_time=None, price=None,
                      discount=None, total_seats=None):
        """修改航班信息"""
        if flight_id not in self.flights:
            return False, f"航班号 {flight_id} 不存在"

        flight = self.flights[flight_id]

        # 更新航班信息
        if departure_city is not None:
            flight.departure_city = departure_city
        if arrival_city is not None:
            flight.arrival_city = arrival_city
        if departure_time is not None:
            try:
                datetime.strptime(departure_time, "%Y-%m-%d %H:%M")
                flight.departure_time = departure_time
            except ValueError:
                return False, "时间格式不正确，应为YYYY-MM-DD HH:MM"
        if arrival_time is not None:
            try:
                datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
                flight.arrival_time = arrival_time
            except ValueError:
                return False, "时间格式不正确，应为YYYY-MM-DD HH:MM"
        if price is not None:
            flight.price = price
        if discount is not None:
            flight.discount = discount
        if total_seats is not None:
            # 调整总座位数时，需要考虑已售座位
            if total_seats < flight.total_seats - flight.available_seats:
                return False, f"总座位数不能小于已售座位数 {flight.total_seats - flight.available_seats}"
            flight.total_seats = total_seats
            # 重新计算可用座位数
            flight.available_seats = total_seats - (flight.total_seats - flight.available_seats)

        self.save_data()
        return True, f"航班 {flight_id} 信息更新成功"

    def query_flight_by_id(self, flight_id):
        """通过航班号查询航班"""
        if flight_id not in self.flights:
            return None

        return self.flights[flight_id]

    def query_flights_by_route(self, departure_city, arrival_city):
        """通过出发和到达城市查询航班"""
        result = []
        for flight_id, flight in self.flights.items():
            if flight.departure_city == departure_city and flight.arrival_city == arrival_city:
                result.append(flight)

        return result

    def query_flights_by_multiple_conditions(self, **kwargs):
        """多条件查询航班"""
        result = []

        for flight_id, flight in self.flights.items():
            match = True

            # 检查每个条件
            if 'departure_city' in kwargs and flight.departure_city != kwargs['departure_city']:
                match = False
            if 'arrival_city' in kwargs and flight.arrival_city != kwargs['arrival_city']:
                match = False
            if 'min_price' in kwargs and flight.price < kwargs['min_price']:
                match = False
            if 'max_price' in kwargs and flight.price > kwargs['max_price']:
                match = False
            if 'min_discount' in kwargs and flight.discount < kwargs['min_discount']:
                match = False
            if 'max_discount' in kwargs and flight.discount > kwargs['max_discount']:
                match = False
            if 'available_seats' in kwargs and flight.available_seats < kwargs['available_seats']:
                match = False
            if 'departure_date' in kwargs:
                flight_date = datetime.strptime(flight.departure_time, "%Y-%m-%d %H:%M").date()
                query_date = datetime.strptime(kwargs['departure_date'], "%Y-%m-%d").date()
                if flight_date != query_date:
                    match = False

            if match:
                result.append(flight)

        return result

    def add_customer(self, name, id_number):
        """添加客户"""
        # 检查证件号是否已存在
        for customer_id, customer in self.customers.items():
            if customer.id_number == id_number:
                return None, f"证件号 {id_number} 已存在，客户ID为 {customer_id}"

        # 生成客户ID
        customer_id = f"C{len(self.customers) + 1:04d}"

        customer = Customer(customer_id, name, id_number)
        self.customers[customer_id] = customer
        self.save_data()
        return customer_id, f"客户 {customer_id} 添加成功"

    def book_ticket(self, customer_id, flight_id, ticket_count):
        """订票"""
        # 检查客户是否存在
        if customer_id not in self.customers:
            return None, f"客户ID {customer_id} 不存在"

        # 检查航班是否存在
        if flight_id not in self.flights:
            return None, f"航班号 {flight_id} 不存在"

        flight = self.flights[flight_id]

        # 检查座位是否足够
        if flight.available_seats < ticket_count:
            return None, f"航班 {flight_id} 座位不足，当前可用座位数: {flight.available_seats}"

        # 生成订单号
        order_id = f"O{len(self.orders) + 1:04d}"

        # 获取当前时间
        order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 创建订单
        order = Order(order_id, customer_id, flight_id, ticket_count, order_time)
        self.orders[order_id] = order

        # 更新航班座位
        flight.available_seats -= ticket_count

        self.save_data()
        return order_id, f"订单 {order_id} 创建成功"

    def cancel_ticket(self, order_id):
        """退票"""
        # 检查订单是否存在
        if order_id not in self.orders:
            return False, f"订单号 {order_id} 不存在"

        order = self.orders[order_id]

        # 检查订单状态
        if order.status == "cancelled":
            return False, f"订单 {order_id} 已取消"

        # 更新订单状态
        order.status = "cancelled"

        # 更新航班座位
        flight_id = order.flight_id
        if flight_id in self.flights:
            flight = self.flights[flight_id]
            flight.available_seats += order.ticket_count
        else:
            print(f"航班号 {flight_id} 不存在，无法更新座位")

        self.save_data()
        return True, f"订单 {order_id} 已取消"

    def get_all_flights(self):
        """获取所有航班信息"""
        return list(self.flights.values())

    def get_all_orders(self):
        """获取所有订单信息"""
        return list(self.orders.values())

    def get_all_customers(self):
        """获取所有客户信息"""
        return list(self.customers.values())

    def get_customer_orders(self, customer_id):
        """获取指定客户的所有订单"""
        return [order for order_id, order in self.orders.items()
                if order.customer_id == customer_id]

    def get_flight_statistics(self):
        """获取航班统计信息"""
        cities = set()
        for flight in self.flights.values():
            cities.add(flight.departure_city)
            cities.add(flight.arrival_city)

        return {
            "total_flights": len(self.flights),
            "total_customers": len(self.customers),
            "total_orders": len([o for o in self.orders.values() if o.status == "active"]),
            "total_cities": len(cities),
            "average_discount": sum(f.discount for f in self.flights.values()) / len(
                self.flights) if self.flights else 0,
            "most_popular_departure": self._get_most_popular_city("departure"),
            "most_popular_arrival": self._get_most_popular_city("arrival")
        }

    def _get_most_popular_city(self, city_type):
        """获取最受欢迎的出发/到达城市"""
        city_count = defaultdict(int)
        for flight in self.flights.values():
            city = flight.departure_city if city_type == "departure" else flight.arrival_city
            city_count[city] += 1

        if not city_count:
            return None

        return max(city_count, key=city_count.get)


class AirlineTicketSystemGUI:
    """飞机订票系统图形界面"""

    def __init__(self, root):
        self.root = root
        self.root.title("飞机订票系统")
        self.root.geometry("1000x600")
        self.root.minsize(800, 500)

        self.system = AirlineTicketSystem()

        # 创建主框架
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # 创建左侧导航栏
        self.nav_frame = ttk.LabelFrame(self.main_frame, text="功能导航", padding="10")
        self.nav_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # 创建右侧内容区域
        self.content_frame = ttk.Frame(self.main_frame, padding="10")
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 创建导航按钮
        self.create_nav_buttons()

        # 初始化显示统计信息
        self.show_statistics()

    def create_nav_buttons(self):
        """创建导航按钮"""
        buttons = [
            ("航班管理", self.show_flight_management),
            ("客户管理", self.show_customer_management),
            ("订单管理", self.show_order_management),
            ("航班查询", self.show_flight_query),
            ("统计信息", self.show_statistics),
            ("加载示例数据", self.load_sample_data)
        ]

        for text, command in buttons:
            btn = ttk.Button(self.nav_frame, text=text, width=15, command=command)
            btn.pack(fill=tk.X, pady=5)

    def clear_content_frame(self):
        """清空内容区域"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_flight_management(self):
        """显示航班管理界面"""
        self.clear_content_frame()

        # 创建选项卡
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # 添加航班选项卡
        add_flight_frame = ttk.Frame(notebook, padding="10")
        notebook.add(add_flight_frame, text="添加航班")

        # 修改航班选项卡
        modify_flight_frame = ttk.Frame(notebook, padding="10")
        notebook.add(modify_flight_frame, text="修改航班")

        # 显示所有航班选项卡
        show_all_flights_frame = ttk.Frame(notebook, padding="10")
        notebook.add(show_all_flights_frame, text="所有航班")

        # 填充添加航班表单
        self.create_add_flight_form(add_flight_frame)

        # 填充修改航班表单
        self.create_modify_flight_form(modify_flight_frame)

        # 填充显示所有航班表格
        self.create_flights_table(show_all_flights_frame)

    def create_add_flight_form(self, parent):
        """创建添加航班表单"""
        # 创建输入框标签和输入框
        labels = ["航班号", "出发城市", "到达城市", "出发时间 (YYYY-MM-DD HH:MM)",
                  "到达时间 (YYYY-MM-DD HH:MM)", "票价", "折扣 (0.1-1.0)", "总座位数"]
        entries = []

        for i, label_text in enumerate(labels):
            ttk.Label(parent, text=label_text).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(parent, width=30)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries.append(entry)

        # 创建添加按钮
        def add_flight():
            values = [entry.get() for entry in entries]

            # 验证输入
            if not all(values):
                messagebox.showerror("错误", "所有字段均为必填项")
                return

            flight_id, departure_city, arrival_city, departure_time, arrival_time, price, discount, total_seats = values

            try:
                price = float(price)
                discount = float(discount)
                total_seats = int(total_seats)
            except ValueError:
                messagebox.showerror("错误", "票价、折扣和总座位数必须为数字")
                return

            success, message = self.system.add_flight(
                flight_id, departure_city, arrival_city,
                departure_time, arrival_time, price, discount, total_seats
            )

            if success:
                messagebox.showinfo("成功", message)
                for entry in entries:
                    entry.delete(0, tk.END)
                # 更新航班表格
                self.create_flights_table(self.content_frame.winfo_children()[0].winfo_children()[2])
            else:
                messagebox.showerror("失败", message)

        ttk.Button(parent, text="添加航班", command=add_flight).grid(row=len(labels), column=0, columnspan=2, pady=10)

    def create_modify_flight_form(self, parent):
        """创建修改航班表单"""
        # 航班号选择
        ttk.Label(parent, text="选择航班号:").grid(row=0, column=0, sticky=tk.W, pady=5)
        flight_id_var = tk.StringVar()
        flight_id_combo = ttk.Combobox(parent, textvariable=flight_id_var, width=27)
        flight_id_combo.grid(row=0, column=1, padx=5, pady=5)

        # 加载航班号
        def load_flight_ids():
            flight_ids = list(self.system.flights.keys())
            flight_id_combo['values'] = flight_ids
            if flight_ids:
                flight_id_combo.current(0)

        load_flight_ids()

        # 刷新按钮
        ttk.Button(parent, text="刷新航班列表", command=load_flight_ids).grid(row=0, column=2, padx=5, pady=5)

        # 创建输入框标签和输入框
        labels = ["出发城市", "到达城市", "出发时间 (YYYY-MM-DD HH:MM)",
                  "到达时间 (YYYY-MM-DD HH:MM)", "票价", "折扣 (0.1-1.0)", "总座位数"]
        entries = []
        entry_vars = [tk.StringVar() for _ in range(len(labels))]

        for i, label_text in enumerate(labels):
            ttk.Label(parent, text=label_text).grid(row=i + 1, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(parent, textvariable=entry_vars[i], width=30)
            entry.grid(row=i + 1, column=1, padx=5, pady=5)
            entries.append(entry)

        # 加载航班信息
        def load_flight_info():
            flight_id = flight_id_var.get()
            if not flight_id:
                return

            flight = self.system.query_flight_by_id(flight_id)
            if not flight:
                messagebox.showerror("错误", f"航班号 {flight_id} 不存在")
                return

            # 填充表单
            entry_vars[0].set(flight.departure_city)
            entry_vars[1].set(flight.arrival_city)
            entry_vars[2].set(flight.departure_time)
            entry_vars[3].set(flight.arrival_time)
            entry_vars[4].set(str(flight.price))
            entry_vars[5].set(str(flight.discount))
            entry_vars[6].set(str(flight.total_seats))

        ttk.Button(parent, text="加载航班信息", command=load_flight_info).grid(row=len(labels) + 1, column=0, pady=10)

        # 修改航班
        def modify_flight():
            flight_id = flight_id_var.get()
            if not flight_id:
                messagebox.showerror("错误", "请选择航班号")
                return

            values = [entry.get() for entry in entries]
            args = [v if v else None for v in values]

            # 转换数值类型
            if args[4]: args[4] = float(args[4])
            if args[5]: args[5] = float(args[5])
            if args[6]: args[6] = int(args[6])

            success, message = self.system.modify_flight(flight_id, *args)

            if success:
                messagebox.showinfo("成功", message)
                # 更新航班表格
                self.create_flights_table(self.content_frame.winfo_children()[0].winfo_children()[2])
            else:
                messagebox.showerror("失败", message)

        ttk.Button(parent, text="修改航班", command=modify_flight).grid(row=len(labels) + 1, column=1, pady=10)

    def create_flights_table(self, parent):
        """创建航班表格"""
        # 创建表格和滚动条
        columns = ("航班号", "出发城市", "到达城市", "出发时间", "到达时间", "票价", "折扣", "总座位数", "可用座位数")

        tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        # 设置列宽和列标题
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)

        # 填充数据
        flights = self.system.get_all_flights()
        for flight in flights:
            tree.insert("", tk.END, values=(
                flight.flight_id,
                flight.departure_city,
                flight.arrival_city,
                flight.departure_time,
                flight.arrival_time,
                flight.price,
                flight.discount,
                flight.total_seats,
                flight.available_seats
            ))

        # 布局
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def show_customer_management(self):
        """显示客户管理界面"""
        self.clear_content_frame()

        # 创建选项卡
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # 添加客户选项卡
        add_customer_frame = ttk.Frame(notebook, padding="10")
        notebook.add(add_customer_frame, text="添加客户")

        # 显示所有客户选项卡
        show_all_customers_frame = ttk.Frame(notebook, padding="10")
        notebook.add(show_all_customers_frame, text="所有客户")

        # 填充添加客户表单
        self.create_add_customer_form(add_customer_frame)

        # 填充显示所有客户表格
        self.create_customers_table(show_all_customers_frame)

    def create_add_customer_form(self, parent):
        """创建添加客户表单"""
        # 创建输入框标签和输入框
        labels = ["客户姓名", "证件号"]
        entries = []

        for i, label_text in enumerate(labels):
            ttk.Label(parent, text=label_text).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(parent, width=30)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries.append(entry)

        # 创建添加按钮
        def add_customer():
            name, id_number = [entry.get() for entry in entries]

            # 验证输入
            if not name or not id_number:
                messagebox.showerror("错误", "所有字段均为必填项")
                return

            customer_id, message = self.system.add_customer(name, id_number)

            if customer_id:
                messagebox.showinfo("成功", message)
                for entry in entries:
                    entry.delete(0, tk.END)
                # 更新客户表格
                self.create_customers_table(self.content_frame.winfo_children()[0].winfo_children()[1])
            else:
                messagebox.showerror("失败", message)

        ttk.Button(parent, text="添加客户", command=add_customer).grid(row=len(labels), column=0, columnspan=2, pady=10)

    def create_customers_table(self, parent):
        """创建客户表格"""
        # 创建表格和滚动条
        columns = ("客户ID", "姓名", "证件号", "有效订单数", "最近订单")

        tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        # 设置列宽和列标题
        for col in columns:
            tree.heading(col, text=col)
            if col == "最近订单":
                tree.column(col, width=200, anchor=tk.CENTER)
            else:
                tree.column(col, width=120, anchor=tk.CENTER)

        # 填充数据
        customers = self.system.get_all_customers()
        for customer in customers:
            # 获取订单数量
            orders = self.system.get_customer_orders(customer.customer_id)
            active_orders = [o for o in orders if o.status == "active"]
            order_count = len(active_orders)

            # 获取最近订单
            recent_order = None
            if active_orders:
                sorted_orders = sorted(active_orders, key=lambda x: x.order_time, reverse=True)
                recent_order = sorted_orders[0]
                flight = self.system.query_flight_by_id(recent_order.flight_id)
                if flight:
                    recent_order_info = f"{flight.flight_id} ({flight.departure_city}->{flight.arrival_city})"
                else:
                    recent_order_info = f"{recent_order.flight_id} (未知航班)"
            else:
                recent_order_info = "无"

            tree.insert("", tk.END, values=(
                customer.customer_id,
                customer.name,
                customer.id_number,
                order_count,
                recent_order_info
            ))

        # 布局
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def show_order_management(self):
        """显示订单管理界面"""
        self.clear_content_frame()

        # 创建选项卡
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # 订票选项卡
        book_ticket_frame = ttk.Frame(notebook, padding="10")
        notebook.add(book_ticket_frame, text="订票")

        # 退票选项卡
        cancel_ticket_frame = ttk.Frame(notebook, padding="10")
        notebook.add(cancel_ticket_frame, text="退票")

        # 显示所有订单选项卡
        show_all_orders_frame = ttk.Frame(notebook, padding="10")
        notebook.add(show_all_orders_frame, text="所有订单")

        # 填充订票表单
        self.create_book_ticket_form(book_ticket_frame)

        # 填充退票表单
        self.create_cancel_ticket_form(cancel_ticket_frame)

        # 填充显示所有订单表格
        self.create_orders_table(show_all_orders_frame)

    def create_book_ticket_form(self, parent):
        """创建订票表单"""
        # 客户ID选择
        ttk.Label(parent, text="选择客户ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        customer_id_var = tk.StringVar()
        customer_id_combo = ttk.Combobox(parent, textvariable=customer_id_var, width=27)
        customer_id_combo.grid(row=0, column=1, padx=5, pady=5)

        # 航班号选择
        ttk.Label(parent, text="选择航班号:").grid(row=1, column=0, sticky=tk.W, pady=5)
        flight_id_var = tk.StringVar()
        flight_id_combo = ttk.Combobox(parent, textvariable=flight_id_var, width=27)
        flight_id_combo.grid(row=1, column=1, padx=5, pady=5)

        # 票数
        ttk.Label(parent, text="订票数量:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ticket_count_var = tk.StringVar()
        ticket_count_entry = ttk.Entry(parent, textvariable=ticket_count_var, width=30)
        ticket_count_entry.grid(row=2, column=1, padx=5, pady=5)

        # 加载客户ID和航班号
        def load_data():
            customer_ids = list(self.system.customers.keys())
            customer_id_combo['values'] = customer_ids
            if customer_ids:
                customer_id_combo.current(0)

            flight_ids = list(self.system.flights.keys())
            flight_id_combo['values'] = flight_ids
            if flight_ids:
                flight_id_combo.current(0)

        load_data()

        # 刷新按钮
        ttk.Button(parent, text="刷新数据", command=load_data).grid(row=3, column=0, padx=5, pady=5)

        # 订票
        def book_ticket():
            customer_id = customer_id_var.get()
            flight_id = flight_id_var.get()
            try:
                ticket_count = int(ticket_count_var.get())
            except ValueError:
                messagebox.showerror("错误", "订票数量必须为整数")
                return

            if not customer_id or not flight_id or ticket_count <= 0:
                messagebox.showerror("错误", "请选择客户和航班，并输入正确的订票数量")
                return

            order_id, message = self.system.book_ticket(customer_id, flight_id, ticket_count)

            if order_id:
                messagebox.showinfo("成功", message)
                # 清空输入
                ticket_count_var.set("")
                # 更新订单表格
                self.create_orders_table(self.content_frame.winfo_children()[0].winfo_children()[2])
            else:
                messagebox.showerror("失败", message)

        ttk.Button(parent, text="确认订票", command=book_ticket).grid(row=3, column=1, padx=5, pady=5)

    def create_cancel_ticket_form(self, parent):
        """创建退票表单"""
        # 订单号选择
        ttk.Label(parent, text="选择订单号:").grid(row=0, column=0, sticky=tk.W, pady=5)
        order_id_var = tk.StringVar()
        order_id_combo = ttk.Combobox(parent, textvariable=order_id_var, width=27)
        order_id_combo.grid(row=0, column=1, padx=5, pady=5)

        # 加载订单号
        def load_order_ids():
            order_ids = [order_id for order_id, order in self.system.orders.items()
                         if order.status == "active"]
            order_id_combo['values'] = order_ids
            if order_ids:
                order_id_combo.current(0)

        load_order_ids()

        # 刷新按钮
        ttk.Button(parent, text="刷新订单列表", command=load_order_ids).grid(row=0, column=2, padx=5, pady=5)

        # 显示订单信息
        order_info_var = tk.StringVar()
        ttk.Label(parent, text="订单信息:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Label(parent, textvariable=order_info_var, wraplength=300).grid(row=1, column=1, padx=5, pady=5)

        # 加载订单信息
        def load_order_info():
            order_id = order_id_var.get()
            if not order_id:
                order_info_var.set("")
                return

            order = self.system.orders.get(order_id)
            if not order or order.status == "cancelled":
                order_info_var.set("订单不存在或已取消")
                return

            customer = self.system.customers.get(order.customer_id)
            flight = self.system.flights.get(order.flight_id)

            info = f"订单号: {order_id}\n"
            info += f"客户: {customer.name if customer else '未知'}\n"
            info += f"航班: {flight.flight_id if flight else '未知'} ({flight.departure_city} -> {flight.arrival_city}  时间: {flight.departure_time})" if flight else "未知航班\n"
            info += f"票数: {order.ticket_count}\n"
            info += f"订单时间: {order.order_time}\n"
            info += f"状态: {'有效' if order.status == 'active' else '已取消'}"

            order_info_var.set(info)

        ttk.Button(parent, text="加载订单信息", command=load_order_info).grid(row=2, column=0, pady=10)

        # 退票
        def cancel_ticket():
            order_id = order_id_var.get()
            if not order_id:
                messagebox.showerror("错误", "请选择订单号")
                return

            success, message = self.system.cancel_ticket(order_id)

            if success:
                messagebox.showinfo("成功", message)
                load_order_ids()  # 刷新订单列表
                order_info_var.set("")  # 清空订单信息
                # 更新订单表格
                self.create_orders_table(self.content_frame.winfo_children()[0].winfo_children()[2])
            else:
                messagebox.showerror("失败", message)

        ttk.Button(parent, text="确认退票", command=cancel_ticket).grid(row=2, column=1, pady=10)

    def create_orders_table(self, parent):
        """创建订单表格"""
        # 创建表格和滚动条
        columns = (
        "订单号", "客户ID", "客户姓名", "航班号", "出发城市", "到达城市", "出发时间", "票数", "订单时间", "状态")

        tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        # 设置列宽和列标题
        for col in columns:
            tree.heading(col, text=col)
            if col == "订单时间":
                tree.column(col, width=120, anchor=tk.CENTER)
            else:
                tree.column(col, width=100, anchor=tk.CENTER)

        # 填充数据
        orders = self.system.get_all_orders()
        for order in orders:
            customer = self.system.customers.get(order.customer_id)
            flight = self.system.flights.get(order.flight_id)

            customer_name = customer.name if customer else "未知"
            departure_city = flight.departure_city if flight else "未知"
            arrival_city = flight.arrival_city if flight else "未知"
            departure_time = flight.departure_time if flight else "未知"

            status = "有效" if order.status == "active" else "已取消"
            status_color = "green" if order.status == "active" else "red"

            tree.insert("", tk.END, values=(
                order.order_id,
                order.customer_id,
                customer_name,
                order.flight_id,
                departure_city,
                arrival_city,
                departure_time,
                order.ticket_count,
                order.order_time,
                status
            ), tags=(status,))

        # 设置状态颜色
        tree.tag_configure("有效", foreground="green")
        tree.tag_configure("已取消", foreground="red")

        # 布局
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def show_flight_query(self):
        """显示航班查询界面"""
        self.clear_content_frame()

        # 创建选项卡
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # 按航班号查询选项卡
        query_by_id_frame = ttk.Frame(notebook, padding="10")
        notebook.add(query_by_id_frame, text="按航班号查询")

        # 按路线查询选项卡
        query_by_route_frame = ttk.Frame(notebook, padding="10")
        notebook.add(query_by_route_frame, text="按路线查询")

        # 多条件查询选项卡
        query_by_multiple_frame = ttk.Frame(notebook, padding="10")
        notebook.add(query_by_multiple_frame, text="多条件查询")

        # 填充按航班号查询表单
        self.create_query_by_id_form(query_by_id_frame)

        # 填充按路线查询表单
        self.create_query_by_route_form(query_by_route_frame)

        # 填充多条件查询表单
        self.create_query_by_multiple_form(query_by_multiple_frame)

    def create_query_by_id_form(self, parent):
        """创建按航班号查询表单"""
        # 航班号输入
        ttk.Label(parent, text="航班号:").grid(row=0, column=0, sticky=tk.W, pady=5)
        flight_id_var = tk.StringVar()
        flight_id_entry = ttk.Entry(parent, textvariable=flight_id_var, width=30)
        flight_id_entry.grid(row=0, column=1, padx=5, pady=5)

        # 查询结果显示
        result_text = tk.Text(parent, height=15, width=70, wrap=tk.WORD)
        result_text.grid(row=1, column=0, columnspan=2, padx=5, pady=5)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=result_text.yview)
        scrollbar.grid(row=1, column=2, sticky=tk.NS)
        result_text.configure(yscroll=scrollbar.set)

        # 查询按钮
        def query_flight():
            flight_id = flight_id_var.get()
            if not flight_id:
                messagebox.showerror("错误", "请输入航班号")
                return

            flight = self.system.query_flight_by_id(flight_id)
            result_text.delete(1.0, tk.END)

            if flight:
                result_text.insert(tk.END, f"航班号: {flight.flight_id}\n")
                result_text.insert(tk.END, f"出发城市: {flight.departure_city}\n")
                result_text.insert(tk.END, f"到达城市: {flight.arrival_city}\n")
                result_text.insert(tk.END, f"出发时间: {flight.departure_time}\n")
                result_text.insert(tk.END, f"到达时间: {flight.arrival_time}\n")
                result_text.insert(tk.END, f"原价: {flight.price}\n")
                result_text.insert(tk.END, f"折扣: {flight.discount * 10}折\n")
                result_text.insert(tk.END, f"折后价: {flight.price * flight.discount}\n")
                result_text.insert(tk.END, f"总座位数: {flight.total_seats}\n")
                result_text.insert(tk.END, f"可用座位数: {flight.available_seats}\n")
                result_text.insert(tk.END, f"是否满仓: {'是' if flight.available_seats == 0 else '否'}\n")
            else:
                result_text.insert(tk.END, f"未找到航班号为 {flight_id} 的航班")

        ttk.Button(parent, text="查询", command=query_flight).grid(row=2, column=0, columnspan=2, pady=10)

    def create_query_by_route_form(self, parent):
        """创建按路线查询表单"""
        # 出发城市输入
        ttk.Label(parent, text="出发城市:").grid(row=0, column=0, sticky=tk.W, pady=5)
        departure_city_var = tk.StringVar()
        departure_city_entry = ttk.Entry(parent, textvariable=departure_city_var, width=30)
        departure_city_entry.grid(row=0, column=1, padx=5, pady=5)

        # 到达城市输入
        ttk.Label(parent, text="到达城市:").grid(row=1, column=0, sticky=tk.W, pady=5)
        arrival_city_var = tk.StringVar()
        arrival_city_entry = ttk.Entry(parent, textvariable=arrival_city_var, width=30)
        arrival_city_entry.grid(row=1, column=1, padx=5, pady=5)

        # 查询结果表格
        columns = ("航班号", "出发时间", "到达时间", "票价", "折扣", "可用座位数")

        tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        # 设置列宽和列标题
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor=tk.CENTER)

        # 查询按钮
        def query_flights():
            departure_city = departure_city_var.get()
            arrival_city = arrival_city_var.get()

            if not departure_city or not arrival_city:
                messagebox.showerror("错误", "请输入出发城市和到达城市")
                return

            # 清空表格
            for item in tree.get_children():
                tree.delete(item)

            flights = self.system.query_flights_by_route(departure_city, arrival_city)

            if not flights:
                messagebox.showinfo("提示", f"没有从 {departure_city} 到 {arrival_city} 的航班")
                return

            for flight in flights:
                tree.insert("", tk.END, values=(
                    flight.flight_id,
                    flight.departure_time,
                    flight.arrival_time,
                    flight.price * flight.discount,
                    flight.discount * 10,
                    flight.available_seats
                ))

        # 布局
        tree.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky=tk.NSEW)
        scrollbar.grid(row=2, column=2, sticky=tk.NS)
        ttk.Button(parent, text="查询", command=query_flights).grid(row=3, column=0, columnspan=2, pady=10)

        # 设置表格列宽随窗口变化
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        parent.grid_rowconfigure(2, weight=1)

    def create_query_by_multiple_form(self, parent):
        """创建多条件查询表单"""
        # 创建输入框标签和输入框
        labels = ["出发城市", "到达城市", "最低票价", "最高票价",
                  "最低折扣 (0.1-1.0)", "最高折扣 (0.1-1.0)",
                  "至少可用座位数", "出发日期 (YYYY-MM-DD)"]
        entries = []
        entry_vars = [tk.StringVar() for _ in range(len(labels))]

        for i, label_text in enumerate(labels):
            ttk.Label(parent, text=label_text).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(parent, textvariable=entry_vars[i], width=30)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries.append(entry)

        # 查询结果表格
        columns = ("航班号", "出发城市", "到达城市", "出发时间", "到达时间", "票价", "折扣", "可用座位数")

        tree = ttk.Treeview(parent, columns=columns, show="headings", height=8)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        # 设置列宽和列标题
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)

        # 查询按钮
        def query_flights():
            # 构建查询参数
            kwargs = {}
            if entry_vars[0].get(): kwargs['departure_city'] = entry_vars[0].get()
            if entry_vars[1].get(): kwargs['arrival_city'] = entry_vars[1].get()
            if entry_vars[2].get(): kwargs['min_price'] = float(entry_vars[2].get())
            if entry_vars[3].get(): kwargs['max_price'] = float(entry_vars[3].get())
            if entry_vars[4].get(): kwargs['min_discount'] = float(entry_vars[4].get())
            if entry_vars[5].get(): kwargs['max_discount'] = float(entry_vars[5].get())
            if entry_vars[6].get(): kwargs['available_seats'] = int(entry_vars[6].get())
            if entry_vars[7].get(): kwargs['departure_date'] = entry_vars[7].get()

            # 清空表格
            for item in tree.get_children():
                tree.delete(item)

            flights = self.system.query_flights_by_multiple_conditions(**kwargs)

            if not flights:
                messagebox.showinfo("提示", "没有符合条件的航班")
                return

            for flight in flights:
                tree.insert("", tk.END, values=(
                    flight.flight_id,
                    flight.departure_city,
                    flight.arrival_city,
                    flight.departure_time,
                    flight.arrival_time,
                    flight.price * flight.discount,
                    flight.discount * 10,
                    flight.available_seats
                ))

        # 布局
        tree.grid(row=len(labels), column=0, columnspan=2, padx=5, pady=5, sticky=tk.NSEW)
        scrollbar.grid(row=len(labels), column=2, sticky=tk.NS)
        ttk.Button(parent, text="查询", command=query_flights).grid(row=len(labels) + 1, column=0, columnspan=2,
                                                                    pady=10)

        # 设置表格列宽随窗口变化
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        parent.grid_rowconfigure(len(labels), weight=1)

    def show_statistics(self):
        """显示统计信息"""
        self.clear_content_frame()

        # 创建选项卡
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # 统计数据选项卡
        stats_data_frame = ttk.Frame(notebook, padding="10")
        notebook.add(stats_data_frame, text="统计数据")

        # 图表选项卡
        charts_frame = ttk.Frame(notebook, padding="10")
        notebook.add(charts_frame, text="图表")

        # 填充统计数据
        self.create_statistics_data_frame(stats_data_frame)

        # 填充图表
        self.create_charts_frame(charts_frame)

    def create_statistics_data_frame(self, parent):
        """创建统计数据框架"""
        # 获取统计信息
        stats = self.system.get_flight_statistics()

        # 创建统计信息标签
        labels = [
            f"总航班数: {stats['total_flights']}",
            f"总客户数: {stats['total_customers']}",
            f"总有效订单数: {stats['total_orders']}",
            f"覆盖城市数: {stats['total_cities']}",
            f"平均折扣: {stats['average_discount'] * 10:.1f}折",
            f"最热门出发城市: {stats['most_popular_departure']}",
            f"最热门到达城市: {stats['most_popular_arrival']}"
        ]

        # 显示统计信息
        for i, label_text in enumerate(labels):
            ttk.Label(parent, text=label_text, font=("Arial", 12)).pack(anchor=tk.W, pady=10)

        # 显示座位利用率
        if self.system.flights:
            total_seats = sum(f.total_seats for f in self.system.flights.values())
            available_seats = sum(f.available_seats for f in self.system.flights.values())
            occupied_seats = total_seats - available_seats
            utilization_rate = occupied_seats / total_seats * 100

            ttk.Label(parent, text=f"座位利用率: {utilization_rate:.2f}%", font=("Arial", 12)).pack(anchor=tk.W,
                                                                                                    pady=10)

            # 创建进度条
            style = ttk.Style()
            style.configure("green.Horizontal.TProgressbar", foreground='green', background='green')
            progress = ttk.Progressbar(parent, orient=tk.HORIZONTAL, length=300, mode='determinate',
                                       style="green.Horizontal.TProgressbar")
            progress['value'] = utilization_rate
            progress.pack(anchor=tk.W, pady=5)

    def create_charts_frame(self, parent):
        """创建图表框架"""
        # 创建一个框架来放置图表
        chart_frame = ttk.Frame(parent)
        chart_frame.pack(fill=tk.BOTH, expand=True)

        # 创建图表
        self.create_flight_chart(chart_frame)
        self.create_city_chart(chart_frame)

    def create_flight_chart(self, parent):
        """创建航班图表"""
        # 获取数据
        flights = self.system.get_all_flights()
        if not flights:
            return

        # 按出发城市分组
        city_flight_counts = defaultdict(int)
        for flight in flights:
            city_flight_counts[flight.departure_city] += 1

        cities = list(city_flight_counts.keys())
        counts = list(city_flight_counts.values())

        # 创建图表
        fig = Figure(figsize=(5, 4), dpi=100)
        ax = fig.add_subplot(111)
        ax.bar(cities, counts)
        ax.set_xlabel('出发城市')
        ax.set_ylabel('航班数量')
        ax.set_title('各城市出发航班数量')
        fig.tight_layout()

        # 将图表嵌入到Tkinter窗口
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

    def create_city_chart(self, parent):
        """创建城市图表"""
        # 获取数据
        flights = self.system.get_all_flights()
        if not flights:
            return

        # 计算城市间航班数量
        city_pairs = defaultdict(int)
        for flight in flights:
            pair = f"{flight.departure_city}->{flight.arrival_city}"
            city_pairs[pair] += 1

        # 取前5个城市对
        top_pairs = sorted(city_pairs.items(), key=lambda x: x[1], reverse=True)[:5]

        pairs = [pair for pair, _ in top_pairs]
        counts = [count for _, count in top_pairs]

        # 创建图表
        fig = Figure(figsize=(5, 4), dpi=100)
        ax = fig.add_subplot(111)
        ax.pie(counts, labels=pairs, autopct='%1.1f%%', startangle=90)
        ax.axis('equal')
        ax.set_title('最繁忙的航线')
        fig.tight_layout()

        # 将图表嵌入到Tkinter窗口
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

    def load_sample_data(self):
        """加载示例数据"""
        if messagebox.askyesno("确认", "确定要加载示例数据吗？现有数据可能会被覆盖。"):
            # 保存当前数据
            backup_files = {
                "flights": self.system.flights_file + ".bak",
                "customers": self.system.customers_file + ".bak",
                "orders": self.system.orders_file + ".bak"
            }

            # 备份现有文件
            try:
                if os.path.exists(self.system.flights_file):
                    shutil.copy2(self.system.flights_file, backup_files["flights"])
                if os.path.exists(self.system.customers_file):
                    shutil.copy2(self.system.customers_file, backup_files["customers"])
                if os.path.exists(self.system.orders_file):
                    shutil.copy2(self.system.orders_file, backup_files["orders"])
            except Exception as e:
                messagebox.showerror("错误", f"备份文件失败: {e}")
                return

            # 加载示例数据（修改这里）
            load_sample_data(self.system)  # 正确调用独立函数

            # 刷新界面
            if hasattr(self, 'current_view') and self.current_view == "statistics":
                self.show_statistics()
            elif hasattr(self, 'current_view') and self.current_view == "flights":
                self.show_flight_management()
            elif hasattr(self, 'current_view') and self.current_view == "customers":
                self.show_customer_management()
            elif hasattr(self, 'current_view') and self.current_view == "orders":
                self.show_order_management()

            messagebox.showinfo("成功", "示例数据加载成功！")


def load_sample_data(system):
    """加载示例数据到系统中"""
    # 清空现有数据
    system.flights.clear()
    system.customers.clear()
    system.orders.clear()

    # 添加示例航班数据
    sample_flights = [
        ("CA1234", "北京", "上海", "2025-07-01 08:30", "2025-07-01 10:50", 1200.0, 0.9, 150),
        ("MU2345", "上海", "广州", "2025-07-01 12:15", "2025-07-01 14:30", 1100.0, 0.85, 180),
        ("CZ3456", "广州", "深圳", "2025-07-01 15:40", "2025-07-01 16:50", 300.0, 0.95, 100),
        ("HU4567", "深圳", "北京", "2025-07-01 19:20", "2025-07-01 22:00", 1500.0, 0.8, 120),
        ("CA5678", "北京", "成都", "2025-07-02 09:10", "2025-07-02 12:00", 1300.0, 0.9, 150),
        ("MU6789", "成都", "上海", "2025-07-02 13:45", "2025-07-02 16:30", 1250.0, 0.85, 160),
        ("CZ7890", "上海", "杭州", "2025-07-02 17:20", "2025-07-02 18:30", 280.0, 0.9, 90),
        ("HU8901", "杭州", "广州", "2025-07-02 20:15", "2025-07-02 22:45", 1050.0, 0.8, 110),
        ("CA9012", "广州", "重庆", "2025-07-03 08:40", "2025-07-03 11:00", 950.0, 0.85, 140),
        ("MU0123", "重庆", "北京", "2025-07-03 13:25", "2025-07-03 16:10", 1400.0, 0.9, 130)
    ]

    for flight_data in sample_flights:
        system.add_flight(*flight_data)

    # 添加示例客户数据
    sample_customers = [
        ("张三", "110101199001011234"),
        ("李四", "310101199102022345"),
        ("王五", "440101199203033456"),
        ("赵六", "510101199304044567"),
        ("钱七", "330101199405055678")
    ]

    for customer_data in sample_customers:
        system.add_customer(*customer_data)

    # 添加示例订单数据
    sample_orders = [
        ("C0001", "CA1234", 2, "2025-06-20 10:30:45"),
        ("C0002", "MU2345", 1, "2025-06-21 14:15:20"),
        ("C0003", "CZ3456", 3, "2025-06-22 09:45:10"),
        ("C0001", "HU4567", 1, "2025-06-23 16:20:30"),
        ("C0004", "CA5678", 2, "2025-06-24 11:10:15")
    ]

    for i, order_data in enumerate(sample_orders):
        customer_id, flight_id, ticket_count, order_time = order_data
        order_id = f"O{i + 1:04d}"
        order = Order(order_id, customer_id, flight_id, ticket_count, order_time)
        system.orders[order_id] = order

        # 更新航班座位
        if flight_id in system.flights:
            flight = system.flights[flight_id]
            flight.available_seats -= ticket_count

    # 保存数据
    system.save_data()
if __name__ == "__main__":
    root = tk.Tk()
    app = AirlineTicketSystemGUI(root)
    root.mainloop()