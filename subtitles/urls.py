from django.urls import path
from . import views

app_name = 'subtitles'

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_file, name='upload'),
    path('job/<uuid:job_id>/', views.job_detail, name='job_detail'),
    path('job/<uuid:job_id>/status/', views.job_status, name='job_status'),
    path('download/<uuid:job_id>/<str:language>/', views.download_subtitle, name='download_subtitle'),
    path('jobs/', views.job_list, name='job_list'),
]
