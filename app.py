"""
Weapon Detection with Audio Alert using EfficientDet
Main Flask Application
"""

import os
import cv2
import time
import json
import base64
import numpy as np
from flask import Flask, render_template, request, jsonify, Response
from werkzeug.utils import secure_filename
from utils.detector import WeaponDetector
from utils.alert import AlertSystem

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 MB

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov'}

detector = WeaponDetector()
alert_system = AlertSystem()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def encode_image(img):
    """Encode OpenCV image to base64 for JSON transport."""
    _, buffer = cv2.imencode('.jpg', img)
    return base64.b64encode(buffer).decode('utf-8')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/detect_image', methods=['POST'])
def detect_image():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # Read and process image
    img = cv2.imread(filepath)
    if img is None:
        return jsonify({'error': 'Could not read image'}), 400

    result_img, detections = detector.detect(img)

    # Save output
    out_path = os.path.join(app.config['OUTPUT_FOLDER'], f'result_{filename}')
    cv2.imwrite(out_path, result_img)

    weapon_detected = any(d['class'] != 'Person' for d in detections)
    alert_triggered = alert_system.check_and_alert(weapon_detected)

    return jsonify({
        'image': encode_image(result_img),
        'detections': detections,
        'weapon_detected': weapon_detected,
        'alert_triggered': alert_triggered,
        'total_objects': len(detections)
    })


@app.route('/detect_video', methods=['POST'])
def detect_video():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    def generate_frames():
        cap = cv2.VideoCapture(filepath)
        frame_count = 0
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1
            # Process every 3rd frame for speed
            if frame_count % 3 != 0:
                continue

            result_frame, detections = detector.detect(frame)
            weapon_detected = any(d['class'] != 'Person' for d in detections)
            alert_triggered = alert_system.check_and_alert(weapon_detected)

            payload = {
                'frame': encode_image(result_frame),
                'detections': detections,
                'weapon_detected': weapon_detected,
                'alert_triggered': alert_triggered,
                'frame_number': frame_count,
                'total_frames': total_frames,
                'progress': round((frame_count / total_frames) * 100, 1)
            }

            yield f"data: {json.dumps(payload)}\n\n"

        cap.release()
        yield f"data: {json.dumps({'done': True})}\n\n"

    return Response(generate_frames(), mimetype='text/event-stream')


@app.route('/stats')
def get_stats():
    return jsonify(alert_system.get_stats())


if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('outputs', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
