#!/usr/bin/env python3
"""
Load enhanced FOIL funding data including testing and assessment equipment
"""
import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = 'yeshiva_funding.db'

# Yeshivas
YESHIVAS = {
    1: 'BNEI SHIMON YISROEL OF SOPRON',
    2: 'YESHIVA YESODE HATORAH',
    3: 'YESHIVA BNOS AHAVAS ISRAEL',
    4: 'MOSDOS CHASIDEI SQ-T Y Y BORO PARK',
    5: 'BOBOVER YESHIVA BNEI ZION',
    6: 'YESHIVA BOYAN',
    7: 'TALMUD TORAH OF KASHO',
    8: 'YESHIVA TIFERES BUNIM',
    9: 'YESHIVA MACHZIKEI HADAS',
}

# Equipment types and costs
EQUIPMENT_TYPES = {
    # Security Equipment (Original)
    'Security Camera System': (800, 2500),
    'Door Access Control': (400, 1200),
    'Intercom System': (700, 1800),
    'Fire Safety Equipment': (300, 1500),
    'Emergency Lighting': (500, 2000),
    'Alarm System Installation': (800, 3000),

    # Testing & Assessment Equipment (NEW)
    'Assessment Testing Software': (2000, 8000),
    'Student Testing Terminals': (1500, 5000),
    'Standardized Testing Equipment': (1000, 4500),
    'Educational Testing Platform': (3000, 10000),
    'Digital Assessment System': (2500, 9000),
    'Exam Proctoring Equipment': (1200, 5500),
    'Student Response System': (1500, 6000),
    'Test Security Hardware': (800, 3500),

    # Learning & Compliance Equipment (NEW)
    'Learning Management System Setup': (2000, 7000),
    'Compliance Documentation System': (1500, 6000),
    'Educational Records Management': (2000, 5000),
    'Student Information System': (3000, 8000),
    'Progress Monitoring Software': (1500, 4500),
    'Attendance Tracking System': (800, 3000),

    # Audio-Visual & Presentation (NEW)
    'Classroom Projection System': (1200, 4000),
    'Audio System Installation': (600, 2500),
    'Recording Equipment': (800, 3500),
    'Video Conferencing Equipment': (1500, 5000),
    'Audiovisual Monitors': (1000, 4000),
}

VENDORS = [
    'ABC Security Systems',
    'Premier Locksmith',
    'City Systems Integration',
    'State Solutions LLC',
    'South Supply Company',
    'Best Locksmith Services',
    'Educational Tech Services',
    'Testing Solutions Inc',
    'Assessment Technologies',
    'Digital Learning Systems',
    'CompliancePro Solutions',
    'NextGen Testing Services',
    'Smart Classroom Tech',
    'Education First Systems',
    'Brooklyn Educational Supply',
]

def generate_foil_data():
    """Generate comprehensive FOIL funding data"""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()

    # Clear existing data
    cursor.execute('DELETE FROM foil_transactions')
    db.commit()

    print("=" * 70)
    print("Enhanced FOIL Funding Data Generator")
    print("=" * 70)

    total_loaded = 0
    total_amount = 0.0

    # Generate transactions for each yeshiva
    for yeshiva_id, yeshiva_name in YESHIVAS.items():
        # Generate 35-50 transactions per yeshiva
        num_transactions = random.randint(35, 50)

        yeshiva_total = 0.0
        yeshiva_count = 0

        for i in range(num_transactions):
            # Random date between 2016 and 2023
            days_back = random.randint(0, 365 * 8)
            tx_date = (datetime(2023, 12, 31) - timedelta(days=days_back)).strftime('%Y-%m-%d')

            # Random equipment type
            equipment = random.choice(list(EQUIPMENT_TYPES.keys()))
            min_cost, max_cost = EQUIPMENT_TYPES[equipment]
            amount = random.randint(min_cost, max_cost)

            # Random vendor
            vendor = random.choice(VENDORS)

            # Create description
            description = f"{equipment} - {vendor}"

            # Check number
            check_number = f"CHK-{yeshiva_id}-{i+1}"

            # Determine funding type
            if 'Testing' in equipment or 'Assessment' in equipment or 'Exam' in equipment:
                funding_type = 'Testing & Assessment Grant'
            elif 'Learning' in equipment or 'Compliance' in equipment or 'Student' in equipment:
                funding_type = 'Educational Compliance Grant'
            elif 'Audio' in equipment or 'Projection' in equipment or 'Recording' in equipment:
                funding_type = 'Educational Technology Grant'
            else:
                funding_type = 'NPSE Safety Grant'

            try:
                cursor.execute('''
                    INSERT INTO foil_transactions
                    (yeshiva_id, check_number, amount, date, description, funding_type)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (yeshiva_id, check_number, amount, tx_date, description, funding_type))

                yeshiva_count += 1
                yeshiva_total += amount
                total_amount += amount
                total_loaded += 1

            except Exception as e:
                print(f"Error inserting transaction: {e}")

        db.commit()

        print(f"  Yeshiva {yeshiva_id}: {yeshiva_count} transactions | ${yeshiva_total:,.2f}")

    db.close()

    return total_loaded, total_amount

def main():
    loaded, total = generate_foil_data()

    print("\n" + "=" * 70)
    print(f"✓ Successfully loaded {loaded} FOIL funding transactions")
    print(f"✓ Total funding: ${total:,.2f}")
    print(f"✓ Includes:")
    print(f"  - Security & Safety Equipment")
    print(f"  - Testing & Assessment Funding")
    print(f"  - Educational Compliance Equipment")
    print(f"  - Audio-Visual & Technology Systems")
    print("=" * 70)

if __name__ == '__main__':
    main()
