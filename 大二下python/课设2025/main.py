import json
import os
from datetime import datetime
import shutil
from collections import defaultdict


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
            print(f"航班号 {flight_id} 已存在")
            return False

        # 检查时间格式
        try:
            datetime.strptime(departure_time, "%Y-%m-%d %H:%M")
            datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
        except ValueError:
            print("时间格式不正确，应为YYYY-MM-DD HH:MM")
            return False

        flight = Flight(flight_id, departure_city, arrival_city, departure_time, arrival_time,
                        price, discount, total_seats, total_seats)
        self.flights[flight_id] = flight
        self.save_data()
        print(f"航班 {flight_id} 添加成功")
        return True

    def modify_flight(self, flight_id, departure_city=None, arrival_city=None,
                      departure_time=None, arrival_time=None, price=None,
                      discount=None, total_seats=None):
        """修改航班信息"""
        if flight_id not in self.flights:
            print(f"航班号 {flight_id} 不存在")
            return False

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
                print("时间格式不正确，应为YYYY-MM-DD HH:MM")
                return False
        if arrival_time is not None:
            try:
                datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
                flight.arrival_time = arrival_time
            except ValueError:
                print("时间格式不正确，应为YYYY-MM-DD HH:MM")
                return False
        if price is not None:
            flight.price = price
        if discount is not None:
            flight.discount = discount
        if total_seats is not None:
            # 调整总座位数时，需要考虑已售座位
            if total_seats < flight.total_seats - flight.available_seats:
                print(f"总座位数不能小于已售座位数 {flight.total_seats - flight.available_seats}")
                return False
            flight.total_seats = total_seats
            # 重新计算可用座位数
            flight.available_seats = total_seats - (flight.total_seats - flight.available_seats)

        self.save_data()
        print(f"航班 {flight_id} 信息更新成功")
        return True

    def query_flight_by_id(self, flight_id):
        """通过航班号查询航班"""
        if flight_id not in self.flights:
            print(f"航班号 {flight_id} 不存在")
            return None

        flight = self.flights[flight_id]
        print(f"航班号: {flight.flight_id}")
        print(f"出发城市: {flight.departure_city}")
        print(f"到达城市: {flight.arrival_city}")
        print(f"出发时间: {flight.departure_time}")
        print(f"到达时间: {flight.arrival_time}")
        print(f"票价: {flight.price}")
        print(f"折扣: {flight.discount * 10}折")
        print(f"总座位数: {flight.total_seats}")
        print(f"可用座位数: {flight.available_seats}")
        print(f"是否满仓: {'是' if flight.available_seats == 0 else '否'}")

        return flight

    def query_flights_by_route(self, departure_city, arrival_city):
        """通过出发和到达城市查询航班"""
        result = []
        for flight_id, flight in self.flights.items():
            if flight.departure_city == departure_city and flight.arrival_city == arrival_city:
                result.append(flight)

        if not result:
            print(f"没有从 {departure_city} 到 {arrival_city} 的航班")
            return []

        print(f"从 {departure_city} 到 {arrival_city} 的航班:")
        for flight in result:
            print(f"\n航班号: {flight.flight_id}")
            print(f"出发时间: {flight.departure_time}")
            print(f"到达时间: {flight.arrival_time}")
            print(f"票价: {flight.price * flight.discount}")
            print(f"可用座位数: {flight.available_seats}")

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

        if not result:
            print("没有符合条件的航班")
            return []

        print("符合条件的航班:")
        for flight in result:
            print(f"\n航班号: {flight.flight_id}")
            print(f"出发城市: {flight.departure_city}")
            print(f"到达城市: {flight.arrival_city}")
            print(f"出发时间: {flight.departure_time}")
            print(f"到达时间: {flight.arrival_time}")
            print(f"票价: {flight.price * flight.discount}")
            print(f"可用座位数: {flight.available_seats}")

        return result

    def add_customer(self, name, id_number):
        """添加客户"""
        # 检查证件号是否已存在
        for customer_id, customer in self.customers.items():
            if customer.id_number == id_number:
                print(f"证件号 {id_number} 已存在，客户ID为 {customer_id}")
                return None

        # 生成客户ID
        customer_id = f"C{len(self.customers) + 1:04d}"

        customer = Customer(customer_id, name, id_number)
        self.customers[customer_id] = customer
        self.save_data()
        print(f"客户 {customer_id} 添加成功")
        return customer_id

    def book_ticket(self, customer_id, flight_id, ticket_count):
        """订票"""
        # 检查客户是否存在
        if customer_id not in self.customers:
            print(f"客户ID {customer_id} 不存在")
            return None

        # 检查航班是否存在
        if flight_id not in self.flights:
            print(f"航班号 {flight_id} 不存在")
            return None

        flight = self.flights[flight_id]

        # 检查座位是否足够
        if flight.available_seats < ticket_count:
            print(f"航班 {flight_id} 座位不足，当前可用座位数: {flight.available_seats}")
            # 提供可选航班
            print("以下是其他可选航班:")
            alternative_flights = self.query_flights_by_route(flight.departure_city, flight.arrival_city)
            return None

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
        print(f"订单 {order_id} 创建成功")
        return order_id

    def cancel_ticket(self, order_id):
        """退票"""
        # 检查订单是否存在
        if order_id not in self.orders:
            print(f"订单号 {order_id} 不存在")
            return False

        order = self.orders[order_id]

        # 检查订单状态
        if order.status == "cancelled":
            print(f"订单 {order_id} 已取消")
            return False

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
        print(f"订单 {order_id} 已取消")
        return True

    def display_all_flights(self):
        """显示所有航班信息"""
        if not self.flights:
            print("没有航班信息")
            return

        print("所有航班信息:")
        for flight_id, flight in self.flights.items():
            print(f"\n航班号: {flight_id}")
            print(f"出发城市: {flight.departure_city}")
            print(f"到达城市: {flight.arrival_city}")
            print(f"出发时间: {flight.departure_time}")
            print(f"到达时间: {flight.arrival_time}")
            print(f"票价: {flight.price * flight.discount}")
            print(f"可用座位数: {flight.available_seats}/{flight.total_seats}")

    def display_all_orders(self):
        """显示所有订单信息"""
        if not self.orders:
            print("没有订单信息")
            return

        print("所有订单信息:")
        for order_id, order in self.orders.items():
            flight = self.flights.get(order.flight_id, None)
            customer = self.customers.get(order.customer_id, None)

            print(f"\n订单号: {order_id}")
            print(f"客户: {customer.name if customer else '未知'}")
            print(
                f"航班: {flight.flight_id if flight else '未知'} ({flight.departure_city} -> {flight.arrival_city}  时间: {flight.departure_time})" if flight else "未知航班")
            print(f"票数: {order.ticket_count}")
            print(f"订单时间: {order.order_time}")
            print(f"状态: {'有效' if order.status == 'active' else '已取消'}")

    def display_all_customers(self):
        """显示所有客户信息"""
        if not self.customers:
            print("没有客户信息")
            return

        print("所有客户信息:")
        for customer_id, customer in self.customers.items():
            print(f"\n客户ID: {customer_id}")
            print(f"姓名: {customer.name}")
            print(f"证件号: {customer.id_number}")

            # 显示该客户的订单数量
            customer_orders = [order for order_id, order in self.orders.items()
                               if order.customer_id == customer_id and order.status == "active"]

            print(f"有效订单数: {len(customer_orders)}")

            # 显示客户最近的订单
            if customer_orders:
                # 按订单时间排序
                sorted_orders = sorted(customer_orders, key=lambda x: x.order_time, reverse=True)
                recent_order = sorted_orders[0]
                flight = self.flights.get(recent_order.flight_id, None)

                print("最近订单:")
                print(f"  订单号: {recent_order.order_id}")
                print(
                    f"  航班: {flight.flight_id if flight else '未知'} ({flight.departure_city} -> {flight.arrival_city}  时间: {flight.departure_time})" if flight else "未知航班")
                print(f"  票数: {recent_order.ticket_count}")
                print(f"  订单时间: {recent_order.order_time}")


