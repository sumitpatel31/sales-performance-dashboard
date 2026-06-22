"""
Sales Performance Dataset Generator
Modeled after the popular Kaggle 'Sample - Superstore' dataset
"""
import pandas as pd
import numpy as np
import random
import os

random.seed(42)
np.random.seed(42)

# ── Reference Data ──────────────────────────────────────────────────────────
REGIONS      = ["West", "East", "Central", "South"]
STATES = {
    "West":    ["California","Washington","Oregon","Nevada","Arizona","Colorado","Utah"],
    "East":    ["New York","Pennsylvania","New Jersey","Massachusetts","Virginia","Florida","North Carolina"],
    "Central": ["Texas","Illinois","Ohio","Michigan","Wisconsin","Minnesota","Missouri"],
    "South":   ["Georgia","Tennessee","Alabama","Louisiana","Mississippi","Arkansas","Oklahoma"],
}
CITIES = {
    "California":    ["Los Angeles","San Francisco","San Diego","San Jose"],
    "Washington":    ["Seattle","Spokane"],
    "Oregon":        ["Portland","Eugene"],
    "Nevada":        ["Las Vegas","Reno"],
    "Arizona":       ["Phoenix","Tucson"],
    "Colorado":      ["Denver","Colorado Springs"],
    "Utah":          ["Salt Lake City","Provo"],
    "New York":      ["New York City","Buffalo","Albany"],
    "Pennsylvania":  ["Philadelphia","Pittsburgh"],
    "New Jersey":    ["Newark","Jersey City"],
    "Massachusetts": ["Boston","Worcester"],
    "Virginia":      ["Richmond","Virginia Beach"],
    "Florida":       ["Miami","Orlando","Tampa","Jacksonville"],
    "North Carolina":["Charlotte","Raleigh"],
    "Texas":         ["Houston","Dallas","Austin","San Antonio"],
    "Illinois":      ["Chicago","Rockford"],
    "Ohio":          ["Columbus","Cleveland","Cincinnati"],
    "Michigan":      ["Detroit","Grand Rapids"],
    "Wisconsin":     ["Milwaukee","Madison"],
    "Minnesota":     ["Minneapolis","Saint Paul"],
    "Missouri":      ["Kansas City","Saint Louis"],
    "Georgia":       ["Atlanta","Savannah"],
    "Tennessee":     ["Nashville","Memphis"],
    "Alabama":       ["Birmingham","Montgomery"],
    "Louisiana":     ["New Orleans","Baton Rouge"],
    "Mississippi":   ["Jackson","Biloxi"],
    "Arkansas":      ["Little Rock","Fort Smith"],
    "Oklahoma":      ["Oklahoma City","Tulsa"],
}

CATEGORIES = {
    "Technology":  {
        "Phones":      [("iPhone 14 Pro","Apple",999),("Samsung Galaxy S23","Samsung",849),("Google Pixel 7","Google",599)],
        "Computers":   [("MacBook Pro 14","Apple",1999),("Dell XPS 15","Dell",1499),("HP Spectre x360","HP",1299)],
        "Accessories": [("Logitech MX Keys","Logitech",99),("Sony WH-1000XM5","Sony",349),("Anker USB-C Hub","Anker",49)],
    },
    "Furniture": {
        "Chairs":  [("Herman Miller Aeron","Herman Miller",1495),("IKEA MARKUS","IKEA",229),("Steelcase Leap","Steelcase",1299)],
        "Tables":  [("IKEA BEKANT Desk","IKEA",249),("Autonomous SmartDesk","Autonomous",499),("FlexiSpot E7","FlexiSpot",549)],
        "Storage": [("IKEA KALLAX","IKEA",139),("Sauder Select Storage","Sauder",159),("ClosetMaid Cabinet","ClosetMaid",89)],
    },
    "Office Supplies": {
        "Paper":     [("Hammermill Copy Paper","Hammermill",45),("HP Printer Paper","HP",39),("Avery Labels","Avery",29)],
        "Binders":   [("Avery 3-Ring Binder","Avery",12),("Staples Binder","Staples",8),("Amazon Basics Binder","Amazon",7)],
        "Fasteners": [("Swingline Stapler","Swingline",25),("3M Scotch Tape","3M",9),("Pentel BIC Pens 12pk","BIC",15)],
    },
}

SEGMENTS    = ["Consumer","Corporate","Home Office"]
SHIP_MODES  = ["Standard Class","Second Class","First Class","Same Day"]
SHIP_COST   = {"Standard Class":5,"Second Class":8,"First Class":12,"Same Day":25}

