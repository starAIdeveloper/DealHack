"""Job creation persists before enqueue, so broker outages do not lose accepted requests."""
from django.db import transaction
from dealhack.models import WorkflowJob

def create_job(*,kind,idempotency_key,deal=None):
    with transaction.atomic():
        job,created=WorkflowJob.objects.get_or_create(idempotency_key=idempotency_key,defaults={'kind':kind,'deal':deal})
        if job.kind!=kind or (deal and job.deal_id!=deal.id):raise ValueError('Idempotency key reused for a different operation')
        return job,created
