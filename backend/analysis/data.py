import os
import time
import requests
from openpyxl import load_workbook

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CACHE_PATH = os.path.join(DATA_DIR, "sample.xlsx")
SHEET_ID = "1BPFvRBLAFFLyQ1EDJ4ogXt8HYCUXhM80"
EXPORT_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx"

_rows = None
_loaded_at = 0.0

def ensure_data_dir():
    if not os.path.isdir(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)

def download_if_needed():
    ensure_data_dir()
    stale = not os.path.isfile(CACHE_PATH) or (time.time() - os.path.getmtime(CACHE_PATH) > 86400)
    if stale:
        r = requests.get(EXPORT_URL, timeout=30)
        r.raise_for_status()
        with open(CACHE_PATH, "wb") as f:
            f.write(r.content)

def normalize_name(name):
    n = str(name or "").strip().lower()
    if "year" in n:
        return "year"
    if "area" in n or "locality" in n or "location" in n:
        return "area"
    if "price" in n:
        return "price"
    if "demand" in n:
        return "demand"
    if "size" in n or "sq" in n:
        return "size"
    return n

def to_number(x):
    try:
        return float(x)
    except Exception:
        try:
            return int(str(x))
        except Exception:
            return None

def load_rows():
    global _rows, _loaded_at
    if _rows is not None and time.time() - _loaded_at < 300:
        return _rows
    download_if_needed()
    wb = load_workbook(CACHE_PATH)
    ws = wb[wb.sheetnames[0]]
    headers = [normalize_name(c.value) for c in next(ws.iter_rows(min_row=1, max_row=1))[0:len(ws[1])]]
    rows = []
    for row in ws.iter_rows(min_row=2):
        values = [c.value for c in row]
        obj = {}
        for i, v in enumerate(values):
            key = headers[i] if i < len(headers) else f"col{i}"
            obj[key] = v
        if obj.get("year") is None or obj.get("area") in [None, ""]:
            continue
        obj["year"] = to_number(obj.get("year"))
        for k in ["price", "demand", "size"]:
            if k in obj:
                obj[k] = to_number(obj.get(k))
        rows.append(obj)
    _rows = rows
    _loaded_at = time.time()
    return _rows

def _is_area_line(s):
    t = str(s or "").strip()
    if not t:
        return False
    if t.lower() == "pune":
        return False
    has_alpha = any(ch.isalpha() for ch in t)
    has_digit = any(ch.isdigit() for ch in t)
    if has_alpha and not (t.replace("-", "").replace(",", "").replace(".", "").isdigit()):
        return True
    return False

def _to_float(s):
    t = str(s or "").strip()
    if not t:
        return None
    if "-" in t and t.replace("-", "").replace(".", "").replace(",", "").isdigit():
        return None
    try:
        return float(t.replace(",", ""))
    except Exception:
        return None

def _to_int(s):
    t = str(s or "").strip()
    if not t:
        return None
    if any(ch.isalpha() for ch in t):
        return None
    if "." in t:
        return None
    try:
        return int(t.replace(",", ""))
    except Exception:
        return None

def ingest_text(text):
    global _rows, _loaded_at
    lines = [l.strip() for l in str(text or "").splitlines() if l.strip()]
    i = 0
    rows = []
    while i < len(lines):
        if not _is_area_line(lines[i]):
            i += 1
            continue
        area = lines[i].strip()
        i += 1
        if i >= len(lines):
            break
        y = _to_int(lines[i])
        if y is None:
            i += 1
            continue
        year = y
        i += 1
        if i < len(lines):
            i += 1
        if i < len(lines):
            i += 1
        if i < len(lines):
            i += 1
        group = []
        while i < len(lines) and not _is_area_line(lines[i]):
            group.append(lines[i])
            i += 1
        floats = []
        for g in group:
            v = _to_float(g)
            if v is not None and 5000 <= v <= 40000:
                floats.append(v)
        price = None
        if len(floats) >= 4:
            price = sum(floats[-4:]) / 4.0
        ints = []
        for g in group:
            v = _to_int(g)
            if v is not None and 10 <= v <= 50000:
                ints.append(v)
        demand = max(ints) if ints else None
        rows.append({"area": area, "year": year, "price": price, "demand": demand})
    _rows = rows
    _loaded_at = time.time()
    return _rows

def areas():
    names = set()
    for r in load_rows():
        a = str(r.get("area") or "").strip()
        if a:
            names.add(a)
    return sorted(names)

def filter_area(name):
    n = str(name or "").strip().lower()
    return [r for r in load_rows() if str(r.get("area") or "").strip().lower() == n]

def metric_trend(name, metric):
    arr = filter_area(name)
    if not arr:
        return []
    bucket = {}
    for r in arr:
        y = r.get("year")
        v = r.get(metric)
        if y is None or v is None:
            continue
        if y not in bucket:
            bucket[y] = []
        bucket[y].append(float(v))
    out = []
    for y in sorted(bucket.keys()):
        vals = bucket[y]
        out.append((int(y), sum(vals) / len(vals)))
    return out

def compare_metric(names, metric):
    res = {}
    for n in names:
        res[n] = metric_trend(n, metric)
    return res