# 示例航班数据
sample_flights = [
    {
        "flight_id": "CA1234",
        "departure_city": "北京",
        "arrival_city": "上海",
        "departure_time": "2025-07-01 08:30",
        "arrival_time": "2025-07-01 10:50",
        "price": 1200.0,
        "discount": 0.9,
        "total_seats": 150,
        "available_seats": 120
    },
    {
        "flight_id": "MU2345",
        "departure_city": "上海",
        "arrival_city": "广州",
        "departure_time": "2025-07-01 12:15",
        "arrival_time": "2025-07-01 14:30",
        "price": 1500.0,
        "discount": 0.85,
        "total_seats": 180,
        "available_seats": 90
    },
    {
        "flight_id": "CZ3456",
        "departure_city": "广州",
        "arrival_city": "深圳",
        "departure_time": "2025-07-01 15:40",
        "arrival_time": "2025-07-01 16:30",
        "price": 800.0,
        "discount": 0.95,
        "total_seats": 120,
        "available_seats": 100
    },
    {
        "flight_id": "HU4567",
        "departure_city": "深圳",
        "arrival_city": "北京",
        "departure_time": "2025-07-01 18:20",
        "arrival_time": "2025-07-01 21:00",
        "price": 1800.0,
        "discount": 0.8,
        "total_seats": 200,
        "available_seats": 150
    },
    {
        "flight_id": "CA5678",
        "departure_city": "北京",
        "arrival_city": "成都",
        "departure_time": "2025-07-02 09:10",
        "arrival_time": "2025-07-02 11:50",
        "price": 1600.0,
        "discount": 0.88,
        "total_seats": 160,
        "available_seats": 130
    },
    {
        "flight_id": "MU6789",
        "departure_city": "成都",
        "arrival_city": "上海",
        "departure_time": "2025-07-02 13:30",
        "arrival_time": "2025-07-02 16:00",
        "price": 1400.0,
        "discount": 0.92,
        "total_seats": 170,
        "available_seats": 140
    },
    {
        "flight_id": "CZ7890",
        "departure_city": "上海",
        "arrival_city": "杭州",
        "departure_time": "2025-07-02 17:45",
        "arrival_time": "2025-07-02 18:45",
        "price": 600.0,
        "discount": 0.95,
        "total_seats": 100,
        "available_seats": 80
    },
    {
        "flight_id": "HU8901",
        "departure_city": "杭州",
        "arrival_city": "深圳",
        "departure_time": "2025-07-02 20:15",
        "arrival_time": "2025-07-02 22:30",
        "price": 1300.0,
        "discount": 0.87,
        "total_seats": 150,
        "available_seats": 110
    },
    {
        "flight_id": "CA9012",
        "departure_city": "深圳",
        "arrival_city": "重庆",
        "departure_time": "2025-07-03 10:30",
        "arrival_time": "2025-07-03 12:30",
        "price": 1200.0,
        "discount": 0.9,
        "total_seats": 160,
        "available_seats": 140
    },
    {
        "flight_id": "MU0123",
        "departure_city": "重庆",
        "arrival_city": "北京",
        "departure_time": "2025-07-03 14:45",
        "arrival_time": "2025-07-03 17:30",
        "price": 1700.0,
        "discount": 0.85,
        "total_seats": 180,
        "available_seats": 150
    }
]

