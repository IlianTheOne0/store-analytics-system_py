import os
import json

class Db:
    def __init__(self, filename = "database.json"):
        self._tables = {}
        self._filename = filename

    def CreateTable(self, name, table):
        self._tables[name] = table

    def GetTable(self, name):
        return self._tables.get(name)

    def SaveToJson(self):
        with open(self._filename, 'w') as file: json.dump({name: table.List() for name, table in self._tables.items()}, file, indent = 2)
        print("Data saved successfully.")

    def LoadFromJson(self):
        if os.path.exists(self._filename):
            with open(self._filename, 'r') as file:
                loaded = json.load(file)
                for table in loaded:
                    for key, value in loaded[table].items():
                        self.GetTable(table).Insert({int(key): tuple(value)})
            return True
        return False

class Table:
    def __init__(self, _headers = None):
        self._headers = _headers if _headers is not None else []
        self._instance = {}

    def Insert(self, value):
        if not type(value) is dict:
            raise ValueError("Data must be in {id: tuple} format")
        self._instance.update(value)
        return True

    def Remove(self, key):
        if key in self._instance:
            del self._instance[key]
            return True
        return False

    def List(self):
        return self._instance

    def GetHeaders(self):
        return self._headers