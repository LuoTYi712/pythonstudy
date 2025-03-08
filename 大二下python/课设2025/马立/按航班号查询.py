import json
import os
import datetime


class FlightInput:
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

    def save_data(self):
        with open(self.flight_file, 'w', encoding='utf-8') as f:
            json.dump(self.flights, f, ensure_ascii=False, indent=2)

    def input_flight_info(self):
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
            "passengers": []
        }

        self.flights[flight_number] = flight
        self.save_data()
        print(f"航班 {flight_number} 信息已录入")
        return True


if __name__ == "__main__":
    flight_input = FlightInput()
    flight_input.input_flight_info()