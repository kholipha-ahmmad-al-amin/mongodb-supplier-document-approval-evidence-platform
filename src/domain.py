from datetime import datetime, timezone
from bson import ObjectId

class DomainError(Exception):
    def __init__(self, code, message): super().__init__(message); self.code = code

class DocumentService:
    def __init__(self, database):
        self.documents = database['supplier_documents']
        self.audits = database['document_audits']
    def _role(self, actor, roles):
        if actor.get('role') not in roles: raise DomainError('FORBIDDEN', 'Role is not allowed to perform this operation')
    def _text(self, value, label):
        if not isinstance(value, str) or not value.strip(): raise DomainError('VALIDATION', f'{label} is required')
        return value.strip()
    def _audit(self, actor, document_id, action):
        self.audits.insert_one({'document_id': document_id, 'actor': actor.get('name', 'Unknown'), 'action': action, 'occurred_at': datetime.now(timezone.utc).isoformat()})
    def register(self, actor, input):
        self._role(actor, {'supplier-uploader'})
        supplier_id = self._text(input.get('supplier_id'), 'Supplier ID')
        document_type = self._text(input.get('document_type'), 'Document type')
        checksum = self._text(input.get('checksum'), 'Document checksum')
        if self.documents.find_one({'supplier_id': supplier_id, 'document_type': document_type, 'checksum': checksum}): raise DomainError('CONFLICT', 'This supplier document checksum already exists')
        record = {'supplier_id': supplier_id, 'document_type': document_type, 'checksum': checksum, 'status': 'submitted', 'review_note': None, 'created_at': datetime.now(timezone.utc).isoformat()}
        result = self.documents.insert_one(record); record['id'] = str(result.inserted_id); record.pop('_id', None); self._audit(actor, record['id'], 'document.submitted'); return record
    def review(self, actor, document_id, input):
        self._role(actor, {'document-reviewer'})
        document = self._find(document_id)
        if document['status'] != 'submitted': raise DomainError('CONFLICT', 'Only submitted documents can be reviewed')
        decision = input.get('decision');
        if decision not in {'reviewed', 'rejected'}: raise DomainError('VALIDATION', 'Decision must be reviewed or rejected')
        note = self._text(input.get('note'), 'Review note')
        self.documents.update_one({'_id': document['_id']}, {'$set': {'status': decision, 'review_note': note}}); document.update({'status': decision, 'review_note': note}); self._audit(actor, document_id, f'document.{decision}'); return self._serial(document)
    def approve(self, actor, document_id):
        self._role(actor, {'compliance-manager'})
        document = self._find(document_id)
        if document['status'] != 'reviewed': raise DomainError('CONFLICT', 'Only reviewed documents can be approved')
        self.documents.update_one({'_id': document['_id']}, {'$set': {'status': 'approved'}}); document['status'] = 'approved'; self._audit(actor, document_id, 'document.approved'); return self._serial(document)
    def _find(self, document_id):
        try: identifier = ObjectId(document_id)
        except Exception: raise DomainError('NOT_FOUND', 'Supplier document was not found')
        document = self.documents.find_one({'_id': identifier})
        if not document: raise DomainError('NOT_FOUND', 'Supplier document was not found')
        return document
    def _serial(self, document):
        data = dict(document); data['id'] = str(data.pop('_id')); return data
    def snapshot(self, actor):
        self._role(actor, {'supplier-uploader', 'document-reviewer', 'compliance-manager', 'auditor'})
        docs = [self._serial(item) for item in self.documents.find().sort('created_at', -1)]
        audits = []
        for item in self.audits.find().sort('occurred_at', -1): item['id'] = str(item.pop('_id')); audits.append(item)
        return {'documents': docs, 'audits': audits}

