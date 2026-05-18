import os
import traceback

from db import Db, Table
from functions import MenuFunctions

class Display():
    @staticmethod
    def clear():
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def pressEnterToContinue():
        input("Press Enter to continue...")

def createDb(db):
    db.CreateTable("Goods", Table(["ID", "Name", "Category", "Price", "Amount", "Rating"]))
    db.CreateTable("Customers", Table(["ID", "Name", "City", "Status"]))
    db.CreateTable("Orders", Table(["ID", "Customer ID", "List of goods", "Date", "Status"]))

    db.CreateTable("CustomerStatuses", Table(["ID", "Status"]))
    db.CreateTable("OrderStatuses", Table(["ID", "Status"]))

def temp_insertIntoDb(db):
    customer_statuses = {
        1: (1, "Regular"),
        2: (2, "VIP"),
        3: (3, "Blocked"),
    }

    order_statuses = {
        1: (1, "New"),
        2: (2, "Paid"),
        3: (3, "Shipped"),
        4: (4, "Completed"),
        5: (5, "Cancelled"),
    }

    goods = {
        1: (1, "Wireless Mouse", "Accessories", 19.99, 40, 4.6),
        2: (2, "Mechanical Keyboard", "Accessories", 79.99, 18, 4.8),
        3: (3, "USB-C Cable", "Accessories", 9.99, 120, 4.5),
        4: (4, "Laptop Stand", "Office", 29.99, 25, 4.4),
        5: (5, "Notebook", "Office", 4.99, 200, 4.3),
        6: (6, "Water Bottle", "Home", 14.99, 55, 4.7),
        7: (7, "Desk Lamp", "Home", 24.99, 30, 4.5),
        8: (8, "Headphones", "Electronics", 49.99, 22, 4.6),
        9: (9, "Smartphone Holder", "Accessories", 12.99, 80, 4.2),
        10: (10, "Backpack", "Travel", 39.99, 15, 4.8),
        11: (11, "Coffee Mug", "Home", 8.99, 90, 4.4),
        12: (12, "Power Bank", "Electronics", 27.99, 35, 4.7),
        13: (13, "Monitor Stand", "Office", 34.99, 20, 4.6),
        14: (14, "Wireless Charger", "Electronics", 22.99, 45, 4.5),
        15: (15, "Planner", "Office", 11.99, 75, 4.3)
    }

    customers = {
        1: (1, "Alice Johnson", "Kyiv", 2),
        2: (2, "Mark Brown", "Lviv", 1),
        3: (3, "Olena Shevchenko", "Odesa", 1),
        4: (4, "Ivan Petrenko", "Dnipro", 3),
        5: (5, "Sophia Davis", "Kharkiv", 2),
        6: (6, "Dmytro Kovalenko", "Zaporizhzhia", 1),
        7: (7, "Anna Melnyk", "Vinnytsia", 2),
        8: (8, "Artem Bondar", "Poltava", 1),
    }

    orders = {
        1: (1, 1, "[1, 3, 6]", "2026-05-10", 2),
        2: (2, 2, "[2, 4]", "2026-05-11", 4),
        3: (3, 3, "[5, 11, 1]", "2026-05-12", 1),
        4: (4, 5, "[8, 12]", "2026-05-13", 3),
        5: (5, 1, "[7, 9, 10]", "2026-05-14", 1),
        6: (6, 6, "[4, 6]", "2026-05-15", 2),
        7: (7, 7, "[1, 8, 11]", "2026-05-16", 1),
        8: (8, 8, "[2, 3, 12]", "2026-05-17", 4),
        9: (9, 2, "[5, 7]", "2026-05-18", 5),
        10: (10, 4, "[9, 10]", "2026-05-19", 2),
        11: (11, 6, "[1, 2, 3]", "2026-05-20", 3),
        12: (12, 8, "[6, 12]", "2026-05-21", 1),
    }

    db.GetTable("CustomerStatuses").Insert(customer_statuses)
    db.GetTable("OrderStatuses").Insert(order_statuses)
    db.GetTable("Goods").Insert(goods)
    db.GetTable("Customers").Insert(customers)
    db.GetTable("Orders").Insert(orders)

def loop():
    isEnd = False

    try:
        db = Db()
        createDb(db)

        if not db.LoadFromJson(): temp_insertIntoDb(db)
    except Exception as error:
        print(f"{error}")
        return 0

    menu = MenuFunctions(db)
    numberOfFuncs, menuText = menu.getAllFunctionsNames()

    while not isEnd:
        print("Online store analytics system\n")
        print(f"Menu:\n{menuText}")

        choice = input("Enter the number of the option you want to execute: ")
        try:
            choice_int = int(choice)
            if 1 <= choice_int <= numberOfFuncs:
                Display.clear()

                isEnd, result = menu.execute(choice_int)
                if not isEnd:
                    print(result)
                    Display.pressEnterToContinue()
            else:
                print("Option is invalid")
                Display.pressEnterToContinue()
        except Exception:
            print(f"Error: {traceback.format_exc()}")
            Display.pressEnterToContinue()

        Display.clear()

    db.SaveToJson()

if __name__ == "__main__":
    loop()