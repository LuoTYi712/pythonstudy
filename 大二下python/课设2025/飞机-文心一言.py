def input_customer_info():
    customer_info = {}
    name = input("请输入客户姓名: ")
    id_number = input("请输入客户证件号: ")
    contact = input("请输入客户联系方式: ")
    customer_info['name'] = name
    customer_info['id_number'] = id_number
    customer_info['contact'] = contact
    return customer_info
def input_flight_info():
    flight_info = {}
    flight_number = input("请输入航班号: ")
    departure_time = input("请输入起飞时间: ")
    arrival_time = input("请输入到达时间: ")
    departure_city = input("请输入起飞城市: ")
    arrival_city = input("请输入到达城市: ")
    ticket_price = float(input("请输入航班票价: "))
    discount = float(input("请输入票价折扣: "))
    seats = int(input("请输入航班仓位数量: "))
    flight_info['flight_number'] = flight_number
    flight_info['departure_time'] = departure_time
    flight_info['arrival_time'] = arrival_time
    flight_info['departure_city'] = departure_city
    flight_info['arrival_city'] = arrival_city
    flight_info['ticket_price'] = ticket_price
    flight_info['discount'] = discount
    flight_info['seats'] = seats
    return flight_info
def analyze_flight_data(flights):
    analysis_result = {}
    for flight in flights:
        flight_number = flight['flight_number']
        sold_seats = 0  # 假设这里有个地方记录已售座位，简单示例中先设为0
        total_seats = flight['seats']
        sell_rate = (sold_seats / total_seats) * 100 if total_seats > 0 else 0
        analysis_result[flight_number] = {
            'sell_rate': sell_rate,
            'average_price': flight['ticket_price'] * flight['discount']
        }
    return analysis_result
def query_flight_by_number(flights, flight_number):
    for flight in flights:
        if flight['flight_number'] == flight_number:
            return flight
    return None
def modify_flight_info(flights, flight_number, new_info):
    for flight in flights:
        if flight['flight_number'] == flight_number:
            for key, value in new_info.items():
                if key in flight:
                    flight[key] = value
            return True
    return False
def complex_query(flights, departure_city=None, arrival_city=None, price_range=None):
    result = []
    for flight in flights:
        match = True
        if departure_city and flight['departure_city'] != departure_city:
            match = False
        if arrival_city and flight['arrival_city'] != arrival_city:
            match = False
        if price_range and not (price_range[0] <= flight['ticket_price'] * flight['discount'] <= price_range[1]):
            match = False
        if match:
            result.append(flight)
    return result
def book_ticket(flights, flight_number, customer_info):
    for flight in flights:
        if flight['flight_number'] == flight_number:
            if flight['seats'] > 0:
                flight['seats'] -= 1
                # 这里简单将订票信息和航班关联，实际可存储到单独的订票文件
                booking = {
                    'customer': customer_info,
                    'flight': flight,
                    'booking_id': hash(str(customer_info['id_number']) + flight_number)
                }
                return booking
            else:
                print("该航班已无票，请选择其他航班。")
                return None
    print("未找到该航班。")
    return None
def refund_ticket(flights, booking_id):
    # 这里简单模拟从某个存储中获取订票信息，实际应从订票文件中查找
    # 假设我们找到了对应的订票信息和航班
    # 实际实现中需要根据booking_id从文件或数据库中查找
    found = False
    for flight in flights:
        # 简单模拟，实际需要更复杂的查找逻辑
        if False:  # 这里应该是查找逻辑，简单示例先跳过
            flight['seats'] += 1
            found = True
            print("退票成功。")
            return True
    if not found:
        print("未找到对应的订票信息。")
    return False
import pickle
import os

def backup_data(data, backup_file):
    try:
        with open(backup_file, 'wb') as f:
            pickle.dump(data, f)
        print("数据备份成功。")
    except Exception as e:
        print(f"数据备份失败: {e}")

def restore_data(backup_file):
    if os.path.exists(backup_file):
        try:
            with open(backup_file, 'rb') as f:
                data = pickle.load(f)
            print("数据恢复成功。")
            return data
        except Exception as e:
            print(f"数据恢复失败: {e}")
    else:
        print("备份文件不存在。")
    return None
# 示例使用
if __name__ == "__main__":
    flights = []
    customers = []
    bookings = []

    while True:
        print("\n飞机订票系统")
        print("1. 录入航班情况")
        print("2. 按航班号查询航线情况")
        print("3. 修改航班信息")
        print("4. 多条件复合查询")
        print("5. 订票功能")
        print("6. 退票功能")
        print("7. 航班统计分析")
        print("8. 数据备份")
        print("9. 数据恢复")
        print("0. 退出")

        choice = input("请选择操作: ")

        if choice == '1':
            flight = input_flight_info()
            flights.append(flight)
            print("航班信息录入成功。")
        elif choice == '2':
            flight_number = input("请输入航班号: ")
            flight = query_flight_by_number(flights, flight_number)
            if flight:
                print(flight)
            else:
                print("未找到该航班。")
        elif choice == '3':
            flight_number = input("请输入要修改的航班号: ")
            new_info = {}
            new_info['ticket_price'] = float(input("请输入新的票价: "))
            if modify_flight_info(flights, flight_number, new_info):
                print("航班信息修改成功。")
            else:
                print("未找到该航班。")
        elif choice == '4':
            departure_city = input("请输入起飞城市（可选）: ")
            arrival_city = input("请输入到达城市（可选）: ")
            price_min = float(input("请输入最低票价（可选）: ")) if input("是否设置最低票价? (y/n): ").lower() == 'y' else None
            price_max = float(input("请输入最高票价（可选）: ")) if input("是否设置最高票价? (y/n): ").lower() == 'y' else None
            price_range = (price_min, price_max) if price_min is not None and price_max is not None else None
            results = complex_query(flights, departure_city, arrival_city, price_range)
            for result in results:
                print(result)
        elif choice == '5':
            flight_number = input("请输入航班号: ")
            customer = input_customer_info()
            booking = book_ticket(flights, flight_number, customer)
            if booking:
                bookings.append(booking)
                print("订票成功，订单编号:", booking['booking_id'])
        elif choice == '6':
            booking_id = int(input("请输入订单编号: "))
            if refund_ticket(flights, booking_id):
                # 需要从bookings中移除对应订票信息，简单示例先不做
                pass
        elif choice == '7':
            result = analyze_flight_data(flights)
            for flight_number, analysis in result.items():
                print(f"航班 {flight_number}: 售票率 {analysis['sell_rate']:.2f}%, 平均票价 {analysis['average_price']:.2f}")
        elif choice == '8':
            backup_file = input("请输入备份文件名: ")
            all_data = {
                'flights': flights,
                'customers': customers,
                'bookings': bookings
            }
            backup_data(all_data, backup_file)
        elif choice == '9':
            backup_file = input("请输入备份文件名: ")
            data = restore_data(backup_file)
            if data:
                flights = data['flights']
                customers = data['customers']
                bookings = data['bookings']
        elif choice == '0':
            break
        else:
            print("无效的选择，请重新输入。")