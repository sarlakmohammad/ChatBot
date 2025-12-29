from bs4 import BeautifulSoup
import re

def extract_structured_text(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    # deleting unrelated tags
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()

    body = soup.body
    if not body:
        return {"full_text": "", "sections": []}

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
            elif element.name == "tr": # for tables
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

    return {"full_text": full_text,
            "chunks": [sec for sec in sections if sec["text"]]}  # meaningful chunks