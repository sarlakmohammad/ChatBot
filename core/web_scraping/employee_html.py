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
        # Remove non-relevant elements
        selectors_to_remove = [
            "script", "style", "nav", "footer", "header", "aside", "form",
            ".elementor-location-popup",  # Remove popups
            "[class*='menu']", "[class*='account']", "[class*='login']", "[class*='wd-nav']",
            "[class*='elementor-nav-menu']",
            "[id*='menu']", "[id*='login']", "[class*='wd-dropdown']", "[class*='booknetic']"
        ]
        for selector in selectors_to_remove:
            for tag in soup.select(selector):
                tag.decompose()

        # Get main content (article if present, else body)
        main_content = soup.find('article', id=lambda x: x and 'post-' in x)
        if not main_content:
            main_content = soup.body  # Fallback to body

        # Extract page title explicitly as the first header (from <title> or first h1)
        page_title = soup.title.get_text(strip=True) if soup.title else ""
        if not page_title:
            first_h1 = main_content.find('h1')
            page_title = first_h1.get_text(strip=True) if first_h1 else "Untitled Page"
        page_title = re.sub(r"\s+", " ", page_title).strip()  # Clean title

        sections = []
        current_section = {"type": "title", "text": page_title,
                           "content": []}  # Start with title section using page title
        seen_texts = set()
        processed_tables = set()  # to track processed tables and skip their inner elements

        # Loop over elements in document order (recursive to traverse tree)
        for element in main_content.find_all(True, recursive=True):
            # New: Skip if element is inside a processed table
            if any(parent in processed_tables for parent in element.find_parents("table")):
                continue

            text = element.get_text(strip=True)
            if not text or len(text) < 10:
                continue
            if text in seen_texts:
                continue

            # Detect headers (h-tags or accordion/title classes) - expanded to include more classes for titles
            header_classes = ['e-n-accordion-item-title-text', 'title', 'elementor-heading-title', 'wd-heading',
                              'section-title', 'elementor-widget-heading', 'wd-title', 'e-n-accordion-item-title']
            if element.name in ["h1", "h2", "h3", "h4", "h5", "h6"] or \
                    (element.get('class') and any(cls in header_classes for cls in element.get('class', []))):
                if current_section and (current_section["content"] or current_section["text"]):
                    seen_texts.add(text)
                    sections.append(current_section)
                current_section = {"type": "header", "text": text, "content": []}
            else:
                if element.name == "table":
                    processed_tables.add(element)  # Mark table as processed
                    rows = element.find_all("tr")
                    if rows:
                        header_row = " | ".join([cell.get_text(strip=True) for cell in rows[0].find_all(["td", "th"])])
                        current_section["content"].append({"type": "table_header", "text": header_row})
                        for row in rows[1:]:
                            row_text = " | ".join([cell.get_text(strip=True) for cell in row.find_all(["td", "th"])])
                            if row_text and row_text not in seen_texts:
                                seen_texts.add(row_text)
                                current_section["content"].append({"type": "table_row", "text": row_text})
                elif element.name in ["p", "div"]:
                    # Skip if contains table to avoid duplicates
                    if element.find("table"):
                        continue
                    if text not in seen_texts:
                        seen_texts.add(text)
                        current_section["content"].append({"type": element.name, "text": text})
                elif element.name == "li":
                    if text not in seen_texts:
                        seen_texts.add(text)
                        current_section["content"].append({"type": "li", "text": text})

        if current_section and (current_section["content"] or current_section["text"]):
            sections.append(current_section)

        # Cleanup text (normalize Persian chars, no bidi for logical storage)
        def clean_text(row_txt):
            clean_txt = row_txt.replace("ي", "ی").replace("ك", "ک")
            return re.sub(r"\s+", " ", clean_txt).strip()

        for sec in sections:
            sec["text"] = clean_text(sec["text"])
            for cont in sec["content"]:
                cont["text"] = clean_text(cont["text"])

        full_text_parts = []
        for sec in sections:
            full_text_parts.append(sec["text"])
            for cont in sec["content"]:
                full_text_parts.append(cont["text"])
        full_text = "\n\n".join(full_text_parts)

        return full_text

    def _to_json(self, path):
        with open(path, "w", encoding="utf8") as f:
            json.dump(self.chunks, f, ensure_ascii=False, indent=2)

# debug
if __name__ == "__main__":
    test = HD()
    with open(r"C:\Users\m.sarlak\Desktop\ChatBot\test\full_text.txt", "w", encoding="utf8") as f:
        f.write(test.text)