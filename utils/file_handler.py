def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues.

    Returns: list of raw lines (strings)
    Example:
    ['T001|2024-12-01|P101|Laptop|2|45000|C001|North', ...]
    """

    encodings_to_try = ["utf-8", "latin-1", "cp1252"]

    for enc in encodings_to_try:
        try:
            with open(filename, "r", encoding=enc, errors="strict") as f:
                lines = f.readlines()

            # Remove header row (first line)
            if len(lines) > 0:
                lines = lines[1:]

            # Remove empty lines and strip newline characters
            cleaned_lines = []
            for line in lines:
                line = line.strip()
                if line != "":
                    cleaned_lines.append(line)

            return cleaned_lines

        except UnicodeDecodeError:
            # Try next encoding
            continue

        except FileNotFoundError:
            print(f"ERROR: File not found -> {filename}")
            return []

        except Exception as e:
            print(f"ERROR reading file: {e}")
            return []

    print("ERROR: Unable to read file due to encoding issues.")
    return []
