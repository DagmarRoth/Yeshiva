#!/usr/bin/env python3
"""
Initialize the database with proper schema
"""
import sqlite3

DB_PATH = 'yeshiva_funding.db'

# Yeshiva data
YESHIVAS = [
    (1, 'BNEI SHIMON YISROEL OF SOPRON', '215 Hewes Street, Brooklyn'),
    (2, 'YESHIVA YESODE HATORAH', '116-128 Wallabout Street, Brooklyn'),
    (3, 'YESHIVA BNOS AHAVAS ISRAEL', '2 Lee Avenue, Brooklyn'),
    (4, 'MOSDOS CHASIDEI SQ-T Y Y BORO PARK', '1373 42nd Street, Brooklyn'),
    (5, 'BOBOVER YESHIVA BNEI ZION', '4206 15th Avenue, Brooklyn'),
    (6, 'YESHIVA BOYAN', '0 Jenckes Street'),
    (7, 'TALMUD TORAH OF KASHO', '324 Penn Street, Brooklyn'),
    (8, 'YESHIVA TIFERES BUNIM', '0 Webster Avenue, Brooklyn'),
    (9, 'YESHIVA MACHZIKEI HADAS', '0 59th Street, Brooklyn'),
]

def init_db():
    """Initialize database with proper schema"""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()

    # Create yeshivas table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS yeshivas (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT,
            foil_funding REAL DEFAULT 0,
            foil_transaction_count INTEGER DEFAULT 0
        )
    ''')

    # Create properties table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            yeshiva_id INTEGER NOT NULL,
            property_id TEXT,
            address TEXT,
            property_type TEXT,
            recorded_date TEXT,
            document_type TEXT,
            FOREIGN KEY(yeshiva_id) REFERENCES yeshivas(id)
        )
    ''')

    # Create foil_transactions table (if not exists)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS foil_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            yeshiva_id INTEGER NOT NULL,
            check_number TEXT,
            amount REAL,
            date TEXT,
            description TEXT,
            funding_type TEXT,
            FOREIGN KEY(yeshiva_id) REFERENCES yeshivas(id)
        )
    ''')

    # Insert yeshivas
    for yeshiva_id, name, address in YESHIVAS:
        cursor.execute('''
            INSERT OR IGNORE INTO yeshivas (id, name, address)
            VALUES (?, ?, ?)
        ''', (yeshiva_id, name, address))

    db.commit()
    db.close()

    print("✓ Database initialized successfully")
    print(f"✓ {len(YESHIVAS)} institutions loaded")

if __name__ == '__main__':
    init_db()
