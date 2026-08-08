from langchain.tools import tool
from data.databases import init_product_store

@tool
def product_search(query: str) -> str:
    """
    Search for products or product categories in the store.

    Use this tool whenever the user asks about product availability,
    products in a category, or whether a particular product is available.

    The query can contain a product name, product ID, or category.

    Returns matching available products. If no matching available
    product is found, returns:
    'No Such Product or Category available in store.'
    """

    query = query.strip().lower()

    if not query:
        return "No Such Product or Category available in store."

    matching_products = []
    PRODUCTS_DB = init_product_store()
    for product in PRODUCTS_DB.values():

        product_name = product["name"].lower()
        product_id = product["product_id"].lower()
        category = product["category"].lower()

        # Search product name, product id and category
        if (
            query in product_name
            or query in product_id
            or query in category
        ):
            # Only return products that are available
            if product["isAvailable"]:
                matching_products.append(product)

    if not matching_products:
        return "No Such Product or Category available in store."

    return str(matching_products)
