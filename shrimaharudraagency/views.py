from django.shortcuts import render

# Filler data only. Replace with real queries later; the templates expect the same field names.
COMPANIES = ["Medicare Labs", "Zenith Pharma", "Healwell", "Nova Remedies"]
TYPES = {
    "Tablets": ("Paracetamol 500mg", ["10s", "15s", "30s"], 28),
    "Syrups": ("Cough Relief Syrup", ["60 ml", "100 ml", "200 ml"], 96),
    "Injections": ("Vitamin B12 Injection", ["1 ml", "2 ml"], 142),
    "Ointments": ("Pain Relief Gel", ["15 g", "30 g", "50 g"], 118),
}
# Colour tag per type; the templates map it to Tailwind colours
TONES = {"Tablets": "teal", "Syrups": "violet", "Injections": "sky", "Ointments": "rose"}
TONE_CYCLE = ["teal", "violet", "sky", "rose"]
SCHEMES = ["10 + 1", "", "20 + 3", "5 + 1", "", "12 + 1"]       # "" = no scheme
RATE_FACTORS = [0.78, 0.80, 0.82, 0.76]                         # rate as a share of MRP


def _products():
    items = []
    for c_idx, company in enumerate(COMPANIES):
        for t_idx, (type_name, (name, sizes, base_mrp)) in enumerate(TYPES.items()):
            n = c_idx * len(TYPES) + t_idx
            mrp = base_mrp + c_idx * 6 + t_idx * 2
            rate = round(mrp * RATE_FACTORS[n % 4])
            items.append({
                "name": name,
                "company": company,
                "type": type_name,
                "sizes": sizes,
                "mrp": mrp,
                "rate": rate,
                "margin": round((mrp - rate) * 100 / mrp),
                "scheme": SCHEMES[n % len(SCHEMES)],
                "tone": TONES[type_name],
                "image": None,   # None -> template shows a sized placeholder
                "url": "#",
            })
    return items


def landing(request):
    group_by = "type" if request.GET.get("group") == "type" else "company"
    products = _products()

    keys = list(TYPES.keys()) if group_by == "type" else COMPANIES
    groups = [
        {
            "title": key,
            "tone": TONES[key] if group_by == "type" else TONE_CYCLE[i % 4],
            "products": [p for p in products if p[group_by] == key],
            "see_more_url": "#",
        }
        for i, key in enumerate(keys)
    ]

    return render(request, "landing.html", {
        "new_arrivals": products[:4],
        "groups": groups,
        "group_by": group_by,
    })