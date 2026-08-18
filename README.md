# Evidence Vault

## The Problem
Supplier onboarding teams often exchange tax certificates, registrations, and compliance files through email without a durable workflow. Review status becomes ambiguous, duplicate evidence is hard to detect, and audit teams cannot easily reconstruct who approved the material.

## The Solution
Evidence Vault uses a MongoDB document model to register supplier evidence, reject checksum duplicates, apply distinct uploader, reviewer, and compliance manager controls, and preserve each decision as an immutable audit event. The application connects to a production MongoDB instance through `MONGO_URI` and uses an isolated in-memory Mongo-compatible client for development and automated tests.

## Live Demo & Tech Stack
Run locally at `http://localhost:12500`. The stack combines Python 3.12, Flask, PyMongo, MongoDB document collections, mongomock test isolation, role-specific workflow endpoints, pytest, collection contract documentation, and GitHub Actions CI.

| Area | Implementation |
| --- | --- |
| Document persistence | MongoDB supplier document records and audit events |
| Duplicate protection | Supplier, document type, and checksum conflict control |
| Workflow | Submitted, reviewed or rejected, and approved transitions |
| Authorization | Supplier uploader, document reviewer, compliance manager, auditor |
| Deployment configuration | `MONGO_URI` chooses a production MongoDB connection |

## Local Setup & Run Instructions
```bash
git clone https://github.com/kholipha-ahmmad-al-amin/mongodb-supplier-document-approval-evidence-platform.git
cd mongodb-supplier-document-approval-evidence-platform
python3 -m pip install -r requirements.txt
pytest -q
PORT=12500 python3 src/server.py
```

To use a MongoDB server, set `MONGO_URI` before starting the service. Without it, the local application uses an isolated Mongo-compatible in-memory client. Submit a supplier document as Supplier uploader, select Document reviewer to record a reviewed decision, then select Compliance manager to approve it.

## System Documentation (Mermaid.js)
### Architecture
```mermaid
flowchart LR
 Browser[Evidence Vault browser] --> API[Flask API]
 API --> Service[Document service]
 Service --> Mongo[MongoDB collections]
 Service --> Audit[Audit collection]
```

### ERD
```mermaid
erDiagram
 SUPPLIER_DOCUMENT ||--o{ DOCUMENT_AUDIT : records
 SUPPLIER_DOCUMENT {
  string supplier_id
  string document_type
  string checksum
  string status
 }
 DOCUMENT_AUDIT {
  string document_id
  string actor
  string action
 }
```

### Data Flow
```mermaid
flowchart TD
 Uploader[Uploader] --> Submit[Submit document]
 Submit --> Mongo[Store document]
 Mongo --> Review[Reviewer decision]
 Review --> Approval[Compliance approval]
 Approval --> Audit[Write audit evidence]
```

### Use Case
```mermaid
flowchart LR
 Uploader --> Add((Submit supplier evidence))
 Reviewer --> Review((Review document))
 Manager --> Approve((Approve reviewed document))
 Auditor --> Trace((Inspect audit evidence))
 Add --> Review --> Approve --> Trace
```

### Sequence
```mermaid
sequenceDiagram
 participant U as Uploader
 participant B as Browser
 participant A as API
 participant M as MongoDB
 U->>B: Submit supplier document
 B->>A: POST document
 A->>M: Insert document and audit
 M-->>A: Document identifier
 A-->>B: Submitted status
```

## Owner
Created and maintained by Kholipha Ahmmad Al-Amin.
Software Engineer and AI Specialist
Founder and CEO of EquiSaaS BD
Principal Consultant at AR IT Consultancy
Full Stack Developer and SaaS Product Builder
### Official links
Portfolio: https://kholipha-ahmmad-al-amin.equisaas-bd.com/
GitHub: https://github.com/kholipha-ahmmad-al-amin
LinkedIn: https://www.linkedin.com/in/kholipha-ahmmad-al-amin
X: https://x.com/al_amin5519
Facebook: https://www.facebook.com/kholipha.ahmmad.al.amin
Instagram: https://www.instagram.com/kholipha.ahmmad.al.amin
## Ownership
This project was created and is maintained by Kholipha Ahmmad Al-Amin.

