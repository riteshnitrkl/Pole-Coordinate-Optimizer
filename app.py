import os
import pandas as pd
import json
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
from flask_cors import CORS
from optimizer import remove_duplicate_poles, remove_duplicate_poles_by_distance

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = os.path.abspath('uploads')  
OUTPUT_FOLDER = os.path.abspath('output')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# CONFIGURABLE: Distance threshold in meters
MAX_DISTANCE_THRESHOLD = 30  # Change this to adjust sensitivity

@app.route('/')
def index():
    return jsonify({
        'status': 'Server running',
        'version': '2.0 - Duplicate Removal',
        'max_distance_threshold_m': MAX_DISTANCE_THRESHOLD,
        'endpoints': [
            '/upload',
            '/download',
            '/status'
        ]
    })

@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Upload CSV file and remove duplicate pole coordinates.
    Returns: Cleaned CSV + detailed cleaning report
    """
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No file selected'}), 400

    # Save uploaded file
    filename = secure_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], 'cleaned_poles.csv')
    report_path = os.path.join(app.config['OUTPUT_FOLDER'], 'cleaning_report.json')

    file.save(input_path)

    if not os.path.exists(input_path):
        return jsonify({'status': 'error', 'message': 'File saving failed'}), 500

    #  Run deduplication (using DBSCAN method - recommended)
    success, report = remove_duplicate_poles(
        input_path, 
        output_path, 
        max_distance_m=MAX_DISTANCE_THRESHOLD
    )

    if not success:
        return jsonify({
            'status': 'error', 
            'message': 'Processing failed - check CSV format'
        }), 400

    # Save report
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    return jsonify({
        'status': 'success',
        'message': 'Duplicates removed successfully!',
        'report': report,
        'download_url': '/download',
        'report_url': '/get_report'
    }), 200

@app.route('/download', methods=['GET'])
def download_file():
    """Download cleaned CSV file"""
    output_file = os.path.join(app.config['OUTPUT_FOLDER'], 'cleaned_poles.csv')
    if os.path.exists(output_file):
        return send_file(output_file, as_attachment=True, download_name='cleaned_poles.csv')
    return jsonify({'status': 'error', 'message': 'File not found'}), 404

@app.route('/get_report', methods=['GET'])
def get_report():
    """Get cleaning report as JSON"""
    report_file = os.path.join(app.config['OUTPUT_FOLDER'], 'cleaning_report.json')
    if os.path.exists(report_file):
        with open(report_file, 'r') as f:
            report = json.load(f)
        return jsonify({'status': 'success', 'report': report}), 200
    return jsonify({'status': 'error', 'message': 'Report not found'}), 404

@app.route('/status', methods=['GET'])
def status():
    """Check if files are ready"""
    output_file = os.path.join(app.config['OUTPUT_FOLDER'], 'cleaned_poles.csv')
    exists = os.path.exists(output_file)
    return jsonify({
        'cleaned_file_ready': exists,
        'output_folder': OUTPUT_FOLDER
    })

@app.route('/config', methods=['GET', 'POST'])
def config():
    """Get or update configuration"""
    global MAX_DISTANCE_THRESHOLD
    
    if request.method == 'GET':
        return jsonify({
            'max_distance_threshold_m': MAX_DISTANCE_THRESHOLD,
            'description': 'Points within this distance are considered duplicates'
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        if 'max_distance_threshold_m' in data:
            MAX_DISTANCE_THRESHOLD = float(data['max_distance_threshold_m'])
            return jsonify({
                'status': 'updated',
                'max_distance_threshold_m': MAX_DISTANCE_THRESHOLD
            })
        return jsonify({'status': 'error', 'message': 'Invalid data'}), 400

if __name__ == '__main__':
    print("🚀 Pole Coordinate Cleaner - v2.0")
    print(f"⚙️  Distance Threshold: {MAX_DISTANCE_THRESHOLD}m")
    print("📍 Visit http://localhost:5000 to see API status")
    app.run(debug=True)