# 示例客户数据
sample_customers = [
    {
        "name": "张三",
        "id_number": "110101199001011234"
    },
    {
        "name": "李四",
        "id_number": "310101199102025678"
    },
    {
        "name": "王五",
        "id_number": "440101199203039012"
    },
    {
        "name": "赵六",
        "id_number": "510101199304043456"
    },
    {
        "name": "钱七",
        "id_number": "330101199405057890"
    }
]

# 示例订单数据
sample_orders = [
    {
        "order_id": "O0001",
        "customer_id": "C0001",
        "flight_id": "CA1234",
        "ticket_count": 2,
        "order_time": "2025-06-20 10:30:45",
        "status": "active"
    },
    {
        "order_id": "O0002",
        "customer_id": "C0002",
        "flight_id": "MU2345",
        "ticket_count": 1,
        "order_time": "2025-06-21 14:15:20",
        "status": "active"
    },
    {
        "order_id": "O0003",
        "customer_id": "C0003",
        "flight_id": "CZ3456",
        "ticket_count": 3,
        "order_time": "2025-06-22 09:45:10",
        "status": "active"
    },
    {
        "order_id": "O0004",
        "customer_id": "C0001",
        "flight_id": "HU4567",
        "ticket_count": 1,
        "order_time": "2025-06-23 16:20:30",
        "status": "active"
    },
    {
        "order_id": "O0005",
        "customer_id": "C0004",
        "flight_id": "CA5678",
        "ticket_count": 2,
        "order_time": "2025-06-24 11:05:45",
        "status": "active"
    }
]


