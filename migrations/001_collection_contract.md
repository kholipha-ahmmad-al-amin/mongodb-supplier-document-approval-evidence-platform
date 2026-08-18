# MongoDB Collection Contract

The `supplier_documents` collection stores supplier_id, document_type, checksum, status, review_note, and created_at. Create a unique compound index on supplier_id, document_type, and checksum before a production rollout. The `document_audits` collection stores document_id, actor, action, and occurred_at and should be indexed by document_id and occurred_at.

