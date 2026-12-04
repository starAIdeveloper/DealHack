from django.contrib import admin
from django.urls import path,include
from dealhack import views
urlpatterns=[path('admin/',admin.site.urls),path('accounts/',include('django.contrib.auth.urls')),path('healthz/',views.healthz),path('references/',views.reference_list,name='reference_list'),path('references/<str:reference_id>/',views.reference_detail,name='reference_detail'),path('api/listing-references',views.references_json,name='listing_references_api'),path('api/listing-references/<str:reference_id>',views.reference_json,name='listing_reference_api')]
