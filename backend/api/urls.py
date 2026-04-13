from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_csv, name='upload'),
    path('history/', views.get_history, name='history'),
    path('history/<int:pk>/', views.get_history_detail, name='history-detail'),
    path('report/<int:pk>/', views.generate_pdf_report, name='report'),
]
