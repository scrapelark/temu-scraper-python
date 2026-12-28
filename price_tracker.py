"""Price and stock tracker: every variant of your Temu products, one line per variant and run.

Each run adds the variants to prices.csv with the time. From the second run on it prints what changed.

Run: python price_tracker.py
"""

import csv
from datetime import datetime, timezone

from temu_scraper import HERE, run_temu, save_csv, show

# Temu product links or product IDs, $0.0075 each a run.
PRODUCTS = [
    "https://www.temu.com/uk/goods.html?goods_id=606214364703674",
    "https://www.temu.com/uk/goods.html?goods_id=604197374262002",
]

COLUMNS = [
    "checkedAt", "productId", "skuId", "variant", "price", "originalPrice", "currency", "stock", "sold", "available",
    "title", "productUrl",
]


def last_run():
    """The lines of the newest run in prices.csv, by (productId, skuId)."""
    path = HERE / "prices.csv"
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8-sig") as file:
        lines = list(csv.DictReader(file))
    newest = max((line["checkedAt"] for line in lines), default=None)
    return {(line["productId"], line["skuId"]): line for line in lines if line["checkedAt"] == newest}


before = last_run()
_, products = run_temu({"productUrls": PRODUCTS, "maxItems": len(PRODUCTS)})

now = datetime.now(timezone.utc).isoformat(timespec="seconds")
lines = []
for product in products:
    for v in product.get("variants") or []:
        lines.append({
            "checkedAt": now,
            "productId": product["productId"],
            "skuId": v["skuId"],
            # "Color: Blue, Size: M"
            "variant": ", ".join(f"{o['name']}: {o['value']}" for o in v.get("options") or []),
            "price": v.get("price"),
            "originalPrice": v.get("originalPrice"),
            "currency": product.get("currency"),
            "stock": v.get("stock"),
            "sold": v.get("sold"),
            "available": v.get("available"),
            "title": product["title"],
            "productUrl": product["productUrl"],
        })

print(f"{'Price':>7} {'Was':>7} {'Stock':>6} {'Sold':>7}  {'Variant':<24} Title")
for line in lines:
    print(
        f"{show(line['price'], 2):>7} {show(line['originalPrice'], 2):>7} {show(line['stock']):>6} {show(line['sold']):>7}"
        f"  {line['variant'][:24]:<24} {line['title'][:40]}"
    )

if before:
    print("\nSince the last run:")
    changes = 0
    for line in lines:
        old = before.get((line["productId"], line["skuId"]))
        name = f"{line['title'][:30]} ({line['variant']})"
        if old is None:
            print(f"  new variant: {name}")
            changes += 1
            continue
        if old["price"] and line["price"] is not None and float(old["price"]) != line["price"]:
            print(f"  price {float(old['price']):.2f} -> {line['price']:.2f}: {name}")
            changes += 1
        if old["stock"] and line["stock"] is not None and int(old["stock"]) != line["stock"]:
            print(f"  stock {old['stock']} -> {line['stock']}: {name}")
            changes += 1
        if old["available"] == "True" and line["available"] is False:
            print(f"  sold out: {name}")
            changes += 1
    if changes == 0:
        print("  nothing changed")

save_csv("prices.csv", lines, COLUMNS, add=True)
