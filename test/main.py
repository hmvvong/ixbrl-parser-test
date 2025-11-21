import os
import json
from bs4 import BeautifulSoup

INPUT_DIR = "input"
OUTPUT_DIR = "output"

def get_input_file():
    for f in os.listdir(INPUT_DIR):
        if f.lower().endswith((".htm", ".html")):
            return os.path.join(INPUT_DIR, f)
    raise FileNotFoundError("No HTML file found in input folder.")

def get_table_title(tag):
    # 找 fact 所属表格标题
    p = tag.parent
    while p:
        if p.name == "table":
            t = p.find_previous(["h1", "h2", "h3", "b"])
            return t.get_text(strip=True) if t else ""
        p = p.parent
    return ""

def is_in_table(tag):
    # 判断 fact 是否在 <table> 结构内
    return tag.find_parent("table") is not None

def get_row_label(node):
    # 取所在行的第一列作为 label
    row = node.find_parent("tr")
    if not row:
        return ""
    cells = row.find_all("td")
    if not cells:
        return ""
    return cells[0].get_text(strip=True)

def parse_ixbrl(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f, "lxml")

    nodes = soup.find_all(["ix:nonfraction", "ix:nonnumeric"])
    items = []

    for n in nodes:
        if not is_in_table(n):
            continue  # 过滤掉不在 table 中的 fact

        tag = n.get("name", "")
        items.append({
            "label": get_row_label(n),
            "tag": tag,
            "value": n.get_text(strip=True),
            "table": get_table_title(n)
        })

    return items

if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    input_file = get_input_file()
    data = parse_ixbrl(input_file)

    with open(os.path.join(OUTPUT_DIR, "output.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
