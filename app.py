from flask import Flask, render_template_string, jsonify, request
import threading
import serial
import time
import sqlite3
import csv
import os
import json

current_distances = []
current_lights = []

def save_to_file(distances, lights):
    # Get the path to the 'Documents' directory
    documents_path = os.path.expanduser('~') + '/Documents/sensor_data.csv'
    
    file_exists = os.path.isfile(documents_path)
    with open(documents_path, 'a', newline='') as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(['timestamp', 'distances', 'lights'])
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        writer.writerow([timestamp, json.dumps(distances), json.dumps(lights)])

app = Flask(__name__)

# Serial port (modify as needed)
ser = serial.Serial('/dev/ttyS0', 9600, timeout=1)

# Sensor data buffers
distance_values = []
light_values = []

# Database connection setup
def init_db():
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS data
                      (id INTEGER PRIMARY KEY AUTOINCREMENT,
                       timestamp TEXT,
                       distances TEXT,
                       lights TEXT)''')
    conn.commit()
    conn.close()

def save_to_db(distance, light):
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute("INSERT INTO data (timestamp, distances, lights) VALUES (?, ?, ?)", 
                   (timestamp, json.dumps([distance]), json.dumps([light])))
    conn.commit()
    conn.close()

# Global variables
last_line = "No data received yet"
monitoring_active = False
reading_thread_running = True
pause_data = False

def read_serial():
    global last_line, current_distances, current_lights
    while reading_thread_running:
        if monitoring_active and not pause_data and ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()
            last_line = line

            parts = line.split(',')
            if len(parts) == 2:
                try:
                    distance = float(parts[0])
                    light = float(parts[1])

                    distance_values.append(distance)
                    light_values.append(light)

                    if len(distance_values) > 50:
                        distance_values.pop(0)
                    if len(light_values) > 50:
                        light_values.pop(0)

                    current_distances.append(distance)
                    current_lights.append(light)

                except ValueError:
                    pass

@app.route('/')
def index():
    html = open('index.html').read()
    return render_template_string(html, last_line=last_line)
    
@app.route('/data')
def data():
    labels = list(range(len(distance_values)))
    return jsonify({
        'labels': labels,
        'distance': distance_values,
        'light': light_values,
    })

@app.route('/data/file')
def data_from_file():
    index = int(request.args.get('index', 0))
    with open(os.path.expanduser('~') + '/Documents/sensor_data.csv', 'r') as csvfile:
        reader = list(csv.DictReader(csvfile))
        if index < len(reader):
            row = reader[index]
            try:
                # Parse JSON string to Python list
                distances = json.loads(row['distances'])
                lights = json.loads(row['lights'])
                
                return jsonify({
                    'timestamp': row['timestamp'],
                    'distance': distances,
                    'light': lights
                })
            except json.JSONDecodeError:
                return jsonify({'error': 'Failed to parse JSON data from CSV.'}), 400
        else:
            return jsonify({'error': 'Invalid index.'}), 400

@app.route('/data/database')
def data_from_database():
    index = int(request.args.get('index', 0))
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, distances, lights FROM data LIMIT 1 OFFSET ?", (index,))
    row = cursor.fetchone()
    conn.close()
    if row:
        try:
            data = {
                'timestamp': row[0],
                'distance': json.loads(row[1]),
                'light': json.loads(row[2])
            }
            return jsonify(data)
        except json.JSONDecodeError:
            return jsonify({'error': 'Failed to parse JSON data from database.'}), 400
    else:
        return jsonify({'error': 'Invalid index.'}), 400


@app.route('/open', methods=['POST'])
def open_connection():
    if not ser.is_open:
        ser.open()
    return jsonify({'status': 'Connection established with device.'})

@app.route('/start-monitoring', methods=['POST'])
def start_monitoring():
    global monitoring_active, pause_data
    monitoring_active = True
    pause_data = False
    return jsonify({'status': 'Monitoring started.'})

@app.route('/stop-monitoring', methods=['POST'])
def stop_monitoring():
    global monitoring_active
    monitoring_active = False
    return jsonify({'status': 'Monitoring stopped.'})

@app.route('/close', methods=['POST'])
def close_connection():
    global monitoring_active, pause_data, current_distances, current_lights
    monitoring_active = False
    pause_data = True

    if current_distances and current_lights:
        # Save to database
        conn = sqlite3.connect('sensor_data.db')
        cursor = conn.cursor()
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("INSERT INTO data (timestamp, distances, lights) VALUES (?, ?, ?)", 
                       (timestamp, json.dumps(current_distances), json.dumps(current_lights)))
        conn.commit()
        conn.close()

        # Save to CSV file
        save_to_file(current_distances, current_lights)

        # Clear current session data buffers
        current_distances = []
        current_lights = []

    if ser.is_open:
        ser.close()
    return jsonify({'status': 'Connection closed and data saved.'})


if __name__ == '__main__':
    init_db()
    threading.Thread(target=read_serial, daemon=True).start()
    app.run(debug=True, host='0.0.0.0', port=5000)