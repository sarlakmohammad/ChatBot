import requests
from bs4 import BeautifulSoup
import json

class TableNotFoundError(Exception):
    def __init__(self, table_id):
        super().__init__(f"table {table_id} not found")

class HD:
    def __init__(self):
        # declaration data
        self.data = []
        self.__url = "https://thrive.dnaunion.com/ext-numbers/"

        # send request
        response = requests.get(self.__url)
        response.encoding = "utf-8"

        # find data
        soup = BeautifulSoup(response.text, "html.parser")
        table = soup.find("table", id="tablepress-1")
        if not table:
            raise TableNotFoundError("tablepress-1")
        rows = table.select("tbody tr")

        for r in rows:
            cols = [c.get_text(strip=True) for c in r.select("td")]
            if len(cols) == 5:
                self.data.append({
                    "نام نمایشی در تلفن": cols[0],
                    "شماره داخلی": cols[1],
                    "شرکت": cols[2],
                    "نام و نام خانوادگی": cols[3],
                    "پست الکترونیک": cols[4],
                })

    def to_json(self, path):
        with open(path, "w", encoding="utf8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)