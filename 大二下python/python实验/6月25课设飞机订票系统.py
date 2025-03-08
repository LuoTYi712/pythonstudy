import json
import os
import datetime
import random
from collections import defaultdict


class AirlineTicketSystem:
    def __init__(self):
        self.flights = {}  # 航班信息 {航班号: 航班详情}
        self.orders = {}  # 订单信息 {订单号: 订单详情}
        self.next_order_id = 10001  # 下一个订单号
        self.flight_file = "flights.json"
        self.order_file = "orders.json"
        self.load_data()  # 加载数据

    def load_data(self):
        """加载航班和订单数据"""
        # 加载航班数据
        if os.path.exists(self.flight_file):
            try:
                with open(self.flight_file, 'r', encoding='utf-8') as f:
                    self.flights = json.load(f)
            except:
                print("航班数据文件损坏，将使用空数据")

        # 加载订单数据
        if os.path.exists(self.order_file):
            try:
                with open(self.order_file, 'r', encoding='utf-8') as f:
                    self.orders = json.load(f)
                    # 更新下一个订单号
                    if self.orders:
                        max_order_id = max(int(order_id) for order_id in self.orders.keys())
                        self.next_order_id = max_order_id + 1
            except:
                print("订单数据文件损坏，将使用空数据")

    def save_data(self):
        """保存航班和订单数据"""
        # 保存航班数据
        with open(self.flight_file, 'w', encoding='utf-8') as f:
            json.dump(self.flights, f, ensure_ascii=False, indent=2)

        # 保存订单数据
        with open(self.order_file, 'w', encoding='utf-8') as f:
            json.dump(self.orders, f, ensure_ascii=False, indent=2)

    def input_flight_info(self):
        """输入航班信息"""
        flight_number = input("请输入航班号: ").strip()
        if flight_number in self.flights:
            print("该航班已存在!")
            return False

        departure = input("请输入起飞城市: ").strip()
        destination = input("请输入抵达城市: ").strip()

        while True:
            try:
                departure_time = input("请输入起飞时间 (YYYY-MM-DD HH:MM): ").strip()
                datetime.datetime.strptime(departure_time, "%Y-%m-%d %H:%M")
                break
            except ValueError:
                print("日期格式错误，请使用YYYY-MM-DD HH:MM格式")

        while True:
            try:
                arrival_time = input("请输入抵达时间 (YYYY-MM-DD HH:MM): ").strip()
                datetime.datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
                break
            except ValueError:
                print("日期格式错误，请使用YYYY-MM-DD HH:MM格式")

        while True:
            try:
                price = float(input("请输入票价: "))
                if price <= 0:
                    print("票价必须大于0")
                else:
                    break
            except ValueError:
                print("请输入有效的数字")

        while True:
            try:
                discount = float(input("请输入折扣 (0.1-1.0): "))
                if 0.1 <= discount <= 1.0:
                    break
                else:
                    print("折扣必须在0.1-1.0之间")
            except ValueError:
                print("请输入有效的数字")

        while True:
            try:
                total_seats = int(input("请输入总座位数: "))
                if total_seats <= 0:
                    print("总座位数必须大于0")
                else:
                    break
            except ValueError:
                print("请输入有效的整数")

        flight = {
            "departure": departure,
            "destination": destination,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "price": price,
            "discount": discount,
            "total_seats": total_seats,
            "available_seats": total_seats,
            "passengers": []  # 存储乘客证件号
        }

        self.flights[flight_number] = flight
        self.save_data()
        print(f"航班 {flight_number} 信息已录入")
        return True

    def query_by_flight_number(self):
        """按航班号查询"""
        flight_number = input("请输入要查询的航班号: ").strip()
        if flight_number in self.flights:
            flight = self.flights[flight_number]
            print(f"\n航班号: {flight_number}")
            print(f"起飞城市: {flight['departure']}")
            print(f"抵达城市: {flight['destination']}")
            print(f"起飞时间: {flight['departure_time']}")
            print(f"抵达时间: {flight['arrival_time']}")
            print(f"原价: {flight['price']} 元")
            print(f"折扣: {flight['discount']}")
            print(f"折后价: {flight['price'] * flight['discount']:.2f} 元")
            print(f"总座位数: {flight['total_seats']}")
            print(f"剩余座位数: {flight['available_seats']}")
            print(f"是否满仓: {'是' if flight['available_seats'] == 0 else '否'}")
        else:
            print("未找到该航班信息")

    def query_by_route(self):
        """按起降城市查询"""
        departure = input("请输入起飞城市: ").strip()
        destination = input("请输入抵达城市: ").strip()

        results = []
        for flight_number, flight in self.flights.items():
            if flight['departure'] == departure and flight['destination'] == destination:
                results.append((flight_number, flight))

        if results:
            print(f"\n找到 {len(results)} 个符合条件的航班:")
            for i, (flight_number, flight) in enumerate(results, 1):
                print(f"\n{i}. 航班号: {flight_number}")
                print(f"   起飞时间: {flight['departure_time']}")
                print(f"   抵达时间: {flight['arrival_time']}")
                print(f"   原价: {flight['price']} 元")
                print(f"   折扣: {flight['discount']}")
                print(f"   折后价: {flight['price'] * flight['discount']:.2f} 元")
                print(f"   剩余座位数: {flight['available_seats']}")
        else:
            print("未找到符合条件的航班")

    def book_ticket(self):
        """订票功能"""
        departure = input("请输入起飞城市: ").strip()
        destination = input("请输入抵达城市: ").strip()

        # 查询符合条件的航班
        available_flights = []
        for flight_number, flight in self.flights.items():
            if (flight['departure'] == departure and flight['destination'] == destination
                    and flight['available_seats'] > 0):
                available_flights.append((flight_number, flight))

        if not available_flights:
            print("没有符合条件的可用航班")
            # 提供其他可选择航班
            alternative_flights = []
            for flight_number, flight in self.flights.items():
                if (flight['departure'] == departure and flight['destination'] == destination):
                    alternative_flights.append((flight_number, flight))

            if alternative_flights:
                print("\n但找到以下航班（已满仓）:")
                for i, (flight_number, flight) in enumerate(alternative_flights, 1):
                    print(f"{i}. 航班号: {flight_number}, 起飞时间: {flight['departure_time']}")
            return

        print(f"\n找到 {len(available_flights)} 个可用航班:")
        for i, (flight_number, flight) in enumerate(available_flights, 1):
            print(f"{i}. 航班号: {flight_number}, 起飞时间: {flight['departure_time']}, "
                  f"剩余座位: {flight['available_seats']}, 折后价: {flight['price'] * flight['discount']:.2f} 元")

        while True:
            try:
                choice = int(input("请选择航班编号 (1-%d), 输入0退出: " % len(available_flights)))
                if choice == 0:
                    return
                if 1 <= choice <= len(available_flights):
                    break
                else:
                    print("输入无效，请重新输入")
            except ValueError:
                print("请输入有效的数字")

        flight_number, flight = available_flights[choice - 1]

        # 输入乘客信息
        name = input("请输入乘客姓名: ").strip()
        id_number = input("请输入乘客证件号: ").strip()

        # 检查证件号是否已订票
        if id_number in flight['passengers']:
            print("该证件号已预订此航班")
            return

        while True:
            try:
                tickets = int(input("请输入订票数量: "))
                if tickets <= 0:
                    print("订票数量必须大于0")
                elif tickets > flight['available_seats']:
                    print(f"剩余座位不足，当前仅剩余 {flight['available_seats']} 个座位")
                else:
                    break
            except ValueError:
                print("请输入有效的整数")

        # 创建订单
        order_id = str(self.next_order_id)
        self.next_order_id += 1

        total_price = flight['price'] * flight['discount'] * tickets

        order = {
            "order_id": order_id,
            "flight_number": flight_number,
            "name": name,
            "id_number": id_number,
            "tickets": tickets,
            "total_price": total_price,
            "booking_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "已预订"
        }

        # 更新航班信息
        flight['available_seats'] -= tickets
        flight['passengers'].append(id_number)

        # 保存订单
        self.orders[order_id] = order
        self.save_data()

        print(f"\n订票成功！订单号: {order_id}")
        print(f"航班号: {flight_number}")
        print(f"乘客姓名: {name}")
        print(f"证件号: {id_number}")
        print(f"订票数量: {tickets}")
        print(f"总价: {total_price:.2f} 元")

    def refund_ticket(self):
        """退票功能"""
        order_id = input("请输入要退票的订单号: ").strip()

        if order_id not in self.orders:
            print("未找到该订单")
            return

        order = self.orders[order_id]

        if order['status'] == "已退票":
            print("该订单已退票")
            return

        flight_number = order['flight_number']
        if flight_number not in self.flights:
            print("该订单对应的航班信息不存在")
            return

        flight = self.flights[flight_number]

        # 确认退票
        confirm = input(f"确认要退订 {order['name']} 的 {order['tickets']} 张票吗？(Y/N): ").strip().upper()
        if confirm != 'Y':
            print("退票已取消")
            return

        # 更新航班信息
        flight['available_seats'] += order['tickets']
        flight['passengers'].remove(order['id_number'])

        # 更新订单状态
        order['status'] = "已退票"
        refund_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        order['refund_time'] = refund_time

        self.save_data()
        print(f"退票成功！订单 {order_id} 已取消")
        print(f"退款金额: {order['total_price']:.2f} 元")

    def modify_flight_info(self):
        """修改航班信息"""
        flight_number = input("请输入要修改的航班号: ").strip()

        if flight_number not in self.flights:
            print("未找到该航班信息")
            return

        flight = self.flights[flight_number]

        print(f"\n当前航班信息 - 航班号: {flight_number}")
        print(f"起飞城市: {flight['departure']}")
        print(f"抵达城市: {flight['destination']}")
        print(f"起飞时间: {flight['departure_time']}")
        print(f"抵达时间: {flight['arrival_time']}")
        print(f"原价: {flight['price']} 元")
        print(f"折扣: {flight['discount']}")
        print(f"总座位数: {flight['total_seats']}")
        print(f"剩余座位数: {flight['available_seats']}")

        print("\n请选择要修改的信息:")
        print("1. 起飞城市")
        print("2. 抵达城市")
        print("3. 起飞时间")
        print("4. 抵达时间")
        print("5. 票价")
        print("6. 折扣")
        print("7. 总座位数")
        print("0. 取消修改")

        while True:
            try:
                choice = int(input("请输入选项 (0-7): "))
                if 0 <= choice <= 7:
                    break
                else:
                    print("输入无效，请重新输入")
            except ValueError:
                print("请输入有效的数字")

        if choice == 0:
            print("修改已取消")
            return

        if choice == 1:
            new_value = input("请输入新的起飞城市: ").strip()
            flight['departure'] = new_value
        elif choice == 2:
            new_value = input("请输入新的抵达城市: ").strip()
            flight['destination'] = new_value
        elif choice == 3:
            while True:
                try:
                    new_value = input("请输入新的起飞时间 (YYYY-MM-DD HH:MM): ").strip()
                    datetime.datetime.strptime(new_value, "%Y-%m-%d %H:%M")
                    flight['departure_time'] = new_value
                    break
                except ValueError:
                    print("日期格式错误，请使用YYYY-MM-DD HH:MM格式")
        elif choice == 4:
            while True:
                try:
                    new_value = input("请输入新的抵达时间 (YYYY-MM-DD HH:MM): ").strip()
                    datetime.datetime.strptime(new_value, "%Y-%m-%d %H:%M")
                    flight['arrival_time'] = new_value
                    break
                except ValueError:
                    print("日期格式错误，请使用YYYY-MM-DD HH:MM格式")
        elif choice == 5:
            while True:
                try:
                    new_value = float(input("请输入新的票价: "))
                    if new_value <= 0:
                        print("票价必须大于0")
                    else:
                        flight['price'] = new_value
                        break
                except ValueError:
                    print("请输入有效的数字")
        elif choice == 6:
            while True:
                try:
                    new_value = float(input("请输入新的折扣 (0.1-1.0): "))
                    if 0.1 <= new_value <= 1.0:
                        flight['discount'] = new_value
                        break
                    else:
                        print("折扣必须在0.1-1.0之间")
                except ValueError:
                    print("请输入有效的数字")
        elif choice == 7:
            while True:
                try:
                    new_value = int(input("请输入新的总座位数: "))
                    if new_value <= 0:
                        print("总座位数必须大于0")
                    else:
                        # 确保新的总座位数不小于已售出的座位数
                        sold_seats = flight['total_seats'] - flight['available_seats']
                        if new_value < sold_seats:
                            print(f"新的总座位数不能小于已售出的座位数 {sold_seats}")
                        else:
                            flight['total_seats'] = new_value
                            flight['available_seats'] = new_value - sold_seats
                            break
                except ValueError:
                    print("请输入有效的整数")

        self.save_data()
        print(f"航班 {flight_number} 信息已更新")

    def show_all_flights(self):
        """显示所有航班情况"""
        if not self.flights:
            print("暂无航班信息")
            return

        print("\n所有航班信息:")
        for i, (flight_number, flight) in enumerate(self.flights.items(), 1):
            print(f"\n{i}. 航班号: {flight_number}")
            print(f"   航线: {flight['departure']} → {flight['destination']}")
            print(f"   起飞时间: {flight['departure_time']}")
            print(f"   抵达时间: {flight['arrival_time']}")
            print(f"   原价: {flight['price']} 元")
            print(f"   折扣: {flight['discount']}")
            print(f"   折后价: {flight['price'] * flight['discount']:.2f} 元")
            print(f"   总座位数: {flight['total_seats']}")
            print(f"   剩余座位数: {flight['available_seats']}")

    def flight_statistics(self):
        """航班统计分析"""
        if not self.flights:
            print("暂无航班信息")
            return

        total_flights = len(self.flights)
        total_seats = sum(flight['total_seats'] for flight in self.flights.values())
        available_seats = sum(flight['available_seats'] for flight in self.flights.values())
        sold_seats = total_seats - available_seats
        occupancy_rate = sold_seats / total_seats * 100 if total_seats > 0 else 0

        # 统计各航线的航班数量
        route_counts = defaultdict(int)
        for flight in self.flights.values():
            route = f"{flight['departure']} → {flight['destination']}"
            route_counts[route] += 1

        print("\n航班统计分析:")
        print(f"总航班数: {total_flights}")
        print(f"总座位数: {total_seats}")
        print(f"已售座位数: {sold_seats}")
        print(f"剩余座位数: {available_seats}")
        print(f"平均上座率: {occupancy_rate:.2f}%")

        print("\n各航线航班数量:")
        for route, count in route_counts.items():
            print(f"{route}: {count} 个航班")

    def complex_query(self):
        """多条件复合查询"""
        print("\n多条件复合查询 - 请选择查询条件:")
        print("1. 按起飞城市和日期查询")
        print("2. 按抵达城市和日期查询")
        print("3. 按价格区间查询")
        print("4. 按剩余座位数查询")
        print("0. 返回")

        while True:
            try:
                choice = int(input("请输入选项 (0-4): "))
                if 0 <= choice <= 4:
                    break
                else:
                    print("输入无效，请重新输入")
            except ValueError:
                print("请输入有效的数字")

        if choice == 0:
            return

        results = []

        if choice == 1:  # 按起飞城市和日期查询
            departure = input("请输入起飞城市: ").strip()
            date = input("请输入日期 (YYYY-MM-DD): ").strip()

            for flight_number, flight in self.flights.items():
                if flight['departure'] == departure and flight['departure_time'].startswith(date):
                    results.append((flight_number, flight))

        elif choice == 2:  # 按抵达城市和日期查询
            destination = input("请输入抵达城市: ").strip()
            date = input("请输入日期 (YYYY-MM-DD): ").strip()

            for flight_number, flight in self.flights.items():
                if flight['destination'] == destination and flight['arrival_time'].startswith(date):
                    results.append((flight_number, flight))

        elif choice == 3:  # 按价格区间查询
            while True:
                try:
                    min_price = float(input("请输入最低价格: "))
                    break
                except ValueError:
                    print("请输入有效的数字")

            while True:
                try:
                    max_price = float(input("请输入最高价格: "))
                    if max_price < min_price:
                        print("最高价格不能低于最低价格")
                    else:
                        break
                except ValueError:
                    print("请输入有效的数字")

            for flight_number, flight in self.flights.items():
                price = flight['price'] * flight['discount']
                if min_price <= price <= max_price:
                    results.append((flight_number, flight))

        elif choice == 4:  # 按剩余座位数查询
            while True:
                try:
                    min_seats = int(input("请输入最小剩余座位数: "))
                    break
                except ValueError:
                    print("请输入有效的整数")

            for flight_number, flight in self.flights.items():
                if flight['available_seats'] >= min_seats:
                    results.append((flight_number, flight))

        if results:
            print(f"\n找到 {len(results)} 个符合条件的航班:")
            for i, (flight_number, flight) in enumerate(results, 1):
                print(f"\n{i}. 航班号: {flight_number}")
                print(f"   航线: {flight['departure']} → {flight['destination']}")
                print(f"   起飞时间: {flight['departure_time']}")
                print(f"   抵达时间: {flight['arrival_time']}")
                print(f"   折后价: {flight['price'] * flight['discount']:.2f} 元")
                print(f"   剩余座位数: {flight['available_seats']}")
        else:
            print("未找到符合条件的航班")

    def backup_and_restore(self):
        """数据备份与恢复"""
        print("\n数据备份与恢复 - 请选择操作:")
        print("1. 备份数据")
        print("2. 恢复数据")
        print("0. 返回")

        while True:
            try:
                choice = int(input("请输入选项 (0-2): "))
                if 0 <= choice <= 2:
                    break
                else:
                    print("输入无效，请重新输入")
            except ValueError:
                print("请输入有效的数字")

        if choice == 0:
            return

        if choice == 1:  # 备份数据
            backup_flight_file = f"flights_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            backup_order_file = f"orders_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            try:
                with open(self.flight_file, 'r', encoding='utf-8') as f:
                    flights_data = json.load(f)
                with open(backup_flight_file, 'w', encoding='utf-8') as f:
                    json.dump(flights_data, f, ensure_ascii=False, indent=2)

                with open(self.order_file, 'r', encoding='utf-8') as f:
                    orders_data = json.load(f)
                with open(backup_order_file, 'w', encoding='utf-8') as f:
                    json.dump(orders_data, f, ensure_ascii=False, indent=2)

                print(f"数据备份成功！备份文件: {backup_flight_file}, {backup_order_file}")
            except Exception as e:
                print(f"数据备份失败: {e}")

        elif choice == 2:  # 恢复数据
            # 显示可用的备份文件
            backup_flight_files = []
            backup_order_files = []

            for file in os.listdir('.'):
                if file.startswith('flights_backup_') and file.endswith('.json'):
                    backup_flight_files.append(file)
                if file.startswith('orders_backup_') and file.endswith('.json'):
                    backup_order_files.append(file)

            if not backup_flight_files or not backup_order_files:
                print("未找到备份文件")
                return

            print("\n可用的航班备份文件:")
            for i, file in enumerate(backup_flight_files, 1):
                print(f"{i}. {file}")

            while True:
                try:
                    flight_choice = int(input("请选择航班备份文件 (1-%d): " % len(backup_flight_files)))
                    if 1 <= flight_choice <= len(backup_flight_files):
                        break
                    else:
                        print("输入无效，请重新输入")
                except ValueError:
                    print("请输入有效的数字")

            print("\n可用的订单备份文件:")
            for i, file in enumerate(backup_order_files, 1):
                print(f"{i}. {file}")

            while True:
                try:
                    order_choice = int(input("请选择订单备份文件 (1-%d): " % len(backup_order_files)))
                    if 1 <= order_choice <= len(backup_order_files):
                        break
                    else:
                        print("输入无效，请重新输入")
                except ValueError:
                    print("请输入有效的数字")

            confirm = input("确认要恢复数据吗？这将覆盖当前数据！(Y/N): ").strip().upper()
            if confirm != 'Y':
                print("数据恢复已取消")
                return

            flight_backup_file = backup_flight_files[flight_choice - 1]
            order_backup_file = backup_order_files[order_choice - 1]

            try:
                with open(flight_backup_file, 'r', encoding='utf-8') as f:
                    self.flights = json.load(f)
                with open(order_backup_file, 'r', encoding='utf-8') as f:
                    self.orders = json.load(f)

                # 更新下一个订单号
                if self.orders:
                    max_order_id = max(int(order_id) for order_id in self.orders.keys())
                    self.next_order_id = max_order_id + 1

                self.save_data()
                print(f"数据恢复成功！已从备份文件恢复数据")
            except Exception as e:
                print(f"数据恢复失败: {e}")

    def generate_test_data(self):
        """生成测试数据"""
        if self.flights or self.orders:
            confirm = input("当前已有数据，生成测试数据将覆盖现有数据，是否继续？(Y/N): ").strip().upper()
            if confirm != 'Y':
                return

        # 清空现有数据
        self.flights = {}
        self.orders = {}
        self.next_order_id = 10001

        # 生成航班数据
        cities = ["北京", "上海", "广州", "深圳", "成都", "杭州", "南京", "武汉", "西安", "重庆"]
        airlines = ["CA", "MU", "CZ", "HU", "ZH", "MF", "3U", "SC", "FM", "9C"]

        # 生成未来7天的航班
        base_date = datetime.datetime.now()

        for i in range(50):  # 生成50个航班
            flight_number = f"{random.choice(airlines)}{random.randint(1000, 9999)}"

            # 随机选择两个不同的城市
            departure, destination = random.sample(cities, 2)

            # 随机生成起飞时间（未来7天内）
            days_offset = random.randint(0, 7)
            hours = random.randint(6, 22)
            minutes = random.choice([0, 30])
            departure_time = (base_date + datetime.timedelta(days=days_offset)).replace(
                hour=hours, minute=minutes).strftime("%Y-%m-%d %H:%M")

            # 随机生成抵达时间（1-4小时后）
            duration = random.randint(1, 4)
            arrival_time = (datetime.datetime.strptime(departure_time, "%Y-%m-%d %H:%M") +
                            datetime.timedelta(hours=duration)).strftime("%Y-%m-%d %H:%M")

            # 随机生成票价和折扣
            price = random.randint(300, 2000)
            discount = round(random.uniform(0.5, 1.0), 1)

            # 随机生成座位数
            total_seats = random.choice([100, 150, 200, 250])
            sold_seats = random.randint(0, total_seats)
            available_seats = total_seats - sold_seats

            flight = {
                "departure": departure,
                "destination": destination,
                "departure_time": departure_time,
                "arrival_time": arrival_time,
                "price": price,
                "discount": discount,
                "total_seats": total_seats,
                "available_seats": available_seats,
                "passengers": []
            }

            self.flights[flight_number] = flight

            # 随机生成一些订单
            if sold_seats > 0:
                for _ in range(random.randint(1, min(10, sold_seats))):
                    order_id = str(self.next_order_id)
                    self.next_order_id += 1

                    name = f"乘客{random.randint(1000, 9999)}"
                    id_number = f"ID{random.randint(10000000, 99999999)}"
                    tickets = random.randint(1, min(5, sold_seats))

                    total_price = price * discount * tickets

                    order = {
                        "order_id": order_id,
                        "flight_number": flight_number,
                        "name": name,
                        "id_number": id_number,
                        "tickets": tickets,
                        "total_price": total_price,
                        "booking_time": (datetime.datetime.strptime(departure_time, "%Y-%m-%d %H:%M") -
                                         datetime.timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%d %H:%M:%S"),
                        "status": "已预订"
                    }

                    self.orders[order_id] = order
                    flight['available_seats'] -= tickets
                    flight['passengers'].append(id_number)
                    sold_seats -= tickets
                    if sold_seats <= 0:
                        break

        self.save_data()
        print("测试数据生成成功！已生成50个航班和相关订单")

    def run(self):
        """运行系统"""
        print("\n" + "=" * 50)
        print("欢迎使用飞机订票系统")
        print("=" * 50)

        while True:
            print("\n" + "-" * 50)
            print("请选择操作:")
            print("1. 录入航班信息")
            print("2. 按航班号查询")
            print("3. 按起降城市查询")
            print("4. 订票")
            print("5. 退票")
            print("6. 修改航班信息")
            print("7. 显示所有航班")
            print("8. 航班统计分析")
            print("9. 多条件复合查询")
            print("10. 数据备份与恢复")
            print("11. 生成测试数据")
            print("0. 退出系统")
            print("-" * 50)

            while True:
                try:
                    choice = int(input("请输入选项 (0-11): "))
                    if 0 <= choice <= 11:
                        break
                    else:
                        print("输入无效，请重新输入")
                except ValueError:
                    print("请输入有效的数字")

            if choice == 0:
                print("\n感谢使用飞机订票系统，再见！")
                break

            elif choice == 1:
                self.input_flight_info()

            elif choice == 2:
                self.query_by_flight_number()

            elif choice == 3:
                self.query_by_route()

            elif choice == 4:
                self.book_ticket()

            elif choice == 5:
                self.refund_ticket()

            elif choice == 6:
                self.modify_flight_info()

            elif choice == 7:
                self.show_all_flights()

            elif choice == 8:
                self.flight_statistics()

            elif choice == 9:
                self.complex_query()

            elif choice == 10:
                self.backup_and_restore()

            elif choice == 11:
                self.generate_test_data()


if __name__ == "__main__":
    system = AirlineTicketSystem()
    system.run()