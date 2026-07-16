from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
import sys

# Handle imports for both module and standalone execution
try:
    from .config import DB_PATH
except ImportError:
    # When run as standalone script
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from config import DB_PATH

app = Flask(__name__)
CORS(app)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/status', methods=['GET'])
def get_status():
    conn = get_db_connection()
    last_reading = conn.execute('SELECT * FROM sensor_readings ORDER BY id DESC LIMIT 1').fetchone()
    conn.close()
    
    if last_reading:
        return jsonify(dict(last_reading))
    return jsonify({"error": "No data available"}), 404

@app.route('/api/history', methods=['GET'])
def get_history():
    conn = get_db_connection()
    readings = conn.execute('SELECT * FROM sensor_readings ORDER BY id DESC LIMIT 50').fetchall()
    conn.close()
    return jsonify([dict(row) for row in readings])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
