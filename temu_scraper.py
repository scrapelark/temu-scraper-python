"""Shared helpers: run the Temu Scraper on Apify and save its rows to CSV.

Actor: https://apify.com/scrapelark/temu-scraper
"""

import csv
import os
import sys
from datetime import timedelta
from decimal import ROUND_UP, Decimal
from pathlib import Path

from apify_client import ApifyClient

ACTOR_ID = "scrapelark/temu-scraper"
# CSV files go next to the scripts, also when cron or Task Scheduler starts them from another folder.
HERE = Path(__file__).resolve().parent

# Prices on Apify's free plan, from the actor's Pricing tab. Paid Apify plans pay less.
# Rows without data are free: a search Temu did not answer, a product that is gone.
PRICE_PER_SEARCH_RESULT_USD = Decimal("0.0015")  # $1.50 per 1,000 search results
PRICE_PER_PRODUCT_USD = Decimal("0.0075")  # $7.50 per 1,000 products with full details


def run_temu(run_input):
    """Run the actor once. Returns (search rows, product rows), only the rows with data."""
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("APIFY_TOKEN is not set. See Setup in the README.")

    search_rows = len(run_input.get("searchQueries", [])) * run_input.get("maxResults", 40)
    products = len(run_input.get("productUrls", []))
    if run_input.get("fullDetails"):
        products += search_rows
    products = min(products, run_input.get("maxItems", 100))
    cost = PRICE_PER_SEARCH_RESULT_USD * search_rows + PRICE_PER_PRODUCT_USD * products
    most = cost.quantize(Decimal("0.01"), rounding=ROUND_UP)
    print(f"Asking Temu: up to {search_rows} search results and {products} products with full details, at most ${most}")

    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(
        run_input=run_input,
        # A safety cap on top of the numbers above: room for one more row and the run's start fee, so the run
        # ends as "finished", not "stopped at your spending limit". It never returns more than you asked for.
        max_total_charge_usd=cost + PRICE_PER_PRODUCT_USD + Decimal("0.001"),
        run_timeout=timedelta(minutes=20),
        logger=None,  # don't copy the actor's own log into this terminal
    )
    if run is None or run.status != "SUCCEEDED":
        status = run.status if run is not None else "not started"
        sys.exit(f"The run did not finish ({status}). Open it in Apify Console > Runs to see why.")

    rows = list(client.dataset(run.default_dataset_id).iterate_items())
    for row in rows:
        if row.get("status") == "failed":
            what = row.get("searchQuery") or row.get("productUrl") or row.get("productId")
            print(f"No answer for this one (free), run it again later: {what}")
        elif row.get("status") == "not_found":
            print(f"Temu says this product does not exist (free): {row.get('productUrl') or row.get('productId')}")

    found = [row for row in rows if row.get("status") == "ok"]
    search = [row for row in found if row.get("type") == "search_result"]
    details = [row for row in found if row.get("type") == "product"]
    print(f"Got {len(search)} search results and {len(details)} products with full details.\n")
    return search, details


def save_csv(name, rows, columns, add=False):
    """Save rows to a CSV file that Excel and Google Sheets open with the right characters.

    add=True puts the rows under the ones already in the file.
    """
    path = HERE / name
    new_file = not (add and path.exists())
    with open(path, "w" if new_file else "a", newline="", encoding="utf-8-sig" if new_file else "utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {len(rows)} rows to {path}")


def show(value, digits=None):
    """A number for the terminal, or "?" when Temu does not show it. digits=2 for a price: 4 is "4.00"."""
    if value is None:
        return "?"
    if digits is not None:
        return f"{value:.{digits}f}"
    return str(value)
