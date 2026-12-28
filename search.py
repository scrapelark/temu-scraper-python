"""Search Temu for one keyword and save the products to results.csv.

Run: python search.py
"""

from temu_scraper import run_temu, save_csv, show

KEYWORD = "desk lamp"
MAX_RESULTS = 40  # search results, $0.0015 each; 1 to 200
# The order of the list: "relevance", "top_sales", "newest", "price_low_to_high" or "price_high_to_low".
SORT = "relevance"

COLUMNS = [
    "position", "sort", "price", "originalPrice", "discountPercentage", "currency", "sold", "soldText", "rating",
    "reviewCount", "isAd", "title", "productUrl", "productId",
]

products, _ = run_temu({"searchQueries": [KEYWORD], "maxResults": MAX_RESULTS, "sort": SORT})

# The rows come in the order the actor gives them: the list you picked first, each product once.
print(f"{'#':>3} {'Price':>7} {'Was':>7} {'Sold':>7} {'Stars':>5} {'Reviews':>7}  Title")
for p in products:
    print(
        f"{p['position']:>3} {show(p['price'], 2):>7} {show(p.get('originalPrice'), 2):>7} {show(p.get('sold')):>7}"
        f" {show(p.get('rating'), 1):>5} {show(p.get('reviewCount')):>7}  {p['title'][:60]}"
    )

save_csv("results.csv", products, COLUMNS)
