from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('design/new/', views.create_design, name='create_design'),
    path('design/<int:pk>/result/', views.design_result, name='design_result'),
    path('design/<int:pk>/pdf/', views.download_pdf, name='download_pdf'),
    path('design/<int:pk>/excel/', views.download_excel, name='download_excel'),
]
