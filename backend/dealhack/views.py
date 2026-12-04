from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse,Http404
from django.shortcuts import render,get_object_or_404
from .models import ListingReference

def healthz(request):return JsonResponse({'status':'alive'})

@staff_member_required
def reference_list(request):
    examples=ListingReference.objects.all()
    q=request.GET.get('q','').strip()[:80]
    if q: examples=examples.filter(email_subject__icontains=q)
    return render(request,'dealhack/reference_list.html',{'examples':examples[:100], 'q':q})

@staff_member_required
def reference_detail(request,reference_id):
    example=get_object_or_404(ListingReference,reference_id=reference_id)
    return render(request,'dealhack/reference_detail.html',{'example':example,'record':example.data})

@staff_member_required
def references_json(request):
    page=max(1,min(100,int(request.GET.get('page','1')))) if request.GET.get('page','1').isdigit() else 1
    limit=max(1,min(50,int(request.GET.get('limit','12')))) if request.GET.get('limit','12').isdigit() else 12
    q=request.GET.get('q','').strip()[:80]
    tier=request.GET.get('tier','')
    rows=ListingReference.objects.all()
    if q: rows=rows.filter(email_subject__icontains=q)
    if tier in ('Diamond','Showcase'): rows=rows.filter(data__bbs__tierFromSource=tier)
    total=rows.count()
    entries=[]
    for x in rows[(page-1)*limit:page*limit]:
        v=dict(x.data)
        v.pop('sourceText',None);v.pop('sourceParagraphs',None)
        entries.append(v)
    return JsonResponse({'total':total,'page':page,'limit':limit,'examples':entries})

@staff_member_required
def reference_json(request,reference_id):
    return JsonResponse({'example':get_object_or_404(ListingReference,reference_id=reference_id).data})
