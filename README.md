# How to Scrape Temu in Python: Search Results, Best Sellers and a Price Tracker

Three small Python scripts that get Temu data with the [Temu Scraper](https://apify.com/scrapelark/temu-scraper) on
Apify: search results with price, crossed-out price, rating and sold count, and full product details with every
variant's own price and stock number, saved to CSV. UK store, prices in GBP. One Python package to install, no HTML
parsing and no Temu login.

**Cost:** $1.50 per 1,000 search results and $7.50 per 1,000 products with full details, less on paid Apify plans. You
pay only for rows with data. Every script prints the most its run can cost and sets that as a hard cap. Apify's free
plan includes $5 of usage every month.

## What you get

**For each search result**

- **Price, crossed-out price and discount** (`price`, `originalPrice`, `discountPercentage`)
- **Sold count as a number** (`sold`): `250000` for "250K+ sold", so you can sort on it
- Rating, number of reviews, the place in the list (`position`), whether the card is an ad (`isAd`)
- Title, photo and product link (`productUrl`)

**For each product with full details**

- **Every variant** (colour, size, pack) with its own **price, crossed-out price, stock number and sold count**
- The seller, every delivery option with its dates and cost, the returns line
- All photos, the specifications and the category

One real row of each kind is in [`sample-output.json`](./sample-output.json).

## Requirements

- Python 3.11 or newer
- An [Apify account](https://console.apify.com/sign-up) (the free plan works)
- Your Apify API token from [Console > Settings > API & Integrations](https://console.apify.com/settings/integrations)

## Setup

macOS or Linux:

```bash
git clone https://github.com/scrapelark/temu-scraper-python.git
cd temu-scraper-python
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export APIFY_TOKEN=your_token
```

Windows (PowerShell):

```powershell
git clone https://github.com/scrapelark/temu-scraper-python.git
cd temu-scraper-python
py -3 --version            # needs 3.11 or newer
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:APIFY_TOKEN = "your_token"
```

The token stays set until you close the terminal. Run the scripts with `.venv/bin/python` (macOS, Linux) or
`.venv\Scripts\python` (Windows). Each script has its settings at the top; change them there.

## 1. Search: `search.py`

One keyword, 40 products, in the order a UK shopper sees them. Set `SORT` to `top_sales`, `newest`,
`price_low_to_high` or `price_high_to_low` for another order. At most $0.06.

```bash
.venv/bin/python search.py
```

A real run (29 December 2026), first 8 of 40 rows:

```
Asking Temu: up to 40 search results and 0 products with full details, at most $0.06
Got 40 search results and 0 products with full details.

  #   Price     Was    Sold Stars Reviews  Title
  1    4.30    5.32    9900   4.8     586  Foldable LED desk lamp with eye protection, dual power suppl
  2    3.85    3.94    2000   4.7      31  Rechargeable LED Desk Lamp, 800 Mah Battery, USB Charging, 3
  3   10.43   15.64    4100   4.7     311  [New high brightness glare-free] Smart LED Desk Lamp | Dual-
  4   10.97   12.02    1000   4.6      72  Multi-Functional Dual Head Eye Protection LED Desk Lamp with
  5    7.90    8.56   38000   4.8    1807  [16-Color Dimmable Lamp] 16-Color Dimmable Water Ripple Lamp
  6   14.58       ?    3200   4.9      38  [USB Powered] LED Night Light, Moon Arc Eye-Care Desk Lamp, 
  7   11.67       ?      42     ?       ?  3-color + 3-mode Desk Lamp, Stepless Dimming LED Night Light
  8    7.49    9.58   22000   4.8    2785  LED Table Lamp/Eye Care/Three-Color Adjustable Light/Suitabl
...
Saved 40 rows to .../temu-scraper-python/results.csv
```

The products go to `results.csv`. "Was" is the crossed-out price; `?` means Temu shows none.

One list on Temu holds about 40 products. Ask for more (up to 200) and the products of the other orders follow the
list you picked, each product once; the `sort` column says which list a row came from. In our tests on 29 December 2026
a search of 200 gave 164 to 193 different products.

## 2. Best sellers: `best_sellers.py`

Product research for several keywords at once: the Top sales list of each keyword, only products with 1,000 or more
sold. A product that comes up for more than one keyword is kept once, then everything is ranked by the number sold. It
prints the top 20 and saves all of them to `best_sellers.csv`. At most $0.18 (3 keywords x 40 products).

A real run (29 December 2026, "phone case", "desk lamp" and "dog toys"), first 8:

```
Asking Temu: up to 120 search results and 0 products with full details, at most $0.18
Got 120 search results and 0 products with full details.

    Sold   Price     Was Stars Reviews  Keyword      Title
  850000    1.79       ?   4.8   42922  phone case   Phone Case: Magical Luxury Matte Translucent Shock
  500000    3.33       ?   4.7    9751  phone case   Phone Case: for iPhone 17 Air 16e 16 15 14 13 12 1
  450000    1.21    1.49   4.7   26177  phone case   The Transparent Magnetic Phone Case Is Suitable fo
  350000    0.97       ?   4.7   32183  phone case   Phone Case - Soft Matte Phone Case with Precise Ho
  300000    0.93       ?   4.7   25884  dog toys     1pc Dog Ball Toys for Small Dogs Interactive Elast
  300000    3.78    5.17   4.8   26816  dog toys     Pet Interactive Rolling Sound Ball Toy, Dog IQ Tra
  300000    1.61       ?   4.8   23502  phone case   Phone Case: Luxury Magnetic Wireless Charge Phone 
  300000    1.12       ?   4.8    9993  phone case   Premium Transparent Soft TPU Shock-Resistant Case 
...
```

- `MIN_SOLD = 10000`: only products with 10,000 or more sold
- `MAX_PRICE = 5`: only products up to 5 pounds

## 3. Price and stock tracker: `price_tracker.py`

What do your products cost today, how many are left, and what changed since the last run? Each run reads the products
in `PRODUCTS` (links or product IDs) and adds one line per variant to `prices.csv`: time, variant, price, crossed-out
price, stock and sold count. From the second run on it prints what changed: a new price, a new stock number, a
variant that sold out, is new or is gone from the page. $0.0075 per product a run, so 2 products every day are about
$0.45 a month.

A real run (29 December 2026):

```
Asking Temu: up to 0 search results and 2 products with full details, at most $0.02
Got 0 search results and 2 products with full details.

  Price     Was  Stock    Sold  Variant                  Title
   2.21    4.36    573   21881  Color: Blue              Winter Plush Knitted Hat, Unisex Thick W
   2.57    5.06    557   38865  Color: Black             Winter Plush Knitted Hat, Unisex Thick W
   2.42    5.01    626    8009  Color: Khaki             Winter Plush Knitted Hat, Unisex Thick W
   3.27    3.61   1000  128066  Quantity: 6 rolls        BLUE ROLLS - 6 x Centrefeed Rolls | 2 Pl
```

And the end of the next run, a few minutes later:

```
Since the last run:
  stock 573 -> 572: Winter Plush Knitted Hat, Unis (Color: Blue)
```

Run it every day at 8:00:

- **macOS or Linux** (`crontab -e`):
  ```
  0 8 * * * APIFY_TOKEN=your_token /path/to/temu-scraper-python/.venv/bin/python /path/to/temu-scraper-python/price_tracker.py >> /path/to/temu-scraper-python/price_tracker.log 2>&1
  ```
- **Windows:** save the token once with `setx APIFY_TOKEN "your_token"`, open a new terminal, then:
  ```powershell
  schtasks /create /tn "Temu price tracker" /sc daily /st 08:00 /tr "C:\path\to\temu-scraper-python\.venv\Scripts\python.exe C:\path\to\temu-scraper-python\price_tracker.py"
  ```

The CSV files are saved next to the scripts, so this works from any folder. No computer on all day? Schedule the actor
itself in [Apify Console > Schedules](https://console.apify.com/schedules) and read the results there.

## Search, then full details in one run

A search row has one price. For every variant of every product a search finds, add `fullDetails`. Each product then
gives two rows, a search row and a product row, so keep the numbers small:

```python
from temu_scraper import run_temu

# 5 search results at $0.0015 and 5 products at $0.0075: at most $0.05
search_rows, products = run_temu(
    {"searchQueries": ["desk lamp"], "maxResults": 5, "fullDetails": True, "maxItems": 5}
)
for product in products:
    variants = product.get("variants") or []
    print(len(variants), "variants,", product.get("totalStock"), "in stock:", product["title"][:50])
```

## Notes

- The UK store only for now: prices are what a shopper in the United Kingdom sees, in GBP.
- Temu does not always answer. A search or a product then comes back without data, the script says so, and that row is
  free. Run it again later.
- A product Temu says does not exist is free too.
- Excel shows long product IDs like `606214364703674` as rounded numbers. Use the `productUrl` column, open the file
  in Google Sheets, or import it in Excel with Data > From Text/CSV and set `productId` to Text.
- Not affiliated with Temu. We (ScrapeLark) built the actor, and it is paid per result. The links have no affiliate
  codes.

## Links

- [Temu Scraper](https://apify.com/scrapelark/temu-scraper) on Apify, with ready examples:
  [price tracker](https://apify.com/scrapelark/temu-scraper/examples/temu-price-tracker-uk),
  [best sellers by keyword](https://apify.com/scrapelark/temu-scraper/examples/temu-best-sellers-by-keyword),
  [export a search to CSV](https://apify.com/scrapelark/temu-scraper/examples/export-temu-search-to-csv)
- [Apify Python client docs](https://docs.apify.com/api/client/python/)
- The same for AliExpress: [search in Python](https://github.com/scrapelark/aliexpress-search-scraper-python) and
  [product details in Node.js](https://github.com/scrapelark/how-to-scrape-aliexpress-product-details-in-nodejs)

Questions or a missing field? Open an issue here or on the actor's Issues tab.

## License

MIT
