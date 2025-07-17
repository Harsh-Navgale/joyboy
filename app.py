# JoyBoy CTF Lab - Flask App (Insane Edition)

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_from_directory
import jwt
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = 'onepiece-joyboy-secret'

# Static fake users
users = {
    "luffy@grandline.com": {
        "password": "sunacagod",
        "role": "marine"
    },
    "admin@example.com": {
        "password": "admin123",
        "role": "marine"
    }
}

jwt_secret = "NIKA-NIKA-NO-MI"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/robots.txt')
def robots():
    return send_from_directory('.', 'robots.txt')

@app.route('/grafana/')
def grafana():
    return render_template('grafana.html')

@app.route('/cam-feed/')
def cam_feed():
    return render_template('cam_feed.html')

@app.route('/denden/')
def denden():
    return render_template('denden.html')

@app.route('/marines/')
def marines():
    return render_template('marines.html')

@app.route('/swagger-joyboy/')
def swagger_ui():
    return render_template('swagger.html')

@app.route('/uploads/')
def uploads_index():
    return render_template('uploads.html')

@app.route('/uploads/<path:filename>')
def serve_uploads(filename):
    return send_from_directory('uploads', filename)

@app.route('/api/login', methods=['POST'])
def login():
    if not request.is_json:
        return jsonify({ 'error': 'Expected application/json payload with email and password.' }), 400

    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        missing = []
        if not email:
            missing.append("email")
        if not password:
            missing.append("password")
        return jsonify({ 'error': f"Missing required fields: {', '.join(missing)}" }), 400

    user = users.get(email)
    if user and user['password'] == password:
        token = jwt.encode({
            'sub': email,
            'role': user['role'],
            'exp': datetime.utcnow() + timedelta(minutes=30),
            'kid': 'main'
        }, jwt_secret, algorithm='HS256')
        return jsonify({ 'token': token })
    return jsonify({ 'error': 'Invalid credentials' }), 401

@app.route('/api/system/telemetry', methods=['GET'])
def reveal_legacy():
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({ 'error': 'Missing token' }), 401
    try:
        token = auth_header.split(" ")[1]
        decoded = jwt.decode(token, jwt_secret, algorithms=['HS256'])
        if decoded.get("role") == "gear5":
            return jsonify({
                "message": "Gear5 protocol engaged. Legacy unlocked.",
                "data": "HICA{gear5_awakening_joyboy_legacy}"
            })
        return jsonify({ "error": "You are not ready for Gear 5." }), 403
    except Exception as e:
        return jsonify({ 'error': str(e) }), 403

@app.route('/api/core/logs/status')
def decoy_one():
    return jsonify({ "error": "Access denied. Audit trail restricted." }), 403

@app.route('/api/internal/session/data')
def decoy_two():
    return jsonify({ "error": "Unauthorized request. Session signature missing." }), 401

@app.route('/api/getlogs')
def fake_lfi():
    file = request.args.get('file')
    if not file:
        return "Missing file parameter", 400
    if "passwd" in file:
        return """root:x:0:0:JoyBoy:/home/ancient:/bin/bash\nluffy:x:1337:1337:StrawHat:/home/luffy:/bin/hack\nzoro:x:1338:1338:Swordsman:/home/zoro:/bin/slash\n""", 200
    return "File not found or access denied.", 403

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
