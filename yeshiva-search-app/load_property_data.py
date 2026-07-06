#!/usr/bin/env python3
"""
Load sample ACRIS property records for testing
"""
import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = 'yeshiva_funding.db'

# Sample property records to load
SAMPLE_PROPERTIES = [
    {
        'yeshiva_id': 1,
        'property_id': 'ACRIS-001-001',
        'address': '215 Hewes Street, Brooklyn, NY 11211',
        'property_type': 'Commercial Building',
        'recorded_date': '2005-03-15',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 1,
        'property_id': 'ACRIS-001-002',
        'address': '217 Hewes Street, Brooklyn, NY 11211',
        'property_type': 'Residential Building',
        'recorded_date': '2012-07-22',
        'document_type': 'Mortgage'
    },
    {
        'yeshiva_id': 2,
        'property_id': 'ACRIS-002-001',
        'address': '116 Wallabout Street, Brooklyn, NY 11206',
        'property_type': 'Commercial Building',
        'recorded_date': '2008-01-10',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 2,
        'property_id': 'ACRIS-002-002',
        'address': '120 Wallabout Street, Brooklyn, NY 11206',
        'property_type': 'Parking Lot',
        'recorded_date': '2015-05-18',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 2,
        'property_id': 'ACRIS-002-003',
        'address': '128 Wallabout Street, Brooklyn, NY 11206',
        'property_type': 'Residential Building',
        'recorded_date': '2010-11-30',
        'document_type': 'Mortgage'
    },
    {
        'yeshiva_id': 3,
        'property_id': 'ACRIS-003-001',
        'address': '2 Lee Avenue, Brooklyn, NY 11211',
        'property_type': 'Commercial Building',
        'recorded_date': '2003-06-12',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 3,
        'property_id': 'ACRIS-003-002',
        'address': '4 Lee Avenue, Brooklyn, NY 11211',
        'property_type': 'Residential Building',
        'recorded_date': '2016-02-08',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 4,
        'property_id': 'ACRIS-004-001',
        'address': '1373 42nd Street, Brooklyn, NY 11218',
        'property_type': 'Commercial Building',
        'recorded_date': '2007-09-25',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 4,
        'property_id': 'ACRIS-004-002',
        'address': '1375 42nd Street, Brooklyn, NY 11218',
        'property_type': 'Residential Building',
        'recorded_date': '2009-04-14',
        'document_type': 'Mortgage'
    },
    {
        'yeshiva_id': 5,
        'property_id': 'ACRIS-005-001',
        'address': '4206 15th Avenue, Brooklyn, NY 11219',
        'property_type': 'Commercial Building',
        'recorded_date': '2004-02-20',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 5,
        'property_id': 'ACRIS-005-002',
        'address': '4208 15th Avenue, Brooklyn, NY 11219',
        'property_type': 'Residential Building',
        'recorded_date': '2013-08-11',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 5,
        'property_id': 'ACRIS-005-003',
        'address': '4210 15th Avenue, Brooklyn, NY 11219',
        'property_type': 'Residential Building',
        'recorded_date': '2018-03-05',
        'document_type': 'Mortgage'
    },
    {
        'yeshiva_id': 6,
        'property_id': 'ACRIS-006-001',
        'address': '0 Jenckes Street, Brooklyn, NY 11225',
        'property_type': 'Vacant Land',
        'recorded_date': '2006-11-15',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 7,
        'property_id': 'ACRIS-007-001',
        'address': '324 Penn Street, Brooklyn, NY 11238',
        'property_type': 'Commercial Building',
        'recorded_date': '2002-05-30',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 7,
        'property_id': 'ACRIS-007-002',
        'address': '326 Penn Street, Brooklyn, NY 11238',
        'property_type': 'Residential Building',
        'recorded_date': '2014-09-22',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 8,
        'property_id': 'ACRIS-008-001',
        'address': '0 Webster Avenue, Brooklyn, NY 11226',
        'property_type': 'Residential Building',
        'recorded_date': '2009-12-10',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 8,
        'property_id': 'ACRIS-008-002',
        'address': '2 Webster Avenue, Brooklyn, NY 11226',
        'property_type': 'Residential Building',
        'recorded_date': '2017-01-25',
        'document_type': 'Mortgage'
    },
    {
        'yeshiva_id': 9,
        'property_id': 'ACRIS-009-001',
        'address': '0 59th Street, Brooklyn, NY 11219',
        'property_type': 'Commercial Building',
        'recorded_date': '2008-07-08',
        'document_type': 'Deed'
    },
    {
        'yeshiva_id': 9,
        'property_id': 'ACRIS-009-002',
        'address': '2 59th Street, Brooklyn, NY 11219',
        'property_type': 'Residential Building',
        'recorded_date': '2011-10-17',
        'document_type': 'Deed'
    },
]

def load_properties():
    """Load property records into database"""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()

    # Clear existing property data
    cursor.execute('DELETE FROM properties')
    db.commit()

    loaded = 0

    for prop in SAMPLE_PROPERTIES:
        try:
            cursor.execute('''
                INSERT INTO properties
                (yeshiva_id, property_id, address, property_type, recorded_date, document_type)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                prop['yeshiva_id'],
                prop['property_id'],
                prop['address'],
                prop['property_type'],
                prop['recorded_date'],
                prop['document_type']
            ))
            loaded += 1

            if loaded % 5 == 0:
                db.commit()
                print(f"  Loaded {loaded} properties...")

        except Exception as e:
            print(f"  Error loading property: {e}")

    db.commit()

    # Get summary statistics
    cursor.execute('''
        SELECT yeshiva_id, COUNT(*) as count
        FROM properties
        GROUP BY yeshiva_id
        ORDER BY count DESC
    ''')

    print("\n" + "==" * 30)
    print("Property Records Summary")
    print("==" * 30)

    for yeshiva_id, count in cursor.fetchall():
        print(f"  Yeshiva {yeshiva_id}: {count} properties")

    db.close()

    return loaded

def main():
    print("=" * 60)
    print("Property Records Loader")
    print("=" * 60)

    loaded = load_properties()

    print(f"\n{'=' * 60}")
    print(f"✓ Successfully loaded {loaded} property records")
    print(f"✓ Property data loading complete!")
    print(f"{'=' * 60}")

if __name__ == '__main__':
    main()
