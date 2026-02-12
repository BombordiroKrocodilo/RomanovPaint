from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenVerifyView

urlpatterns = [
    path('auth/register/', views.api_register, name='api_register'),
    path('auth/login/', views.api_login, name='api_login'),
    path('auth/logout/', views.api_logout, name='api_logout'),
    path('auth/token/refresh/', views.api_token_refresh, name='api_token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='api_token_verify'),
    path('auth/profile/', views.api_user_profile, name='api_user_profile'),
    
    path('articles/', views.api_articles_list, name='api_articles_list'),
    path('articles/<int:id>/', views.api_article_detail, name='api_article_detail'),
    path('articles/create/', views.api_create_article, name='api_create_article'),
    path('articles/<int:id>/update/', views.api_update_article, name='api_update_article'),
    path('articles/<int:id>/delete/', views.api_delete_article, name='api_delete_article'),
    path('articles/category/<str:category>/', views.api_articles_by_category, name='api_articles_by_category'),
    path('articles/sort/date/', views.api_articles_sorted_by_date, name='api_articles_sorted_by_date'),
    
    path('comment/', views.api_comments_list, name='api_comments_list'),
    path('comment/<int:id>/', views.api_comment_detail, name='api_comment_detail'),
    path('comment/create/', views.api_create_comment, name='api_create_comment'),
    path('comment/<int:id>/update/', views.api_update_comment, name='api_update_comment'),
    path('comment/<int:id>/delete/', views.api_delete_comment, name='api_delete_comment'),
]