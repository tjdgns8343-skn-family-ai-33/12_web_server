from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.chat_page, name='chat_page'),     # GET  화면
    path('api/', views.chat_api, name='chat_api'),   # POST 질문 → JSON 답변
    path('reset/', views.reset_chat, name='reset_chat'),  # POST 새 대화
]
