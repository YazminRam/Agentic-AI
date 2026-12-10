from agent import get_employee

print("\nTesting integrated employee lookup...")

employee = get_employee("E10023")

if employee:

    print("\nEmployee found!")

    print("Name:", employee["name"])
    print("Department:", employee["department"])
    print("VIP:", employee["vip_flag"])
    print("Board:", employee["board_flag"])

else:

    print("Employee not found.")