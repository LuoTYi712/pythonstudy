import json
import os
import datetime


class TicketBooking:
    def __init__(self):
        self.flights = {}
        self.orders = {}
        self.next_order_id = 10001
        self.flight_file = "flights.json"
        self.order_file = "orders.json"
        self.load_data()

    def load_data(self):
        if os.path.exists(self.flight_file):
            try:
                with open(self.flight_file, 'r', encoding='utf-8') as f:
                    self.flights = json.load(f)
            except:
                print("航班数据文件损坏，将使用空数据")

        if os.path.exists(self.order_file):
            try:
                with open(self.order_file, 'r', encoding='utf-8') as f:
                    self.orders = json.load(f)
                    if self.orders:
                        max_order_id = max(int(order_id) for order_id in self.orders.keys())
                        self.next_order_id = max_order_id + 1
            except:
                print("订单数据文件损坏，将使用空数据")

    def save_data(self):
        with open(self.flight_file, 'w', encoding='utf-8') as f:
            json.dump(self.flights, f, ensure_ascii=False, indent=2)

        with open(self.order_file, 'w', encoding='utf-8') as f:
            json.dump(self.orders, f, ensure_ascii=False, indent=2)

    def book_ticket(self):
        departure = input("请输入起飞城市: ").strip()
        destination = input("请输入抵达城市: ").strip()

        available_flights = []
        for flight_number, flight in self.flights.items():
            if (flight['departure'] == departure and flight['destination'] == destination
                    and flight['available_seats'] > 0):
                available_flights.append((flight_number, flight))

        if not available_flights:
            print("没有符合条件的可用航班")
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

        name = input("请输入乘客姓名: ").strip()
        id_number = input("请输入乘客证件号: ").strip()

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

        flight['available_seats'] -= tickets
        flight['passengers'].append(id_number)

        self.orders[order_id] = order
        self.save_data()

        print(f"\n订票成功！订单号: {order_id}")
        print(f"航班号: {flight_number}")
        print(f"乘客姓名: {name}")
        print(f"证件号: {id_number}")
        print(f"订票数量: {tickets}")
        print(f"总价: {total_price:.2f} 元")


if __name__ == "__main__":
    ticket_booking = TicketBooking()
    ticket_booking.book_ticket()