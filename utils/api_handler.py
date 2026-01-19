import requests

BASE_URL = "https://dummyjson.com/products"


def fetch_all_products():
    """
    Fetches all products from DummyJSON API.

    Returns: list of product dictionaries
    """
    try:
        url = f"{BASE_URL}?limit=100"
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            print("API Fetch Failed. Status Code:", response.status_code)
            return []

        data = response.json()

        if "products" not in data:
            print("API Fetch Failed: 'products' key not found in response.")
            return []

        print(f"API Fetch Success: {len(data['products'])} products fetched.")
        return data["products"]

    except Exception as e:
        print("API Fetch Failed due to error:", e)
        return []

def create_product_mapping(api_products):
    """
    Creates a mapping of product IDs to product info.

    Returns:
    {
      1: {'title': 'iPhone 9', 'category': 'smartphones', 'brand': 'Apple', 'rating': 4.69},
      ...
    }
    """
    mapping = {}

    for product in api_products:
        try:
            pid = product.get("id")
            mapping[pid] = {
                "title": product.get("title"),
                "category": product.get("category"),
                "brand": product.get("brand"),
                "rating": product.get("rating"),
            }
        except:
            continue

    return mapping
