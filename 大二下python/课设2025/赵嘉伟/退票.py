import json
import os


class TicketRefund:
    def __init__(self):
        self.flights = {}
        self.orders = {}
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
            except:
                print("订单数据文件损坏，将使用空数据")

    def save_data(self):
        with open(self.flight_file, 'w', encoding='utf-8') as f:
            json.dump(self.flights, f, ensure_ascii=False, indent=2)

        with open(self.order_file, 'w', encoding='utf-8') as f:
            json.dump(self.orders, f, ensure_ascii=False, indent=2)

    def refund_ticket(self):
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

        confirm = input(f"确认要退订 {order['name']} 的 {order['tickets']} 张票吗？(Y/N): ").strip().upper()
        if confirm != 'Y':
            print("退票已取消")
            return

        flight['available_seats'] += order['tickets']
        flight['passengers'].remove(order['id_number'])

        order['status'] = "已退票"

        self.save_data()
        print(f"退票成功！订单 {order_id} 已取消")
        print(f"退款金额: {order['total_price']:.2f} 元")


if __name__ == "__main__":
    ticket_refund = TicketRefund()
    ticket_refund.refund_ticket()