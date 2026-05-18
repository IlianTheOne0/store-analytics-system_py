import datetime

class MenuFunctions:
    def __init__(self, Db):
        self.db = Db
        self.id = 0

    def getAllFunctionsNames(self):
        result = ""
        self.id = 0

        for func in dir(self):
            if func[0].isupper():
                self.id += 1
                result += f"{self.id}. {func.replace('_', ' ')}\n"

        return self.id, result

    def execute(self, funcId: int):
        functions = []
        for func in dir(self):
            if func[0].isupper():
                functions.append(func)

        if 0 < funcId <= len(functions): return getattr(self, functions[funcId - 1])()
        else: raise ValueError("Invalid function ID")

    def _list_by_columns(self, headers, data):
        records = list(data.values())
        result = ""
        col_width = 32

        for start in range(0, len(records), 2):
            chunk = records[start:start + 2]

            for header_index, header in enumerate(headers):
                row = f"{header:<15}"

                for record in chunk:
                    value = str(record[header_index] if header_index < len(record) else "<missing>")

                    if len(value) > col_width - 2:
                        value = value[:28] + "..."

                    row += f"{value:<{col_width}}"

                result += row.rstrip() + "\n"

            result += "-" * 80 + "\n\n"

        return result

    def _find_by_id(self, data, item_id):
        result = {}

        for record in filter(lambda record: record[0] == item_id, data.values()):
            result.update({record[0]: record})

        return result

    def _customer_replace_ids_with_text(self, data, status_table):
        result = {}

        for key, record in data.items():
            status_id = record[3]
            new_tuple = record[:3] + (status_table.List()[status_id][1], record[4:])
            result.update({key: new_tuple})

        return result

    def _order_replace_ids_with_text(self, data, customers_table, status_table):
        result = {}

        for key, record in data.items():
            customer_id = record[1]
            status_id = record[4]

            new_tuple = (
                    record[:1]
                    + (f"{customer_id}. {customers_table.List()[customer_id][1]}",)
                    + record[2:4]
                    + (f"{status_table.List()[status_id][1]}",)
                    + record[5:]
            )
            result.update({key: new_tuple})

        return result

    def _get_int(self, prompt):
        try:
            value = int(input(prompt))
            if value < 0: raise ValueError("Value must be a positive number")
            return value
        except ValueError: return None

    def _get_float(self, prompt):
        try:
            value = float(input(prompt))
            if value < 0: raise ValueError("Value must be a positive number")
            return value
        except ValueError: return None

    def _get_str(self, prompt):
        value = input(prompt).strip()
        if not value: return None
        return value

    def _get_date(self, prompt):
        try:
            value = datetime.datetime.strptime(input(prompt).strip(), "%d-%m-%Y")
            return value
        except ValueError: return None

    def _filter(self, table_name, condition):
        table = self.db.GetTable(table_name)
        return {key: values for key, values in table.List().items() if condition(values)}

    def Find_the_good_by_ID(self):
        table = self.db.GetTable("Orders")

        item_id = self._get_int("Enter the good id: ")
        filtered_table = self._find_by_id(table.List(), item_id)

        return False, self._list_by_columns(table.GetHeaders(), filtered_table)

    def Find_the_customer_by_ID(self):
        table = self.db.GetTable("Customers")
        item_id = self._get_int("Enter the customer id: ")

        filtered_table = self._find_by_id(table.List(), item_id)
        new_table = self._customer_replace_ids_with_text(filtered_table, self.db.GetTable("CustomerStatuses"))

        return False, self._list_by_columns(table.GetHeaders(), new_table)

    def Find_the_order_by_ID(self):
        table = self.db.GetTable("Orders")
        item_id = self._get_int("Enter the order id: ")

        filtered_table: dict = self._find_by_id(table.List(), item_id)
        new_table = self._order_replace_ids_with_text(filtered_table, self.db.GetTable("Customers"), self.db.GetTable("OrderStatuses"))

        return False, self._list_by_columns(table.GetHeaders(), new_table)

    def Show_everything(self):
        result = "Show everything:\n\n"

        result += "Orders:\n"
        result += f"{self._list_by_columns(self.db.GetTable('Orders').GetHeaders(), self.db.GetTable('Orders').List())}\n\n\n"

        result += "Goods:\n"
        result += f"{self._list_by_columns(self.db.GetTable('Goods').GetHeaders(), self.db.GetTable('Goods').List())}\n\n\n"

        result += "Customers:\n"
        result += f"{self._list_by_columns(self.db.GetTable('Customers').GetHeaders(), self.db.GetTable('Customers').List())}\n"

        result += "Order Statuses:\n"
        result += f"{self._list_by_columns(self.db.GetTable('OrderStatuses').GetHeaders(), self.db.GetTable('OrderStatuses').List())}\n\n\n"

        result += "Customer Statuses:\n"
        result += f"{self._list_by_columns(self.db.GetTable('CustomerStatuses').GetHeaders(), self.db.GetTable("CustomerStatuses").List())}\n\n\n"

        result += "===THE END===\n\n"

        return False, result

    def Add_a_new_customer(self):
        statusesTable = self.db.GetTable("CustomerStatuses")

        id_value = self._get_int("Enter ID: ")
        data = self.db.GetTable("Customers").List()
        if id_value in data: return False, "ID already exists"

        name = self._get_str("Enter name: ")
        if not name: return False, "Name cannot be empty"

        city = self._get_str("Enter city: ")
        if not city: return False, "City cannot be empty"

        status_id = self._get_int(f"\n{self._list_by_columns(statusesTable.GetHeaders(), statusesTable.List())}Enter status ID: ")
        if status_id not in statusesTable.List(): return False, "Status ID does not exist"

        new_record = (id_value, name, city, status_id)
        self.db.GetTable("Customers").Insert({id_value: new_record})

        return False, f"Customer '{name}' added successfully"

    def Add_a_new_good(self):
        id_value = self._get_int("Enter ID: ")
        if id_value in self.db.GetTable("Goods").List(): return False, "ID already exists"

        name = self._get_str("Enter name: ")
        if not name: return False, "Name cannot be empty"

        category_name = self._get_str("Enter category name: ")
        if not category_name: return False, "Category name cannot be empty"

        price = self._get_float("Enter price: ")
        amount = self._get_int("Enter amount: ")

        rating = self._get_float("Enter rating (1-5): ")
        if not (1 <= rating <= 5): return False, "Rating must be between 1 and 5"

        new_record = (id_value, name, category_name , price, amount, rating)
        self.db.GetTable("Goods").Insert({id_value: new_record})

        return False, f"Good '{name}' added successfully"

    def Add_a_new_order(self):
        statusesTable = self.db.GetTable("OrderStatuses")
        goodsTable = self.db.GetTable("Goods")

        id_value = self._get_int("Enter ID: ")
        if id_value in self.db.GetTable("Orders").List(): return False, "ID already exists"

        customer_id = self._get_int("Enter customer ID: ")
        if customer_id not in self.db.GetTable("Customers").List(): return False, "Customer ID does not exist"

        list_of_goods = self._get_str("Enter list of goods IDs (comma separated): ")
        list_of_goods_ids = []

        for good_id in list_of_goods.split(","):
            try: good_id = int(good_id.strip())
            except ValueError: return False, "ID must be a number"
            if good_id not in goodsTable.List(): return False, "ID already exists"

            if goodsTable.List()[good_id][4] <= 0: return False, f"Good {good_id} is out of stock"

            list_of_goods_ids.append(good_id)

        for good_id in list_of_goods_ids:
            good = list(goodsTable.List()[good_id])
            good[4] -= 1
            goodsTable.Insert({good_id: tuple(good)})

        date = self._get_date("Enter date (DD-MM-YYYY): ")
        if not date: return False, "Invalid date format"

        status_id = self._get_int(f"\n{self._list_by_columns(statusesTable.GetHeaders(), statusesTable.List())}Enter status ID: ")
        if status_id not in statusesTable.List(): return False, "Status ID does not exist"

        new_record = (id_value, customer_id, list_of_goods_ids, date.strftime("%d-%m-%Y"), status_id)
        self.db.GetTable("Orders").Insert({id_value: new_record})

        return False, f"Order with ID '{id_value}' added successfully"
    
    def Edit_the_order_status(self):
        statusesTable = self.db.GetTable("OrderStatuses")
        
        id_value = self._get_int("Enter order ID: ")
        if id_value not in statusesTable.List(): return False, "ID already exists"

        status_id = self._get_int(f"\n{self._list_by_columns(statusesTable.GetHeaders(), statusesTable.List())}Enter status ID: ")
        if status_id not in statusesTable.List(): return False, "Status ID does not exist"

        orderTables = self.db.GetTable("Orders")
        orderTables.Insert(
            {
                id_value: orderTables.List()[id_value][:4] + (status_id,) + orderTables.List()[id_value][5:]
            }
        )

        return False, f"Order with ID '{id_value}' edited successfully"

    def Delete_the_good(self):
        goodsTable = self.db.GetTable("Goods")
        ordersTable = self.db.GetTable("Orders")

        good_id = self._get_int("Enter good ID: ")
        if good_id not in goodsTable.List(): return False, "ID does not exist"

        for order in ordersTable.List().values():
            if good_id in eval(order[2]): return False, "Good is used in an order and cannot be deleted"

        goodsTable.Remove(good_id)
        return False, f"Good '{good_id}' deleted successfully"

    def Delete_the_customer(self):
        customersTable = self.db.GetTable("Customers")

        customer_id = self._get_int("Enter customer ID: ")
        if customer_id not in customersTable.List(): return False, "ID does not exist"
        for order in self.db.GetTable("Orders").List().values():
            if customer_id == order[1]: return False, "Customer is used in an order and cannot be deleted"

        customersTable.Remove(customer_id)
        return False, f"Customer '{customer_id}' deleted successfully"

    def Show_goods_by_category(self):
        category = self._get_str("Enter category: ").lower()
        filtered = self._filter("Goods", lambda record: record[2].lower() == category)
        return False, self._list_by_columns(self.db.GetTable("Goods").GetHeaders(), filtered)

    def Filter_goods_by_price(self):
        price = self._get_float("Enter min price: ")
        filtered = self._filter("Goods", lambda record: record[3] >= price)
        return False, self._list_by_columns(self.db.GetTable("Goods").GetHeaders(), filtered)

    def Filter_customers_by_city(self):
        city = self._get_str("Enter city: ").lower()
        filtered = self._filter("Customers", lambda record: record[2].lower() == city)
        return False, self._list_by_columns(self.db.GetTable("Customers").GetHeaders(), filtered)

    def Sort_goods_by_price(self):
        data = self.db.GetTable("Goods").List()
        sorted_data = dict(sorted(data.items(), key=lambda pair: pair[1][3], reverse=True))
        return False, self._list_by_columns(self.db.GetTable("Goods").GetHeaders(), sorted_data)

    def Show_top_5_expensive_goods(self):
        data = self.db.GetTable("Goods").List()
        top_5 = dict(sorted(data.items(), key=lambda pair: pair[1][3], reverse=True)[:5])
        return False, self._list_by_columns(self.db.GetTable("Goods").GetHeaders(), top_5)

    def Show_top_5_highest_rated_goods(self):
        data = self.db.GetTable("Goods").List()
        top_5 = dict(sorted(data.items(), key=lambda pair: pair[1][5], reverse=True)[:5])
        return False, self._list_by_columns(self.db.GetTable("Goods").GetHeaders(), top_5)

    def Analyze_goods_stats(self):
        data = list(self.db.GetTable("Goods").List().values())
        if not data: return False, "No data"

        total_value = sum(record[3] * record[4] for record in data)
        max_price = max(data, key=lambda record: record[3])

        counts = {}
        for record in data:
            counts[record[2]] = counts.get(record[2], 0) + 1

        result = f"Total inventory value: {total_value}\n"
        result += f"Most expensive: {max_price[1]} ({max_price[3]})\n"
        result += "Categories count:\n"
        for category, count in counts.items():
            result += f" - {category}: {count}\n"

        return False, result

    def Analyze_total_revenue(self):
        orders = self.db.GetTable("Orders").List().values()
        goods = self.db.GetTable("Goods").List()
        total_revenue = 0

        for order in orders:
            for good_id in eval(order[2]):
                if good_id in goods:
                    total_revenue += goods[good_id][3]

        return False, f"Total store revenue: {total_revenue:.2f}"

    def Analyze_most_popular_item(self):
        orders = self.db.GetTable("Orders").List().values()
        goods = self.db.GetTable("Goods").List()
        counts = {}

        for order in orders:
            for good_id in eval(order[2]):
                counts[good_id] = counts.get(good_id, 0) + 1

        if not counts: return False, "No orders"

        most_popular_id = max(counts.items(), key = lambda pair: pair[1])[0]
        most_popular_name = goods[most_popular_id][1]
        total_orders = counts[most_popular_id]

        return False, f"Most popular: {most_popular_name} ({total_orders} orders)"

    def Analyze_average_price_by_category(self):
        goods = self.db.GetTable("Goods").List().values()
        category_stats = {}

        for good in goods:
            category = good[2]

            if category not in category_stats: category_stats[category] = [0, 0]

            category_stats[category][0] += good[3]
            category_stats[category][1] += 1

        result = "Average prices:\n\n"

        for category, (total_price, count) in category_stats.items():
            result += f"{category}: {total_price / count:.2f}\n"

        return False, result

    def Find_by_partial_name(self):
        name_part = self._get_str("Enter name part: ").lower()
        goods_table = self.db.GetTable("Goods")
        goods = goods_table.List()

        filtered_goods = {key: record for key, record in goods.items() if name_part in record[1].lower()}

        return False, self._list_by_columns(goods_table.GetHeaders(), filtered_goods)

    def Export_analytics_to_file(self):
        _, goods_stats = self.Analyze_goods_stats()
        _, total_revenue = self.Analyze_total_revenue()

        filename = "store_statistics.txt"

        try:
            with open(filename, "w") as f:
                f.write("Start of Report\n\n")
                f.write(goods_stats)
                f.write(f"\ntotal_revenue\n")
                f.write("\nEnd of Report")

            return False, f"Statistics exported successfully to {filename}"
        except Exception as error:
            return False, f"Failed to export: {str(error)}"

    def Exit(self):
        return True, "Exiting program"