def parse_transactions(raw_lines):
    """
    Parses raw lines into a clean list of dictionaries.
    Returns list of dictionaries with keys:
    TransactionID, Date, ProductID, ProductName, Quantity, UnitPrice, CustomerID, Region
    """
    transactions = []

    for line in raw_lines:
        line = line.strip()
        if line == "":
            continue

        parts = line.split("|")

        # must have exactly 8 fields
        if len(parts) != 8:
            continue

        transaction_id, date, product_id, product_name, quantity, unit_price, customer_id, region = parts

        # clean product name (remove commas)
        product_name = product_name.replace(",", "").strip()

        # remove commas from numeric fields
        quantity = quantity.replace(",", "").strip()
        unit_price = unit_price.replace(",", "").strip()

        try:
            quantity = int(quantity)
            unit_price = float(unit_price)
        except:
            continue

        transaction = {
            "TransactionID": transaction_id.strip(),
            "Date": date.strip(),
            "ProductID": product_id.strip(),
            "ProductName": product_name,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "CustomerID": customer_id.strip(),
            "Region": region.strip()
        }

        transactions.append(transaction)

    return transactions


def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    valid_transactions = []
    invalid_count = 0

    # Validate records
    for tx in transactions:
        # Required fields check
        if tx["CustomerID"] == "" or tx["Region"] == "":
            invalid_count += 1
            continue

        if not tx["TransactionID"].startswith("T"):
            invalid_count += 1
            continue

        if not tx["ProductID"].startswith("P"):
            invalid_count += 1
            continue

        if not tx["CustomerID"].startswith("C"):
            invalid_count += 1
            continue

        if tx["Quantity"] <= 0:
            invalid_count += 1
            continue

        if tx["UnitPrice"] <= 0:
            invalid_count += 1
            continue

        valid_transactions.append(tx)

    # Show available regions
    regions = sorted(list(set([t["Region"] for t in valid_transactions])))
    print("\nAvailable regions:", regions)

    # Show amount range
    amounts = [t["Quantity"] * t["UnitPrice"] for t in valid_transactions]
    if amounts:
        print("Transaction amount range:", min(amounts), "to", max(amounts))

    # Filtering
    filtered_by_region = 0
    filtered_by_amount = 0
    filtered_transactions = valid_transactions

    if region:
        before = len(filtered_transactions)
        filtered_transactions = [t for t in filtered_transactions if t["Region"] == region]
        filtered_by_region = before - len(filtered_transactions)
        print(f"After region filter ({region}): {len(filtered_transactions)} records")

    if min_amount is not None or max_amount is not None:
        before = len(filtered_transactions)

        final_list = []
        for t in filtered_transactions:
            amt = t["Quantity"] * t["UnitPrice"]
            if min_amount is not None and amt < min_amount:
                continue
            if max_amount is not None and amt > max_amount:
                continue
            final_list.append(t)

        filtered_transactions = final_list
        filtered_by_amount = before - len(filtered_transactions)
        print(f"After amount filter: {len(filtered_transactions)} records")

    summary = {
        "total_input": len(transactions),
        "invalid": invalid_count,
        "filtered_by_region": filtered_by_region,
        "filtered_by_amount": filtered_by_amount,
        "final_count": len(filtered_transactions)
    }

    return filtered_transactions, invalid_count, summary

def calculate_total_revenue(transactions):
    """
    Calculates total revenue from all transactions.
    Revenue = sum(Quantity * UnitPrice)

    Returns: float
    """
    total = 0.0
    for tx in transactions:
        total += tx["Quantity"] * tx["UnitPrice"]
    return float(total)

def region_wise_sales(transactions):
    """
    Analyzes sales by region.

    Returns: dictionary with region statistics
    """
    region_stats = {}
    total_revenue = calculate_total_revenue(transactions)

    # Aggregate total sales + transaction count per region
    for tx in transactions:
        region = tx["Region"]
        revenue = tx["Quantity"] * tx["UnitPrice"]

        if region not in region_stats:
            region_stats[region] = {
                "total_sales": 0.0,
                "transaction_count": 0,
                "percentage": 0.0
            }

        region_stats[region]["total_sales"] += revenue
        region_stats[region]["transaction_count"] += 1

    # Calculate percentage of total sales
    for region in region_stats:
        if total_revenue > 0:
            region_stats[region]["percentage"] = round(
                (region_stats[region]["total_sales"] / total_revenue) * 100, 2
            )
        else:
            region_stats[region]["percentage"] = 0.0

    # Sort by total_sales descending
    sorted_regions = dict(
        sorted(region_stats.items(), key=lambda x: x[1]["total_sales"], reverse=True)
    )

    return sorted_regions

def top_selling_products(transactions, n=5):
    """
    Finds top n products by total quantity sold.

    Returns: list of tuples (ProductName, TotalQuantity, TotalRevenue)
    """
    product_map = {}

    for tx in transactions:
        name = tx["ProductName"]
        qty = tx["Quantity"]
        revenue = qty * tx["UnitPrice"]

        if name not in product_map:
            product_map[name] = {"qty": 0, "revenue": 0.0}

        product_map[name]["qty"] += qty
        product_map[name]["revenue"] += revenue

    # Convert to list of tuples
    result = []
    for name, values in product_map.items():
        result.append((name, values["qty"], float(values["revenue"])))

    # Sort by total quantity descending
    result.sort(key=lambda x: x[1], reverse=True)

    return result[:n]

