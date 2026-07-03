"""
Agentic AI Data Analyst - Flask Application Entry Point
Author: Virothi Sai Yeswanth
"""

from flask import Flask, render_template, request, jsonify
import os
import uuid
from config import Config
from orchestrator import Orchestrator

app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided. Please upload a CSV file.'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    if not file.filename.lower().endswith('.csv'):
        return jsonify({'error': 'Only CSV files are supported.'}), 400

    session_id = str(uuid.uuid4())[:8]
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{session_id}_{file.filename}")
    file.save(filepath)

    try:
        orchestrator = Orchestrator()
        results = orchestrator.run(filepath, session_id)
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'message': 'Agentic AI Data Analyst is running'})


if __name__ == '__main__':
    print("=" * 55)
    print("  Agentic AI Data Analyst")
    print("  Running at http://localhost:5000")
    print("=" * 55)
    app.run(debug=True, port=5000)
