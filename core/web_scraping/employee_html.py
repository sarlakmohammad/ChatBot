import requests
from bs4 import BeautifulSoup
import json
import re
from pathlib import Path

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
        self._to_json(Path(r"C:\Users\m.sarlak\Desktop\ChatBot\data\employee.json"))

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
        # deleting unrelated tags
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()

        body = soup.body
        if not body:
            return ""

        sections = []
        current_section = {"type": "unknown", "text": ""}

        # structured extracting
        for element in body.recursiveChildGenerator():
            if not isinstance(element, str):  # only tags
                if element.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
                    if current_section["text"]:
                        sections.append(current_section)
                    current_section = {"type": "header", "text": element.get_text(strip=True)}
                elif element.name == "p":
                    if current_section["text"]:
                        sections.append(current_section)
                    current_section = {"type": "paragraph", "text": element.get_text(strip=True)}
                elif element.name == "li":
                    current_section["text"] += "\n- " + element.get_text(strip=True)
                elif element.name == "tr":  # for tables
                    row_text = " | ".join([cell.get_text(strip=True) for cell in element.find_all(["td", "th"])])
                    current_section["text"] += "\n" + row_text
                elif element.name == "div" and element.get_text(strip=True):  # general text
                    current_section["text"] += "\n" + element.get_text(strip=True)

        if current_section["text"]:
            sections.append(current_section)

        # cleaning and normalizing
        for sec in sections:
            sec["text"] = sec["text"].replace("ي", "ی").replace("ك", "ک")
            sec["text"] = re.sub(r"\s+", " ", sec["text"]).strip()

        full_text = " ".join([sec["text"] for sec in sections if sec["text"]])

        return full_text

    def _to_json(self, path):
        with open(path, "w", encoding="utf8") as f:
            json.dump(self.chunks, f, ensure_ascii=False, indent=2)
#
# data = HD()
# print(data.text + "\n")
# print(data.title.split()[0] + "\n")
# print(data.chunks)