import os
import mongomock
from pymongo import MongoClient
from flask import Flask, jsonify, request, send_from_directory
from domain import DocumentService, DomainError
app = Flask(__name__, static_folder='../public', static_url_path='')
client = MongoClient(os.environ['MONGO_URI']) if os.environ.get('MONGO_URI') else mongomock.MongoClient()
service = DocumentService(client['supplier_approval'])
def actor(): return {'name': request.headers.get('X-Actor-Name', 'Tasnim Akter'), 'role': request.headers.get('X-Actor-Role', 'supplier-uploader')}
@app.errorhandler(DomainError)
def error_handler(error): return jsonify({'error': str(error), 'code': error.code}), 400
@app.get('/')
def home(): return send_from_directory(app.static_folder, 'index.html')
@app.get('/api/snapshot')
def snapshot(): return jsonify(service.snapshot(actor()))
@app.post('/api/documents')
def register(): return jsonify(service.register(actor(), request.get_json(silent=True) or {})), 201
@app.post('/api/documents/<document_id>/review')
def review(document_id): return jsonify(service.review(actor(), document_id, request.get_json(silent=True) or {}))
@app.post('/api/documents/<document_id>/approve')
def approve(document_id): return jsonify(service.approve(actor(), document_id))
if __name__ == '__main__': app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '12500')), debug=False)

