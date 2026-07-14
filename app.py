from flask import Flask, render_template, request, jsonify
from detector import analyze_url

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    data = request.get_json()
    url_to_check = data.get('url', '')
    if not url_to_check:
        return jsonify({"error": "No URL provided"}), 400
    
    report = analyze_url(url_to_check)
    return jsonify(report)

if __name__ == '__main__':
    app.run(debug=True)