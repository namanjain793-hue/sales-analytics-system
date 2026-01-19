from utils.file_handler import read_sales_data
from utils.data_processor import (
    parse_transactions,
    validate_and_filter,
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products,
    enrich_sales_data
)
from utils.api_handler import fetch_all_products, create_product_mapping
from utils.report_generator import generate_sales_report


def main():
    """
    Main execution function (Task 5.1)
    """
    try:
        print("=" * 40)
        print("SALES ANALYTICS SYSTEM")
        print("=" * 40)

        filename = "data/sales_data.txt"

        # [1/10] Reading sales data
        print("\n[1/10] Reading sales data...")
        raw_lines = read_sales_data(filename)
        print(f"✓ Successfully read {len(raw_lines)} transactions")

        # [2/10] Parsing and cleaning data
        print("\n[2/10] Parsing and cleaning data...")
        transactions = parse_transactions(raw_lines)
        print(f"✓ Parsed {len(transactions)} records")

        # Show filter options BEFORE filtering
        print("\n[3/10] Filter Options Available:")

        # Use validate_and_filter to print available regions + amount range
        # but we will NOT filter yet (we just want the display)
        _valid_preview, _invalid_preview, _summary_preview = validate_and_filter(transactions)

        # Ask user if they want filters
        user_choice = input("\nDo you want to filter data? (y/n): ").strip().lower()

        region = None
        min_amount = None
        max_amount = None

        if user_choice == "y":
            region = input("Enter region (or press Enter to skip): ").strip()
            if region == "":
                region = None

            min_input = input("Enter min amount (or press Enter to skip): ").strip()
            if min_input != "":
                min_amount = float(min_input)

            max_input = input("Enter max amount (or press Enter to skip): ").strip()
            if max_input != "":
                max_amount = float(max_input)

        # [4/10] Validating + Filtering
        print("\n[4/10] Validating transactions...")
        valid_transactions, invalid_count, summary = validate_and_filter(
            transactions,
            region=region,
            min_amount=min_amount,
            max_amount=max_amount
        )
        print(f"✓ Valid: {len(valid_transactions)} | Invalid: {invalid_count}")

        # [5/10] Analyzing sales data
        print("\n[5/10] Analyzing sales data...")
        total_revenue = calculate_total_revenue(valid_transactions)
        region_sales = region_wise_sales(valid_transactions)
        top_products = top_selling_products(valid_transactions, n=5)
        customers = customer_analysis(valid_transactions)
        daily_trend = daily_sales_trend(valid_transactions)
        peak_day = find_peak_sales_day(valid_transactions)
        low_products = low_performing_products(valid_transactions, threshold=10)
        print("✓ Analysis complete")

        # [6/10] Fetching API products
        print("\n[6/10] Fetching product data from API...")
        api_products = fetch_all_products()
        product_mapping = create_product_mapping(api_products)
        print(f"✓ Fetched {len(api_products)} products")

        # [7/10] Enriching sales data
        print("\n[7/10] Enriching sales data...")
        enriched_transactions = enrich_sales_data(valid_transactions, product_mapping)

        enriched_success = sum(1 for tx in enriched_transactions if tx.get("API_Match") is True)
        enriched_total = len(enriched_transactions)
        success_rate = (enriched_success / enriched_total) * 100 if enriched_total > 0 else 0.0

        print(f"✓ Enriched {enriched_success}/{enriched_total} transactions ({round(success_rate, 2)}%)")

        # [8/10] Saving enriched data (already saved inside enrich_sales_data)
        print("\n[8/10] Saving enriched data...")
        print("✓ Saved to: data/enriched_sales_data.txt")

        # [9/10] Generating report
        print("\n[9/10] Generating report...")
        generate_sales_report(valid_transactions, enriched_transactions)
        print("✓ Report saved to: output/sales_report.txt")

        # [10/10] Completed
        print("\n[10/10] Process Complete!")
        print("=" * 40)
        print("Files Generated:")
        print("- data/enriched_sales_data.txt")
        print("- output/sales_report.txt")
        print("=" * 40)

    except Exception as e:
        print("\n❌ ERROR: Something went wrong!")
        print("Message:", str(e))
        print("Please check your files and try again.")


if __name__ == "__main__":
    main()


