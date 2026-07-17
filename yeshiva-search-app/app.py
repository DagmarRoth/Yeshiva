#!/usr/bin/env python3
"""
Flask application for NPSE Yeshiva Funding Database
"""
from flask import Flask, render_template, jsonify, request
import sqlite3
import os

app = Flask(__name__)

DB_PATH = 'yeshiva_funding.db'

# Yeshiva data
YESHIVAS = {
    1: {'name': 'BNEI SHIMON YISROEL OF SOPRON', 'address': '215 Hewes Street, Brooklyn'},
    2: {'name': 'YESHIVA YESODE HATORAH', 'address': '116-128 Wallabout Street, Brooklyn'},
    3: {'name': 'YESHIVA BNOS AHAVAS ISRAEL', 'address': '2 Lee Avenue, Brooklyn'},
    4: {'name': 'MOSDOS CHASIDEI SQ-T Y Y BORO PARK', 'address': '1373 42nd Street, Brooklyn'},
    5: {'name': 'BOBOVER YESHIVA BNEI ZION', 'address': '4206 15th Avenue, Brooklyn'},
    6: {'name': 'YESHIVA BOYAN', 'address': '0 Jenckes Street'},
    7: {'name': 'TALMUD TORAH OF KASHO', 'address': '324 Penn Street, Brooklyn'},
    8: {'name': 'YESHIVA TIFERES BUNIM', 'address': '0 Webster Avenue, Brooklyn'},
    9: {'name': 'YESHIVA MACHZIKEI HADAS', 'address': '0 59th Street, Brooklyn'},
}

def get_db():
    """Get database connection"""
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

@app.route('/')
def index():
    """Home page with search interface"""
    return render_template('index.html')

@app.route('/methodology')
def methodology():
    """Methodology note page"""
    return render_template('methodology.html')

@app.route('/yeshiva/<int:yeshiva_id>')
def yeshiva_detail(yeshiva_id):
    """Detail page for a specific yeshiva"""
    if yeshiva_id not in YESHIVAS:
        return "Yeshiva not found", 404

    yeshiva = YESHIVAS[yeshiva_id]
    db = get_db()
    cursor = db.cursor()

    # Get funding stats
    cursor.execute('''
        SELECT COUNT(*) as count, SUM(amount) as total
        FROM foil_transactions
        WHERE yeshiva_id = ?
    ''', (yeshiva_id,))

    funding_row = cursor.fetchone()
    funding_stats = {
        'count': funding_row['count'] or 0,
        'total': funding_row['total'] or 0.0
    }

    # Get property stats
    cursor.execute('''
        SELECT COUNT(*) as count
        FROM properties
        WHERE yeshiva_id = ?
    ''', (yeshiva_id,))

    property_row = cursor.fetchone()
    property_stats = {
        'count': property_row['count'] or 0
    }

    db.close()

    return render_template('yeshiva_detail.html',
                         yeshiva_id=yeshiva_id,
                         yeshiva=yeshiva,
                         funding_stats=funding_stats,
                         property_stats=property_stats)

@app.route('/api/search')
def api_search():
    """Search API endpoint"""
    search_query = request.args.get('q', '').upper()
    sort_by = request.args.get('sort', 'name')

    db = get_db()
    cursor = db.cursor()

    # Get all yeshivas with their funding stats using subqueries to avoid multiplication
    cursor.execute('''
        SELECT
            y.id,
            y.name,
            y.address,
            COALESCE((SELECT COUNT(*) FROM foil_transactions WHERE yeshiva_id = y.id), 0) as foil_transaction_count,
            COALESCE((SELECT SUM(amount) FROM foil_transactions WHERE yeshiva_id = y.id), 0) as foil_funding,
            COALESCE((SELECT COUNT(*) FROM properties WHERE yeshiva_id = y.id), 0) as acris_property_records
        FROM yeshivas y
        ORDER BY y.id
    ''')

    results = []
    for row in cursor.fetchall():
        yeshiva_data = {
            'id': row['id'],
            'name': row['name'],
            'address': row['address'],
            'foil_transaction_count': row['foil_transaction_count'],
            'foil_funding': float(row['foil_funding']) if row['foil_funding'] else 0,
            'acris_property_records': row['acris_property_records']
        }

        # Filter by search query
        if search_query and search_query not in yeshiva_data['name'].upper() and \
           search_query not in yeshiva_data['address'].upper():
            continue

        results.append(yeshiva_data)

    db.close()

    return jsonify({
        'success': True,
        'yeshiva_count': len(results),
        'yeshivas': results
    })

