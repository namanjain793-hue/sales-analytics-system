from datetime import datetime
from utils.data_processor import (
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products
)


def format_currency(amount):
    """Formats number like ₹15,45,000.00"""
    return f"₹{amount:,.2f}"


def safe_write_line(f, text=""):
    f.write(text + "\n")


def generate_sales_report(transactions, enriched_transactions, output_file="output/sales_report.txt"):
    """
    Generates a comprehensive formatted text report
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total_records = len(transactions)

    # Overall summary calculations
    total_revenue = calculate_total_revenue(transactions)
    total_transactions = len(transactions)
    avg_order_value = total_revenue / total_transactions if total_transactions > 0 else 0.0

    dates = [t["Date"] for t in transactions]
    date_start = min(dates) if dates else "N/A"
    date_end = max(dates) if dates else "N/A"

    # Region wise
    region_stats = region_wise_sales(transactions)

    # Top products
    top_products = top_selling_products(transactions, n=5)

    # Top customers
    customers = customer_analysis(transactions)
    top_customers_list = list(customers.items())[:5]

    # Daily trend
    daily_trend = daily_sales_trend(transactions)

    # Product performance
    peak_day = find_peak_sales_day(transactions)
    low_products = low_performing_products(transactions, threshold=10)

    # Avg transaction value per region
    avg_tx_value_region = {}
    for region, stats in region_stats.items():
        count = stats["transaction_count"]
        avg_tx_value_region[region] = stats["total_sales"] / count if count > 0 else 0.0

    # API Enrichment summary
    enriched_count = 0
    failed_products = set()

    for tx in enriched_transactions:
        if tx.get("API_Match") is True:
            enriched_count += 1
        else:
            failed_products.add(tx.get("ProductName", "Unknown"))

    total_enriched_attempts = len(enriched_transactions)
    success_rate = (enriched_count / total_enriched_attempts) * 100 if total_enriched_attempts > 0 else 0.0

    # Write report
    with open(output_file, "w", encoding="utf-8") as f:

        # 1. HEADER
        safe_write_line(f, "=" * 44)
        safe_write_line(f, "          SALES ANALYTICS REPORT")
        safe_write_line(f, f"        Generated: {now}")
        safe_write_line(f, f"        Records Processed: {total_records}")
        safe_write_line(f, "=" * 44)
        safe_write_line(f)

        # 2. OVERALL SUMMARY
        safe_write_line(f, "OVERALL SUMMARY")
        safe_write_line(f, "-" * 44)
        safe_write_line(f, f"Total Revenue:        {format_currency(total_revenue)}")
        safe_write_line(f, f"Total Transactions:   {total_transactions}")
        safe_write_line(f, f"Average Order Value:  {format_currency(avg_order_value)}")
        safe_write_line(f, f"Date Range:           {date_start} to {date_end}")
        safe_write_line(f)

        # 3. REGION-WISE PERFORMANCE
        safe_write_line(f, "REGION-WISE PERFORMANCE")
        safe_write_line(f, "-" * 44)
        safe_write_line(f, f"{'Region':<10}{'Sales':<15}{'% of Total':<12}{'Transactions':<12}")

        for region, stats in region_stats.items():
            safe_write_line(
                f,
                f"{region:<10}"
                f"{format_currency(stats['total_sales']):<15}"
                f"{str(stats['percentage']) + '%':<12}"
                f"{stats['transaction_count']:<12}"
            )
        safe_write_line(f)

        # 4. TOP 5 PRODUCTS
        safe_write_line(f, "TOP 5 PRODUCTS")
        safe_write_line(f, "-" * 44)
        safe_write_line(f, f"{'Rank':<6}{'Product Name':<25}{'Qty Sold':<10}{'Revenue':<15}")

        rank = 1
        for name, qty, revenue in top_products:
            safe_write_line(
                f,
                f"{rank:<6}{name:<25}{qty:<10}{format_currency(revenue):<15}"
            )
            rank += 1
        safe_write_line(f)

        # 5. TOP 5 CUSTOMERS
        safe_write_line(f, "TOP 5 CUSTOMERS")
        safe_write_line(f, "-" * 44)
        safe_write_line(f, f"{'Rank':<6}{'Customer ID':<15}{'Total Spent':<15}{'Orders':<10}")

        rank = 1
        for cid, stats in top_customers_list:
            safe_write_line(
                f,
                f"{rank:<6}{cid:<15}{format_currency(stats['total_spent']):<15}{stats['purchase_count']:<10}"
            )
            rank += 1
        safe_write_line(f)

        # 6. DAILY SALES TREND
        safe_write_line(f, "DAILY SALES TREND")
        safe_write_line(f, "-" * 44)
        safe_write_line(f, f"{'Date':<12}{'Revenue':<15}{'Transactions':<14}{'Unique Customers':<16}")

        for date, stats in daily_trend.items():
            safe_write_line(
                f,
                f"{date:<12}{format_currency(stats['revenue']):<15}{stats['transaction_count']:<14}{stats['unique_customers']:<16}"
            )
        safe_write_line(f)

        # 7. PRODUCT PERFORMANCE ANALYSIS
        safe_write_line(f, "PRODUCT PERFORMANCE ANALYSIS")
        safe_write_line(f, "-" * 44)

        safe_write_line(f, f"Best Selling Day: {peak_day[0]} | Revenue: {format_currency(peak_day[1])} | Transactions: {peak_day[2]}")
        safe_write_line(f)

        if len(low_products) > 0:
            safe_write_line(f, "Low Performing Products (Qty < 10):")
            for p in low_products:
                safe_write_line(f, f"- {p[0]} | Qty: {p[1]} | Revenue: {format_currency(p[2])}")
        else:
            safe_write_line(f, "Low Performing Products: None")

        safe_write_line(f)
        safe_write_line(f, "Average Transaction Value per Region:")
        for region, avg_val in avg_tx_value_region.items():
            safe_write_line(f, f"- {region}: {format_currency(avg_val)}")

        safe_write_line(f)

        # 8. API ENRICHMENT SUMMARY
        safe_write_line(f, "API ENRICHMENT SUMMARY")
        safe_write_line(f)


