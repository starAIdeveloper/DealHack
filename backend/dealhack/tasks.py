"""Conservative durable job lifecycle: no unimplemented integration pretends success."""
from datetime import timedelta
from celery import shared_task
from django.db import transaction
from django.utils import timezone
from .models import WorkflowJob

SUPPORTED_KINDS={'website_research','slide_render','large_upload','deliver_email'}

@shared_task(name='dealhack.dispatch_jobs')
def dispatch_jobs():
    # Celery beat re-enqueues committed jobs; same idempotency key is enforced in PostgreSQL.
    from .tasks import run_job
    now=timezone.now()
    ids=list(WorkflowJob.objects.filter(state='queued').values_list('id',flat=True)[:50])
    ids+=list(WorkflowJob.objects.filter(state='running',lease_expires_at__lt=now).values_list('id',flat=True)[:50])
    for job_id in set(ids):run_job.delay(str(job_id))
    return len(ids)

@shared_task(name='dealhack.run_job',bind=True,acks_late=True,max_retries=3)
def run_job(self,job_id):
    with transaction.atomic():
        j=WorkflowJob.objects.select_for_update().get(id=job_id)
        if j.state in ('succeeded','blocked'):return j.state
        if j.state=='running' and j.lease_expires_at and j.lease_expires_at>timezone.now():return 'already running'
        j.state='running';j.attempts+=1;j.lease_expires_at=timezone.now()+timedelta(minutes=15);j.save(update_fields=['state','attempts','lease_expires_at','updated_at'])
    # In this starter, no external job is enabled. Fail CLOSED and make the missing provider visible.
    with transaction.atomic():
        j=WorkflowJob.objects.select_for_update().get(id=job_id)
        j.state='blocked';j.last_error='Integration not configured. Requires verified research/render/upload/email adapter.'
        j.checkpoint={**j.checkpoint,'blocked_at':'provider_adapter'}
        j.save(update_fields=['state','last_error','checkpoint','updated_at'])
    return 'blocked'