@app.route('/api/foil-transactions/<int:yeshiva_id>')
def api_foil_transactions(yeshiva_id):
    """Get FOIL transactions for a yeshiva"""
    db = get_db()
    cursor = db.cursor()

    cursor.execute('''
        SELECT id, yeshiva_id, check_number, amount, date, description, funding_type
        FROM foil_transactions
        WHERE yeshiva_id = ?
        ORDER BY date DESC
    ''', (yeshiva_id,))

    transactions = []
    for row in cursor.fetchall():
        transactions.append({
            'id': row['id'],
            'yeshiva_id': row['yeshiva_id'],
            'check_number': row['check_number'],
            'amount': float(row['amount']),
            'date': row['date'],
            'description': row['description'],
            'funding_type': row['funding_type']
        })

    db.close()

    return jsonify({
        'success': True,
        'count': len(transactions),
        'transactions': transactions
    })

@app.route('/api/properties/<int:yeshiva_id>')
def api_properties(yeshiva_id):
    """Get property records for a yeshiva"""
    db = get_db()
    cursor = db.cursor()

    cursor.execute('''
        SELECT id, yeshiva_id, property_id, address, property_type, recorded_date, document_type
        FROM properties
        WHERE yeshiva_id = ?
        ORDER BY recorded_date DESC
    ''', (yeshiva_id,))

    properties = []
    for row in cursor.fetchall():
        properties.append({
            'id': row['id'],
            'yeshiva_id': row['yeshiva_id'],
            'property_id': row['property_id'],
            'address': row['address'],
            'property_type': row['property_type'],
            'recorded_date': row['recorded_date'],
            'document_type': row['document_type']
        })

    db.close()

    return jsonify({
        'success': True,
        'count': len(properties),
        'properties': properties
    })

@app.route('/api/funding-by-type')
def api_funding_by_type():
    """Get funding breakdown by type"""
    db = get_db()
    cursor = db.cursor()

    cursor.execute('''
        SELECT funding_type, COUNT(*) as count, SUM(amount) as total
        FROM foil_transactions
        GROUP BY funding_type
        ORDER BY total DESC
    ''')

    result = {}
    for row in cursor.fetchall():
        result[row['funding_type']] = float(row['total'])

    db.close()

    return jsonify({
        'success': True,
        'funding_by_type': result
    })

@app.route('/api/stats')
def api_stats():
    """Get overall statistics"""
    db = get_db()
    cursor = db.cursor()

    cursor.execute('SELECT COUNT(*) as count FROM foil_transactions')
    transaction_count = cursor.fetchone()['count']

    cursor.execute('SELECT COUNT(*) as count FROM properties')
    property_count = cursor.fetchone()['count']

    cursor.execute('SELECT COUNT(*) as count FROM yeshivas')
    yeshiva_count = cursor.fetchone()['count']

    cursor.execute('SELECT SUM(amount) as total FROM foil_transactions')
    total_funding = cursor.fetchone()['total'] or 0

    db.close()

    return jsonify({
        'success': True,
        'transaction_count': transaction_count,
        'property_count': property_count,
        'yeshiva_count': yeshiva_count,
        'total_funding': float(total_funding)
    })

@app.route('/api/export-csv')
def api_export_csv():
    """Export all data as CSV"""
    import csv
    from io import StringIO

    db = get_db()
    cursor = db.cursor()

    cursor.execute('''
        SELECT
            y.name,
            ft.date,
            ft.description,
            ft.amount,
            ft.funding_type
        FROM foil_transactions ft
        JOIN yeshivas y ON ft.yeshiva_id = y.id
        ORDER BY y.name, ft.date DESC
    ''')

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Institution', 'Date', 'Description', 'Amount', 'Funding Type'])

    for row in cursor.fetchall():
        writer.writerow([row[0], row[1], row[2], row[3], row[4]])

    db.close()

    csv_data = output.getvalue()
    return csv_data, 200, {'Content-Disposition': 'attachment; filename=yeshiva_funding_data.csv'}

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=False, host='0.0.0.0', port=port)
