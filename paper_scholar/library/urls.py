from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    path('', views.paper_list, name='paper_list'),
    path('<str:paper_id>/', views.paper_detail, name='paper_detail'),
]