FIRST_NAMES = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda","William","Barbara",
               "David","Susan","Richard","Jessica","Joseph","Sarah","Thomas","Karen","Charles","Lisa",
               "Christopher","Nancy","Daniel","Betty","Matthew","Margaret","Anthony","Sandra","Mark","Ashley",
               "Donald","Dorothy","Steven","Kimberly","Paul","Emily","Andrew","Donna","Kenneth","Michelle"]
LAST_NAMES  = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Wilson","Moore",
               "Taylor","Anderson","Thomas","Jackson","White","Harris","Martin","Thompson","Young","Robinson",
               "Lewis","Walker","Hall","Allen","Wright","Scott","Green","Adams","Baker","Nelson"]

DISCOUNT_PROBS = [0.70, 0.12, 0.08, 0.05, 0.03, 0.02]   # 0%, 10%, 20%, 30%, 40%, 50%
DISCOUNT_VALS  = [0.0,  0.1,  0.2,  0.3,  0.4,  0.5]


def generate_order_id(year, seq):
    return f"CA-{year}-{seq:06d}"


def generate_customer_id(seq):
    return f"CG-{seq:05d}"


def build_dataset(n_orders: int = 5000) -> pd.DataFrame:
    rows = []

    # Pre-build customer pool
    n_customers = 800
    customers = []
    for i in range(n_customers):
        fn = random.choice(FIRST_NAMES)
        ln = random.choice(LAST_NAMES)
        customers.append({
            "Customer ID":   generate_customer_id(i + 1000),
            "Customer Name": f"{fn} {ln}",
            "Segment":       random.choice(SEGMENTS),
        })

    row_id = 1
    for i in range(n_orders):
        # Date
        year   = random.choices([2021,2022,2023,2024], weights=[15,25,30,30])[0]
        month  = random.randint(1, 12)
        day    = random.randint(1, 28)
        order_date = pd.Timestamp(year=year, month=month, day=day)

        ship_mode     = random.choice(SHIP_MODES)
        ship_lag      = {"Standard Class":5,"Second Class":3,"First Class":2,"Same Day":0}[ship_mode]
        ship_date     = order_date + pd.Timedelta(days=ship_lag + random.randint(0,2))

        # Location
        region = random.choice(REGIONS)
        state  = random.choice(STATES[region])
        city   = random.choice(CITIES[state])

        # Customer
        cust = random.choice(customers)

        # Product
        cat       = random.choice(list(CATEGORIES.keys()))
        subcat    = random.choice(list(CATEGORIES[cat].keys()))
        prod_name, brand, base_price = random.choice(CATEGORIES[cat][subcat])
        product_id = f"{''.join(w[0] for w in prod_name.split())[:3].upper()}-{abs(hash(prod_name)) % 90000 + 10000}"

        qty      = random.choices([1,2,3,4,5,6], weights=[40,25,15,10,6,4])[0]
        discount = random.choices(DISCOUNT_VALS, weights=DISCOUNT_PROBS)[0]
        sales    = round(base_price * qty * (1 - discount), 2)

        # Profit margin varies by category
        margin_range = {
            "Technology":      (0.08, 0.22),
            "Furniture":       (0.02, 0.18),
            "Office Supplies": (0.15, 0.45),
        }
        lo, hi = margin_range[cat]
        # Discount eats into margin
        margin = random.uniform(lo, hi) - discount * 0.6
        profit = round(sales * margin, 2)

        rows.append({
            "Row ID":        row_id,
            "Order ID":      generate_order_id(year, i + 1),
            "Order Date":    order_date,
            "Ship Date":     ship_date,
            "Ship Mode":     ship_mode,
            "Customer ID":   cust["Customer ID"],
            "Customer Name": cust["Customer Name"],
            "Segment":       cust["Segment"],
            "Country":       "United States",
            "City":          city,
            "State":         state,
            "Postal Code":   str(random.randint(10000, 99999)),
            "Region":        region,
            "Product ID":    product_id,
            "Category":      cat,
            "Sub-Category":  subcat,
            "Product Name":  prod_name,
            "Brand":         brand,
            "Sales":         sales,
            "Quantity":      qty,
            "Discount":      discount,
            "Profit":        profit,
            "Shipping Cost": SHIP_COST[ship_mode] * qty,
        })
        row_id += 1

    df = pd.DataFrame(rows)
    df.sort_values("Order Date", inplace=True)
    df.reset_index(drop=True, inplace=True)
    df["Row ID"] = df.index + 1
    return df


if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    df = build_dataset(5000)
    csv_path = os.path.join(out_dir, "superstore_sales.csv")
    df.to_csv(csv_path, index=False)
    print(f"✅  Generated {len(df):,} rows → {csv_path}")
    print(df.dtypes)
    print(df.head(3))
