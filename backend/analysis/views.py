import json
from django.http import JsonResponse, HttpResponseBadRequest
from .data import metric_trend, filter_area, compare_metric, areas, ingest_text

def health(request):
    return JsonResponse({"ok": True, "areas": areas()})

def parse_query(text):
    s = str(text or "").lower()
    if "compare" in s or " vs " in s:
        metric = "demand" if "demand" in s else "price"
        parts = [p.strip() for p in s.replace("compare", "").replace(" vs ", " and ").split(" and ") if p.strip()]
        found = []
        for a in areas():
            al = a.lower()
            for p in parts:
                if al in p:
                    found.append(a)
        found = list(dict.fromkeys(found))[:5]
        return {"type": "compare", "areas": found, "metric": metric}
    metric = "demand" if "demand" in s else "price"
    name = None
    for a in areas():
        if a.lower() in s:
            name = a
            break
    years = 3
    for token in s.split():
        if token.isdigit():
            years = int(token)
            break
    if "growth" in s or "over" in s:
        return {"type": "growth", "area": name, "years": years, "metric": "price"}
    return {"type": "single", "area": name, "metric": metric}

def summarize_area(name):
    rows = filter_area(name)
    if not rows:
        return f"No data for {name}"
    out = []
    for c in ["price", "demand"]:
        vals = {}
        for r in rows:
            y = r.get("year")
            v = r.get(c)
            if y is None or v is None:
                continue
            if y not in vals:
                vals[y] = []
            vals[y].append(float(v))
        if not vals:
            continue
        ys = sorted(vals.keys())
        seq = [sum(vals[y]) / len(vals[y]) for y in ys]
        tr = "up" if len(seq) > 1 and seq[-1] >= seq[0] else "down"
        out.append(f"{c} trend {tr}, latest {round(seq[-1], 2)}")
    return f"{name}: " + ", ".join(out)

def query(request):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")
    try:
        body = json.loads(request.body.decode("utf-8"))
    except Exception:
        body = {}
    text = body.get("query", "")
    intent = parse_query(text)
    if intent["type"] == "compare":
        metric = intent["metric"]
        names = intent["areas"]
        data = compare_metric(names, metric)
        labels = sorted({y for arr in data.values() for (y, _) in arr})
        datasets = []
        for n in names:
            m = dict(data.get(n, []))
            datasets.append({"label": n, "data": [m.get(y, None) for y in labels]})
        return JsonResponse({
            "summary": " vs ".join(names) + f" {metric} trend",
            "chart": {"labels": labels, "datasets": datasets},
            "table": {n: filter_area(n)[:50] for n in names}
        })
    if intent["type"] == "growth":
        name = intent.get("area")
        years = intent.get("years", 3)
        arr = metric_trend(name, "price")
        arr = sorted(arr)[-years:]
        labels = [y for (y, _) in arr]
        values = [v for (_, v) in arr]
        growth = None
        if len(values) >= 2 and values[0] not in [None] and values[-1] not in [None]:
            growth = round(((values[-1] - values[0]) / values[0]) * 100, 2) if values[0] else None
        return JsonResponse({
            "summary": f"Price growth for {name} over {years} years: {growth}%",
            "chart": {"labels": labels, "datasets": [{"label": name, "data": values}]},
            "table": filter_area(name)[:50]
        })
    name = intent.get("area")
    metric = intent.get("metric")
    arr = metric_trend(name, metric)
    labels = [y for (y, _) in arr]
    values = [v for (_, v) in arr]
    return JsonResponse({
        "summary": summarize_area(name),
        "chart": {"labels": labels, "datasets": [{"label": name, "data": values}]},
        "table": filter_area(name)[:50]
    })

def upload(request):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")
    text = None
    if request.FILES.get("file"):
        text = request.FILES["file"].read().decode("utf-8", errors="ignore")
    else:
        try:
            body = json.loads(request.body.decode("utf-8"))
        except Exception:
            body = {}
        text = body.get("text")
    if not text:
        return HttpResponseBadRequest("No data")
    ingest_text(text)
    return JsonResponse({"ok": True, "areas": areas(), "count": len(filter_area(areas()[0])) if areas() else 0})
