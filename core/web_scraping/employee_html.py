import requests
from bs4 import BeautifulSoup
import json
import re

class TableNotFoundError(Exception):
    def __init__(self, table_id):
        super().__init__(f"table {table_id} not found")

class HD:
    def __init__(self):
        # attributes
        self.url = "https://thrive.dnaunion.com/ext-numbers/"
        # send request
        response = requests.get(self.url, timeout=10)
        response.encoding = "utf-8"
        # find data
        soup = BeautifulSoup(response.text, "html.parser")
        self.text = self._extract(soup)
        self.title = soup.title.string.strip() if soup.title else ""
        # create chunks
        self.chunks = []
        self._create_chunk(soup)
        # create json file
        self._to_json("./data/data.json")

    def _create_chunk(self, soup: BeautifulSoup):
        table = soup.find("table", id="tablepress-1")
        if not table:
            raise TableNotFoundError("tablepress-1")
        rows = table.select("tbody tr")

        for r in rows:
            cols = [c.get_text(strip=True) for c in r.select("td")]
            if len(cols) == 5:
                self.chunks.append({
                    "نام نمایشی در تلفن": cols[0],
                    "شماره داخلی": cols[1],
                    "شرکت": cols[2],
                    "نام و نام خانوادگی": cols[3],
                    "پست الکترونیک": cols[4],
                })

    def _extract(self, soup: BeautifulSoup) -> str:
        for tag in soup([
            "script", "style", "nav", "footer",
            "header", "aside", "form"
        ]):
            tag.decompose()

        text = soup.get_text("\n")
        lines = [l.strip() for l in text.splitlines()]
        lines = [l for l in lines if len(l) > 30]

        text = " ".join(lines)
        text = text.replace("ي", "ی").replace("ك", "ک")
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def _to_json(self, path):
        with open(path, "w", encoding="utf8") as f:
            json.dump(self.chunks, f, ensure_ascii=False, indent=2)