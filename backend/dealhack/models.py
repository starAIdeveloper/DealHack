import uuid
from django.conf import settings
from django.db import models

class Brokerage(models.Model):
    name=models.CharField(max_length=160,unique=True)
    slug=models.SlugField(unique=True)
    active=models.BooleanField(default=True)
    representation_rules=models.JSONField(default=dict,blank=True)
    def __str__(self): return self.name

class Deal(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    brokerage=models.ForeignKey(Brokerage,on_delete=models.PROTECT,related_name='deals')
    broker=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='assigned_deals')
    company_name=models.CharField(max_length=240)
    website=models.CharField(max_length=400,blank=True)
    industry=models.CharField(max_length=140)
    description=models.TextField(blank=True)
    seller_name=models.CharField(max_length=240)
    seller_email=models.EmailField()
    notes=models.TextField(blank=True)
    workflow_status=models.CharField(max_length=60,default='intake')
    asking_price=models.DecimalField(max_digits=16,decimal_places=2,null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):return self.company_name

class SourceRecord(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    deal=models.ForeignKey(Deal,on_delete=models.CASCADE,related_name='sources')
    title=models.CharField(max_length=255)
    source_kind=models.CharField(max_length=60)
    private_file_key=models.CharField(max_length=500,blank=True)
    sha256=models.CharField(max_length=64,blank=True)
    locator=models.CharField(max_length=500,blank=True)
    approval_status=models.CharField(max_length=20,default='unreviewed',choices=[('unreviewed','Unreviewed'),('approved','Approved'),('rejected','Rejected')])
    approved_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    created_at=models.DateTimeField(auto_now_add=True)

class Fact(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    deal=models.ForeignKey(Deal,on_delete=models.CASCADE,related_name='facts')
    field_name=models.CharField(max_length=160)
    value=models.JSONField()
    source=models.ForeignKey(SourceRecord,on_delete=models.PROTECT,related_name='supported_facts')
    source_locator=models.CharField(max_length=500)
    status=models.CharField(max_length=24,default='proposed',choices=[('proposed','Proposed'),('verified','Verified'),('rejected','Rejected')])
    approved_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    approved_at=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: indexes=[models.Index(fields=['deal','field_name','status'],name='dealhack_fact_deal_fld_idx')]

class DocumentVersion(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    deal=models.ForeignKey(Deal,on_delete=models.CASCADE,related_name='documents')
    kind=models.CharField(max_length=40) # interview / cim / marketplace / overview / admin
    version=models.PositiveIntegerField()
    status=models.CharField(max_length=32,default='draft')
    source_fact_ids=models.JSONField(default=list,blank=True)
    content=models.JSONField(default=dict,blank=True)
    layout=models.JSONField(default=dict,blank=True)
    rendered_pages=models.JSONField(default=list,blank=True)
    qc_findings=models.JSONField(default=list,blank=True)
    private_artifact_key=models.CharField(max_length=500,blank=True)
    approved_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    approved_at=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['deal','kind','version'],name='unique_deal_document_version')]

class ListingReference(models.Model):
    reference_id=models.CharField(max_length=20,primary_key=True)
    example_number=models.PositiveSmallIntegerField()
    email_subject=models.CharField(max_length=250,blank=True)
    source_file=models.CharField(max_length=250)
    source_sha256=models.CharField(max_length=64)
    data=models.JSONField()
    imported_at=models.DateTimeField(auto_now=True)
    class Meta: ordering=['example_number']

class WorkflowJob(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    deal=models.ForeignKey(Deal,null=True,blank=True,on_delete=models.CASCADE,related_name='jobs')
    kind=models.CharField(max_length=50)
    idempotency_key=models.CharField(max_length=200,unique=True)
    state=models.CharField(max_length=32,default='queued',choices=[('queued','Queued'),('running','Running'),('succeeded','Succeeded'),('failed','Failed'),('blocked','Blocked')])
    checkpoint=models.JSONField(default=dict,blank=True)
    result=models.JSONField(default=dict,blank=True)
    attempts=models.PositiveIntegerField(default=0)
    lease_expires_at=models.DateTimeField(null=True,blank=True)
    last_error=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

class OutboundMessage(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    deal=models.ForeignKey(Deal,on_delete=models.CASCADE,related_name='outbox')
    idempotency_key=models.CharField(max_length=200,unique=True)
    recipient=models.EmailField()
    subject=models.CharField(max_length=240)
    body_digest=models.CharField(max_length=64)
    status=models.CharField(max_length=40,default='provider_not_configured')
    provider_message_id=models.CharField(max_length=200,blank=True)
    provider_accepted_at=models.DateTimeField(null=True,blank=True)
    seller_opened_at=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

class AuditEvent(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    deal=models.ForeignKey(Deal,null=True,blank=True,on_delete=models.SET_NULL)
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    action=models.CharField(max_length=100)
    details=models.JSONField(default=dict,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
