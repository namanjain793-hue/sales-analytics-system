# Sales Analytics System

A Python-based Sales Data Analytics System that:
- Reads messy sales transaction data (pipe `|` delimited)
- Cleans, validates, and optionally filters transactions
- Performs sales analysis (revenue, region performance, top products/customers, trends)
- Fetches product data from DummyJSON API
- Enriches sales data and saves it to a new file
- Generates a comprehensive formatted text report

---

## Project Structure

sales-analytics-system/
│── main.py
│── README.md
│── requirements.txt
│
├── utils/
│ ├── file_handler.py
│ ├── data_processor.py
│ ├── api_handler.py
│ └── report_generator.py
│
├── data/
│ ├── sales_data.txt
│ └── enriched_sales_data.txt
│
└── output/
└── sales_report.txt


---

## Setup Instructions

### 1) Install Dependencies
```bash
python -m pip install -r requirements.txt

2) Run the Program

python main.py

The program will ask:

Do you want to filter data? (y/n)

If you type n, it runs on the full cleaned dataset.

Features Implemented
Task 1: Read, Parse & Clean Sales Data

Handles encoding issues while reading file (utf-8, latin-1, cp1252)

Skips header and empty lines

Parses transactions into dictionaries

Cleans commas in product names and numeric values

Converts Quantity to int and UnitPrice to float

Task 1.3: Validation & Filtering

Validation Rules:

Quantity > 0

UnitPrice > 0

TransactionID starts with T

ProductID starts with P

CustomerID starts with C

Region must be present

Optional Filters:

Region filter

Min/Max transaction amount filter (Quantity * UnitPrice)

Task 2: Sales Analysis

Total revenue

Region-wise performance (% share + transaction count)

Top 5 selling products

Top 5 customers by spending

Daily sales trend

Peak sales day

Low performing products

Task 3: API Integration & Data Enrichment

Fetches products from DummyJSON API (https://dummyjson.com/products?limit=100)

Creates product mapping using API product IDs

Enriches transactions with:

API_Category

API_Brand

API_Rating

API_Match

Saves enriched data to:
data/enriched_sales_data.txt

Task 4: Report Generation

Generates a formatted report with all required sections and tables:

Header + overall summary

Region-wise performance

Top products and customers

Daily sales trend

Product performance analysis

API enrichment summary

Report output file:
output/sales_report.txt

Output Files Generated

data/enriched_sales_data.txt

output/sales_report.txt