"""
Simple test server to verify Flask works
"""
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/api/translate", methods=["POST"])
def translate():
    from flask import request
    data = request.json
    text = data.get("text", "")
    
    # Simple test - just return the input
    return jsonify({
        "success": True,
        "original_text": text,
        "translated_text": f"[Test mode] {text}",
        "model": "test"
    })

if __name__ == "__main__":
    print("Starting simple test server on port 5002...")
    app.run(host="0.0.0.0", port=5002, debug=False)
