import mongomock
import pytest
from src.domain import DocumentService, DomainError
uploader={'name':'Tasnim Akter','role':'supplier-uploader'}; reviewer={'name':'Rafi Hasan','role':'document-reviewer'}; manager={'name':'Mita Roy','role':'compliance-manager'}
payload={'supplier_id':'SUP-61','document_type':'Tax Certificate','checksum':'sha256:abc'}
def fresh(): return DocumentService(mongomock.MongoClient()['test'])
def test_submits_reviews_and_approves_document():
    service=fresh(); document=service.register(uploader,payload); service.review(reviewer,document['id'],{'decision':'reviewed','note':'Registration verified'}); assert service.approve(manager,document['id'])['status']=='approved'; assert len(service.snapshot(manager)['audits'])==3
def test_requires_document_identity():
    with pytest.raises(DomainError): fresh().register(uploader,{'supplier_id':'','document_type':'Tax','checksum':'x'})
def test_blocks_unauthorized_submission():
    with pytest.raises(DomainError): fresh().register(reviewer,payload)
def test_detects_duplicate_checksum_conflict():
    service=fresh(); service.register(uploader,payload)
    with pytest.raises(DomainError): service.register(uploader,payload)
def test_rejects_missing_document_review():
    with pytest.raises(DomainError): fresh().review(reviewer,'not-an-object-id',{'decision':'reviewed','note':'x'})

