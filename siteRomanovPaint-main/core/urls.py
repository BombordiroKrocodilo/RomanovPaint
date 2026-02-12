"""
URL configuration for core project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from django.urls import re_path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('my_siteApp.urls')),
    
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('about/', TemplateView.as_view(template_name='index.html')),
    path('works/', TemplateView.as_view(template_name='index.html')),
    path('articles/', TemplateView.as_view(template_name='index.html')),
    path('create-article/', TemplateView.as_view(template_name='index.html')),
    path('feedback/', TemplateView.as_view(template_name='index.html')),
    path('login/', TemplateView.as_view(template_name='index.html')),
    path('register/', TemplateView.as_view(template_name='index.html')),
    
    path('articles/category/<str:category>/', TemplateView.as_view(template_name='index.html')),
    path('articles/<int:id>/', TemplateView.as_view(template_name='index.html')),
    path('edit-article/<int:id>/', TemplateView.as_view(template_name='index.html')),

    re_path(r'^.*$', TemplateView.as_view(template_name='index.html')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
