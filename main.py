#!/usr/bin/env python3
from flask import Flask, request, jsonify, redirect
import hashlib
import uuid

app = Flask(__name__)

# In-memory store
url_store = {}  # code -> url

def generate_code(url):
    """Generate a short code for a URL."""
    # Use a hash + uuid for uniqueness
    hash_input = url + str(uuid.uuid4())
    return hashlib.md5(hash_input.encode()).hexdigest()[:8]

@app.route('/', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

@app.route('/shorten', methods=['POST'])
def shorten():
    data = request.get_json(force=True)
    url = data.get('url')
    if not url:
        return jsonify({"error": "url is required"}), 400

    code = generate_code(url)
    url_store[code] = url
    return jsonify({"code": code}), 200

@app.route('/stats', methods=['GET'])
def stats():
    result = [{"code": code, "url": url} for code, url in url_store.items()]
    return jsonify(result), 200

@app.route('/<code>', methods=['GET'])
def resolve(code):
    if code in url_store:
        return redirect(url_store[code], code=302)
    return jsonify({"error": "not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
