from django.urls import path
from dashboard import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('region/', views.region_analysis, name='region_analysis'),
    path('gender/', views.gender_analysis, name='gender_analysis'),
    path('infrastructure/', views.infrastructure, name='infrastructure'),
    path('trends/', views.trends, name='trends'),
    path('reports/', views.reports, name='reports'),
    path('api/data/', views.api_data, name='api_data'),
]
