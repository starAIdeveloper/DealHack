"""Release gates only; real visual rendering and human/editor review are required elsewhere."""
from django.core.exceptions import ValidationError
from dealhack.models import Fact

def enforce_publishable(document):
    """Fail closed: no publishing of unsupported or unrendered claims."""
    ids=document.source_fact_ids or []
    if not ids:raise ValidationError('Document contains no fact provenance')
    approved=Fact.objects.filter(deal=document.deal,source__deal=document.deal,id__in=ids,status='verified',source__approval_status='approved').count()
    if approved!=len(set(ids)):raise ValidationError('Every published fact must have an approved source')
    if document.kind=='cim':
        expected=document.layout.get('slide_count',0)
        if expected<=0 or len(document.rendered_pages)!=expected:raise ValidationError('All CIM slides must be rendered before release')
        if any(x.get('severity')=='critical' and not x.get('resolved') for x in document.qc_findings):raise ValidationError('Unresolved critical visual/editor defects')
        if not document.content.get('principal_editor_reviewed',False):raise ValidationError('Principal Editor review incomplete')
    return True

def validate_titles(website,bbs,subtitle):
    errors=[]
    for k,v,maxlen in [('website',website,140),('bbs',bbs,70),('subtitle',subtitle,70)]:
        if len(v)>maxlen:errors.append(f'{k} title exceeds {maxlen} characters')
    return errors

def bbs_tier(asking_price=None,earnings=None,open_price=False):
    if asking_price is not None:
        return 'Diamond' if asking_price>7_000_000 else 'Showcase'
    if open_price and earnings is not None:
        return 'Diamond' if earnings>2_000_000 else 'Showcase'
    return 'Needs administrative confirmation'