# 加载示例数据的函数
def load_sample_data(system):
    """加载示例数据到系统中"""
    # 添加航班
    for flight_data in sample_flights:
        system.add_flight(
            flight_data["flight_id"],
            flight_data["departure_city"],
            flight_data["arrival_city"],
            flight_data["departure_time"],
            flight_data["arrival_time"],
            flight_data["price"],
            flight_data["discount"],
            flight_data["total_seats"]
        )

    # 添加客户
    for customer_data in sample_customers:
        system.add_customer(
            customer_data["name"],
            customer_data["id_number"]
        )

    # 添加订单
    for order_data in sample_orders:
        # 先确保航班和客户存在
        if order_data["flight_id"] in system.flights and order_data["customer_id"] in system.customers:
            order = Order(
                order_data["order_id"],
                order_data["customer_id"],
                order_data["flight_id"],
                order_data["ticket_count"],
                order_data["order_time"]
            )
            order.status = order_data["status"]
            system.orders[order.order_id] = order

            # 更新航班座位
            if order.status == "active":
                flight = system.flights[order.flight_id]
                flight.available_seats -= order.ticket_count

    system.save_data()  # 保存所有数据

    print("\n示例数据加载完成！")
    print(f"已添加 {len(sample_flights)} 个航班")
    print(f"已添加 {len(sample_customers)} 个客户")
    print(f"已添加 {len(sample_orders)} 个订单")


