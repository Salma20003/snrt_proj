from django.urls import path
from . import views

urlpatterns = [
    
    path('', views.equipements_dashboard, name='equipements_dashboard'),
     path('equipements/', views.equipements_api, name='equipements_api'),
        path('equipements_merged_api', views.equipements_merged_api, name='equipements_merged_api'),
        path('api/latest-ird/', views.latest_ird_tsip, name='latest_ird_tsip'),
       path('api/equipements-ird/', views.equipements_ird_api, name='equipements_ird_api'),

        
    
]
