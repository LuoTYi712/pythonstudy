import json
import os


class FlightQuery:
    def __init__(self):
        self.flights = {}
        self.flight_file = "flights.json"
        self.load_data()

    def load_data(self):
        if os.path.exists(self.flight_file):
            try:
                with open(self.flight_file, 'r', encoding='utf-8') as f:
                    self.flights = json.load(f)
            except:
                print("航班数据文件损坏，将使用空数据")

    def query_by_flight_number(self):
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


if __name__ == "__main__":
    flight_query = FlightQuery()
    flight_query.query_by_flight_number()