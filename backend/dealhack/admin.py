from django.contrib import admin
from .models import Brokerage,Deal,SourceRecord,Fact,DocumentVersion,ListingReference,WorkflowJob,OutboundMessage,AuditEvent
@admin.register(ListingReference)
class ListingReferenceAdmin(admin.ModelAdmin):
    list_display=('reference_id','example_number','email_subject','source_file')
    search_fields=('reference_id','email_subject','source_file')
    readonly_fields=('reference_id','example_number','email_subject','source_file','source_sha256','data','imported_at')
    def has_add_permission(self,request):return False
    def has_change_permission(self,request,obj=None):return False
    def has_delete_permission(self,request,obj=None):return False
@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display=('company_name','brokerage','broker','workflow_status','updated_at')
    search_fields=('company_name','seller_email')
    list_filter=('workflow_status','brokerage')
    def get_queryset(self,request):
        qs=super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(broker=request.user)
    def has_module_permission(self,request):return request.user.is_staff
    def has_view_permission(self,request,obj=None):return bool(request.user.is_superuser or (obj is not None and obj.broker_id==request.user.id))
@admin.register(Brokerage)
class BrokerageAdmin(admin.ModelAdmin):list_display=('name','slug','active')
@admin.register(SourceRecord)
class SourceRecordAdmin(admin.ModelAdmin):list_display=('title','deal','source_kind','approval_status')
@admin.register(Fact)
class FactAdmin(admin.ModelAdmin):list_display=('field_name','deal','status','source')
@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):list_display=('deal','kind','version','status','approved_at')
@admin.register(WorkflowJob)
class WorkflowJobAdmin(admin.ModelAdmin):list_display=('kind','state','attempts','updated_at')
@admin.register(OutboundMessage)
class OutboundMessageAdmin(admin.ModelAdmin):list_display=('recipient','status','provider_accepted_at')
@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):list_display=('action','actor','created_at')
