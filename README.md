# Arduino Sensor Monitor

A full-stack web application for real-time monitoring and visualization of sensor data collected from an Arduino microcontroller. The project features a Python Flask backend, a responsive HTML/JS frontend with live charts, and data persistence using both SQLite and CSV formats.

## Features

* **Real-time Data Streaming:** Reads distance (Ultrasonic sensor HC-SR04) and light intensity (LDR sensor) data from Arduino over a serial port.
* **Interactive Frontend Dashboard:** Built with HTML, CSS, and JavaScript, featuring:
  * Live-updating line charts using **Chart.js**.
  * Analog-style gauge dials for at-a-glance readings.
  * Tabbed navigation for data tables, charts, and dials.
* **Data Storage:** Automatically logs measurements into a local SQLite database (`sensor_data.db`) and exports session histories to CSV files.
* **Historical Data Viewer:** Allows users to load past measurements from files or the database via the web interface.

## Project Structure

* **`index.html`** – Frontend user interface and client-side visualization logic.
* **`app.py`** – Python Flask backend managing serial communication, database operations, and API routing.
* **`arduino_sensor.ino`** – Arduino sketch handling sensor measurements and serial output.

## Technologies Used

* **Hardware:** Arduino, HC-SR04 Ultrasonic Sensor, LDR (Light Dependent Resistor)
* **Backend:** Python, Flask, PySerial, SQLite, CSV
* **Frontend:** HTML5, CSS3, JavaScript, Chart.js, Gauge.js

## Getting Started

### Prerequisites

Make sure you have Python installed along with the required packages:
```bash
pip install flask pyserial
```
### Running the Application

1. Connect your Arduino with the uploaded `arduino_sensor.ino` script to your computer.
2. Update the serial port path in `app.py` if necessary (default is `/dev/ttyS0`).
3. Start the Flask server:
   ```bash
   python app.py
   ```
