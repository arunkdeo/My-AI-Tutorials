import csv
from pathlib import Path

# ---------------------------------------------------------
# 1. In-memory product database
# ---------------------------------------------------------

PRODUCTS_DB = {}

def load_products(file_name: str) -> dict:
    """
    Load products.csv into an in-memory dictionary.

    Dictionary structure:

    {
        "P1001": {
            "product_id": "P1001",
            "name": "iPhone 15",
            "category": "Mobile",
            ...
        }
    }
    """

    products = {}

    file_path = Path(file_name)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Product file not found: {file_path}"
        )

    with open(file_path, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            product_id = row["product_id"]

            products[product_id] = {
                "product_id": product_id,
                "name": row["name"],
                "category": row["category"],
                "price": float(row["price"]),
                "last_updated_on": row["last_updated_on"],
                "isAvailable": row["isAvailable"].lower() == "true",
            }

    return products

# ---------------------------------------------------------
# 2. Load product data when application starts
# ---------------------------------------------------------

#PRODUCTS_DB = load_products("products.csv")



def init_product_store():
    global PRODUCTS_DB
    if PRODUCTS_DB is None or len(PRODUCTS_DB) == 0:
        PRODUCTS_DB = load_products('data/products.csv')
        # print(f"Loaded {len(PRODUCTS_DB)} products.")

    return PRODUCTS_DB

if __name__ == '__main__':
    init_product_store()
    print('Products loaded')