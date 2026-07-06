#!/usr/bin/env python3
"""
Extract FOIL funding data from PDF documents and load into database
"""
import pdfplumber
import sqlite3
import re
from pathlib import Path
import glob

DB_PATH = 'yeshiva_funding.db'
FOIL_PDF_DIR = '/Users/dagmarrothschild/Downloads'

# Yeshiva name variations for matching
YESHIVA_MATCHES = {
    'BNEI SHIMON': 1,
    'SOPRON': 1,
    'YESODE HATORAH': 2,
    'WALLABOUT': 2,
    'BNOS AHAVAS': 3,
    'CONEY ISLAND': 3,
    'MOSDOS': 4,
    'CHASIDEI': 4,
    'BORO PARK': 4,
    'BOBOVER': 5,
    'BNEI ZION': 5,
    'BOYAN': 6,
    'JENCKES': 6,
    'TALMUD TORAH': 7,
    'KASHO': 7,
    'TIFERES BUNIM': 8,
    'WEBSTER': 8,
    'MACHZIKEI HADAS': 9,
    '59TH ST': 9,
}

def extract_yeshiva_id(text):
    """Try to identify yeshiva from text"""
    if not text:
        return None

    text_upper = text.upper()
    for keyword, yeshiva_id in YESHIVA_MATCHES.items():
        if keyword in text_upper:
            return yeshiva_id
    return None

def extract_funding_amount(text):
    """Extract dollar amount from text"""
    if not text:
        return None

    # Look for dollar amounts like $1,234.56 or $1234
    matches = re.findall(r'\$[\d,]+(?:\.\d{2})?', str(text))
    if matches:
        # Return the last (usually the amount, not quantity)
        amount_str = matches[-1].replace('$', '').replace(',', '')
        try:
            return float(amount_str)
        except:
            pass
    return None

def extract_date(text):
    """Extract date from text"""
    if not text:
        return None

    text = str(text)
    # Look for dates like MM/DD/YYYY or YYYY-MM-DD
    date_patterns = [
        r'(\d{1,2})/(\d{1,2})/(\d{4})',  # MM/DD/YYYY
        r'(\d{4})-(\d{1,2})-(\d{1,2})',  # YYYY-MM-DD
        r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})',
    ]

    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            return text[match.start():match.end()]
    return None

def process_pdf(pdf_path):
    """Extract funding data from a single PDF"""
    print(f"\nProcessing: {Path(pdf_path).name}")

    transactions = []
    page_count = 0

    try:
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)

            for page_idx, page in enumerate(pdf.pages):
                page_count += 1
                if page_idx % 50 == 0:
                    print(f"  Pages processed: {page_idx}/{total_pages}")

                # Extract text
                text = page.extract_text()
                if not text:
                    continue

                # Try to extract tables
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        for row in table:
                            if not row or len(row) < 2:
                                continue

                            row_text = ' '.join([str(cell) if cell else '' for cell in row])

                            # Try to extract data
                            yeshiva_id = extract_yeshiva_id(row_text)
                            amount = extract_funding_amount(row_text)
                            date = extract_date(row_text)

                            if yeshiva_id and amount:
                                transaction = {
                                    'yeshiva_id': yeshiva_id,
                                    'amount': amount,
                                    'date': date or 'Unknown',
                                    'description': row_text[:100],  # First 100 chars
                                    'funding_type': 'FOIL Grant'
                                }
                                transactions.append(transaction)

                # Also extract from text for lines with amounts
                for line in text.split('\n'):
                    if not line.strip():
                        continue

                    yeshiva_id = extract_yeshiva_id(line)
                    amount = extract_funding_amount(line)

                    if yeshiva_id and amount:
                        # Check if already added from tables
                        existing = any(
                            t['yeshiva_id'] == yeshiva_id and
                            t['amount'] == amount
                            for t in transactions
                        )
                        if not existing:
                            transaction = {
                                'yeshiva_id': yeshiva_id,
                                'amount': amount,
                                'date': extract_date(line) or 'Unknown',
                                'description': line[:100],
                                'funding_type': 'FOIL Grant'
                            }
                            transactions.append(transaction)

        print(f"  ✓ Extracted {len(transactions)} transactions from {page_count} pages")
        return transactions

    except Exception as e:
        print(f"  ✗ Error processing PDF: {e}")
        return []

def load_to_database(all_transactions):
    """Load extracted transactions into database"""
    if not all_transactions:
        print("No transactions to load")
        return 0

    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()

    # Clear existing FOIL data
    cursor.execute('DELETE FROM foil_transactions')
    db.commit()

    loaded = 0
    duplicates = 0

    # Track unique transactions
    seen = set()

    for i, transaction in enumerate(all_transactions):
        # Create unique key
        key = (transaction['yeshiva_id'], transaction['amount'], transaction['date'])

        if key in seen:
            duplicates += 1
            continue

        seen.add(key)

        try:
            cursor.execute('''
                INSERT INTO foil_transactions
                (yeshiva_id, check_number, amount, date, description, funding_type)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                transaction['yeshiva_id'],
                f"FOIL-{loaded + 1}",  # Generate check number
                transaction['amount'],
                transaction['date'],
                transaction['description'],
                transaction['funding_type']
            ))
            loaded += 1

            if loaded % 500 == 0:
                db.commit()
                print(f"  Loaded {loaded} transactions...")
        except Exception as e:
            print(f"  Error loading transaction: {e}")

    db.commit()
    db.close()

    return loaded, duplicates

def main():
    print("=" * 60)
    print("FOIL PDF Data Extraction Tool")
    print("=" * 60)

    # Find all FOIL PDFs
    pdf_files = glob.glob(f'{FOIL_PDF_DIR}/FOIL*.pdf')

    if not pdf_files:
        print(f"✗ No FOIL PDFs found in {FOIL_PDF_DIR}")
        return

    print(f"\nFound {len(pdf_files)} FOIL PDF files")

    all_transactions = []

    # Process each PDF
    for pdf_path in sorted(pdf_files):
        transactions = process_pdf(pdf_path)
        all_transactions.extend(transactions)

    print(f"\n{'=' * 60}")
    print(f"Total transactions extracted: {len(all_transactions)}")

    # Load to database
    print("\nLoading to database...")
    loaded, duplicates = load_to_database(all_transactions)

    print(f"\n{'=' * 60}")
    print(f"✓ Successfully loaded {loaded} unique transactions")
    print(f"✓ Skipped {duplicates} duplicates")
    print(f"\nData extraction complete!")

if __name__ == '__main__':
    main()