def customer_analysis(transactions):
    """
    Analyzes customer purchase patterns.

    Returns: dictionary of customer statistics sorted by total_spent descending
    """
    customer_map = {}

    for tx in transactions:
        cid = tx["CustomerID"]
        revenue = tx["Quantity"] * tx["UnitPrice"]
        product = tx["ProductName"]

        if cid not in customer_map:
            customer_map[cid] = {
                "total_spent": 0.0,
                "purchase_count": 0,
                "products_set": set()
            }

        customer_map[cid]["total_spent"] += revenue
        customer_map[cid]["purchase_count"] += 1
        customer_map[cid]["products_set"].add(product)

    # Convert set -> list and calculate avg order value
    final_customers = {}
    for cid, data in customer_map.items():
        total_spent = float(data["total_spent"])
        purchase_count = data["purchase_count"]

        avg_order_value = 0.0
        if purchase_count > 0:
            avg_order_value = round(total_spent / purchase_count, 2)

        final_customers[cid] = {
            "total_spent": round(total_spent, 2),
            "purchase_count": purchase_count,
            "avg_order_value": avg_order_value,
            "products_bought": sorted(list(data["products_set"]))
        }

    # Sort by total_spent descending
    sorted_customers = dict(
        sorted(final_customers.items(), key=lambda x: x[1]["total_spent"], reverse=True)
    )

    return sorted_customers

def daily_sales_trend(transactions):
    """
    Creates daily sales trend summary.

    Returns: dict sorted by date
    """
    daily_map = {}

    for tx in transactions:
        date = tx["Date"]
        revenue = tx["Quantity"] * tx["UnitPrice"]
        customer = tx["CustomerID"]

        if date not in daily_map:
            daily_map[date] = {
                "revenue": 0.0,
                "transaction_count": 0,
                "customers_set": set()
            }

        daily_map[date]["revenue"] += revenue
        daily_map[date]["transaction_count"] += 1
        daily_map[date]["customers_set"].add(customer)

    # Convert customers_set -> unique_customers count
    final_daily = {}
    for date, data in daily_map.items():
        final_daily[date] = {
            "revenue": round(float(data["revenue"]), 2),
            "transaction_count": data["transaction_count"],
            "unique_customers": len(data["customers_set"])
        }

    # Sort by date (YYYY-MM-DD sorts correctly as string)
    sorted_daily = dict(sorted(final_daily.items(), key=lambda x: x[0]))

    return sorted_daily

def find_peak_sales_day(transactions):
    """
    Finds the day with the highest revenue.

    Returns: (date, revenue, transaction_count)
    """
    daily_data = daily_sales_trend(transactions)

    if not daily_data:
        return (None, 0.0, 0)

    peak_date = None
    peak_revenue = -1
    peak_count = 0

    for date, stats in daily_data.items():
        if stats["revenue"] > peak_revenue:
            peak_revenue = stats["revenue"]
            peak_date = date
            peak_count = stats["transaction_count"]

    return (peak_date, peak_revenue, peak_count)

def low_performing_products(transactions, threshold=10):
    """
    Finds products with total quantity sold below the threshold.

    Returns: list of tuples (ProductName, TotalQuantity, TotalRevenue)
    sorted by TotalQuantity ascending
    """
    product_map = {}

    for tx in transactions:
        name = tx["ProductName"]
        qty = tx["Quantity"]
        revenue = qty * tx["UnitPrice"]

        if name not in product_map:
            product_map[name] = {"qty": 0, "revenue": 0.0}

        product_map[name]["qty"] += qty
        product_map[name]["revenue"] += revenue

    low_products = []
    for name, values in product_map.items():
        if values["qty"] < threshold:
            low_products.append((name, values["qty"], round(float(values["revenue"]), 2)))

    # Sort by quantity ascending
    low_products.sort(key=lambda x: x[1])

    return low_products

def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product information.

    Adds:
    API_Category, API_Brand, API_Rating, API_Match
    """
    enriched = []

    for tx in transactions:
        new_tx = tx.copy()

        # Extract numeric product ID from ProductID like P101 -> 101
        try:
            product_id_num = int(new_tx["ProductID"].replace("P", ""))
        except:
            product_id_num = None

        if product_id_num is not None and product_id_num in product_mapping:
            api_info = product_mapping[product_id_num]
            new_tx["API_Category"] = api_info.get("category")
            new_tx["API_Brand"] = api_info.get("brand")
            new_tx["API_Rating"] = api_info.get("rating")
            new_tx["API_Match"] = True
        else:
            new_tx["API_Category"] = None
            new_tx["API_Brand"] = None
            new_tx["API_Rating"] = None
            new_tx["API_Match"] = False

        enriched.append(new_tx)

    # Save to file as required
    save_enriched_data(enriched, filename="data/enriched_sales_data.txt")

    return enriched

def save_enriched_data(enriched_transactions, filename="data/enriched_sales_data.txt"):
    """
    Saves enriched transactions back to a pipe-delimited file.
    """
    header = [
        "TransactionID", "Date", "ProductID", "ProductName",
        "Quantity", "UnitPrice", "CustomerID", "Region",
        "API_Category", "API_Brand", "API_Rating", "API_Match"
    ]

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("|".join(header) + "\n")

            for tx in enriched_transactions:
                row = []
                for col in header:
                    value = tx.get(col)

                    # Handle None values
                    if value is None:
                        value = ""

                    row.append(str(value))

                f.write("|".join(row) + "\n")

        print(f"Enriched data saved successfully to {filename}")

    except Exception as e:
        print("ERROR saving enriched data:", e)