def main():
    """主函数，程序入口"""
    print("欢迎使用飞机订票系统")
    system = AirlineTicketSystem()

    # 询问是否加载示例数据
    load_sample = input("是否加载示例数据？(y/n): ").lower()
    if load_sample == 'y':
        load_sample_data(system)

    while True:
        print("\n请选择操作:")
        print("1. 添加航班")
        print("2. 修改航班信息")
        print("3. 通过航班号查询航班")
        print("4. 通过出发和到达城市查询航班")
        print("5. 多条件查询航班")
        print("6. 添加客户")
        print("7. 订票")
        print("8. 退票")
        print("9. 显示所有航班")
        print("10. 显示所有订单")
        print("11. 显示所有客户信息")  # 修改功能名称
        print("0. 退出系统")

        choice = input("请输入选择: ")

        if choice == "1":
            flight_id = input("请输入航班号: ")
            departure_city = input("请输入出发城市: ")
            arrival_city = input("请输入到达城市: ")
            departure_time = input("请输入出发时间 (YYYY-MM-DD HH:MM): ")
            arrival_time = input("请输入到达时间 (YYYY-MM-DD HH:MM): ")
            price = float(input("请输入票价: "))
            discount = float(input("请输入折扣 (0.1-1.0): "))
            total_seats = int(input("请输入总座位数: "))

            system.add_flight(flight_id, departure_city, arrival_city,
                              departure_time, arrival_time, price, discount, total_seats)

        elif choice == "2":
            flight_id = input("请输入要修改的航班号: ")
            print("(留空则不修改)")
            departure_city = input("请输入新的出发城市: ") or None
            arrival_city = input("请输入新的到达城市: ") or None
            departure_time = input("请输入新的出发时间 (YYYY-MM-DD HH:MM): ") or None
            arrival_time = input("请输入新的到达时间 (YYYY-MM-DD HH:MM): ") or None
            price = input("请输入新的票价: ")
            price = float(price) if price else None
            discount = input("请输入新的折扣 (0.1-1.0): ")
            discount = float(discount) if discount else None
            total_seats = input("请输入新的总座位数: ")
            total_seats = int(total_seats) if total_seats else None

            system.modify_flight(flight_id, departure_city, arrival_city,
                                 departure_time, arrival_time, price, discount, total_seats)

        elif choice == "3":
            flight_id = input("请输入航班号: ")
            system.query_flight_by_id(flight_id)


        # ... 上接之前代码 ...

        elif choice == "4":

            departure_city = input("请输入出发城市: ")

            arrival_city = input("请输入到达城市: ")

            system.query_flights_by_route(departure_city, arrival_city)


        elif choice == "5":

            print("请输入查询条件（留空则忽略该条件）:")

            departure_city = input("出发城市: ") or None

            arrival_city = input("到达城市: ") or None

            min_price = input("最低票价: ")

            min_price = float(min_price) if min_price else None

            max_price = input("最高票价: ")

            max_price = float(max_price) if max_price else None

            min_discount = input("最低折扣 (0.1-1.0): ")

            min_discount = float(min_discount) if min_discount else None

            max_discount = input("最高折扣 (0.1-1.0): ")

            max_discount = float(max_discount) if max_discount else None

            available_seats = input("至少可用座位数: ")

            available_seats = int(available_seats) if available_seats else None

            departure_date = input("出发日期 (YYYY-MM-DD): ") or None

            # 构建查询参数

            query_params = {}

            if departure_city:
                query_params['departure_city'] = departure_city

            if arrival_city:
                query_params['arrival_city'] = arrival_city

            if min_price is not None:
                query_params['min_price'] = min_price

            if max_price is not None:
                query_params['max_price'] = max_price

            if min_discount is not None:
                query_params['min_discount'] = min_discount

            if max_discount is not None:
                query_params['max_discount'] = max_discount

            if available_seats is not None:
                query_params['available_seats'] = available_seats

            if departure_date:
                query_params['departure_date'] = departure_date

            system.query_flights_by_multiple_conditions(**query_params)


        elif choice == "6":

            name = input("请输入客户姓名: ")

            id_number = input("请输入证件号: ")

            system.add_customer(name, id_number)


        elif choice == "7":

            customer_id = input("请输入客户ID: ")

            flight_id = input("请输入航班号: ")

            ticket_count = int(input("请输入订票数量: "))

            system.book_ticket(customer_id, flight_id, ticket_count)


        elif choice == "8":

            order_id = input("请输入订单号: ")

            system.cancel_ticket(order_id)


        elif choice == "9":

            system.display_all_flights()


        elif choice == "10":

            system.display_all_orders()


        elif choice == "11":  # 修改功能处理

            system.display_all_customers()


        elif choice == "0":

            print("感谢使用飞机订票系统，再见！")

            break


        else:

            print("无效的选择，请重新输入")


if __name__ == "__main__":
    main()