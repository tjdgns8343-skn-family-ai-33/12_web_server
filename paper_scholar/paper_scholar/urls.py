from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='library:paper_list')),
    path('library/', include('library.urls')),
    path('chat/', include('chat.urls')),
]
