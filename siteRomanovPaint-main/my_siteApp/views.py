from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from .models import Article, Comment
from .serializers import *
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth.models import User
from django.db.models import Count

# JWT
@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    serializer = RegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Регистрация прошла успешно!',
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def api_login(request):
    serializer = LoginSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Вход выполнен успешно!',
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_logout(request):
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        
        return Response({
            'message': 'Успешный выход из системы'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Неверный токен'
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def api_token_refresh(request):
    refresh_token = request.data.get('refresh')
    
    if not refresh_token:
        return Response({
            'error': 'Refresh токен обязателен'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        refresh = RefreshToken(refresh_token)
        access_token = str(refresh.access_token)
        
        return Response({
            'access': access_token,
            'refresh': str(refresh)
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Неверный или просроченный refresh токен'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_user_profile(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)

# API
@api_view(['GET'])
@permission_classes([AllowAny])
def api_articles_list(request):
    """Список всех статей с количеством комментариев"""
    articles = Article.objects.annotate(comments_count=Count('comments'))
    serializer = ArticleListSerializer(articles, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def api_article_detail(request, id):
    """Статья по ID"""
    try:
        article = Article.objects.annotate(comments_count=Count('comments')).get(id=id)
        serializer = ArticleDetailSerializer(article)
        return Response(serializer.data)
    except Article.DoesNotExist:
        return Response(
            {'error': 'Статья не найдена'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_create_article(request):
    """Создать статью"""
    serializer = ArticleDetailSerializer(data=request.data)
    
    if serializer.is_valid():
        category = serializer.validated_data.get('category', 'news')
        if not Article.can_user_create_article(request.user, category):
            return Response(
                {'error': 'У вас нет прав для создания статей в этой категории!'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        article = serializer.save(user=request.user)
        return Response(
            ArticleDetailSerializer(article).data, 
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def api_update_article(request, id):
    """Обновить статью"""
    try:
        article = Article.objects.get(id=id)
    except Article.DoesNotExist:
        return Response(
            {'error': 'Статья не найдена'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    if article.user != request.user and not request.user.is_superuser:
        return Response(
            {'error': 'Вы можете редактировать только свои статьи!'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = ArticleDetailSerializer(article, data=request.data, partial=False)
    
    if serializer.is_valid():
        if 'category' in serializer.validated_data:
            new_category = serializer.validated_data['category']
            if not Article.can_user_create_article(request.user, new_category):
                return Response(
                    {'error': 'У вас нет прав для изменения категории на эту!'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        serializer.save()
        return Response(serializer.data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def api_delete_article(request, id):
    """Удалить статью"""
    try:
        article = Article.objects.get(id=id)
    except Article.DoesNotExist:
        return Response(
            {'error': 'Статья не найдена'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    if article.user != request.user and not request.user.is_superuser:
        return Response(
            {'error': 'Вы можете удалять только свои статьи!'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    article.delete()
    return Response(
        {'message': 'Статья успешно удалена'}, 
        status=status.HTTP_204_NO_CONTENT
    )

@api_view(['GET'])
@permission_classes([AllowAny])
def api_articles_by_category(request, category):
    """Фильтр по категории"""
    valid_categories = dict(Article.CATEGORY_CHOICES).keys()
    if category not in valid_categories:
        return Response(
            {'error': 'Неверная категория'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    articles = Article.objects.filter(category=category).annotate(comments_count=Count('comments'))
    serializer = ArticleListSerializer(articles, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def api_articles_sorted_by_date(request):
    """Сортировка по дате"""
    sort_order = request.GET.get('order', 'desc') 
    
    if sort_order == 'asc':
        articles = Article.objects.all().order_by('created_date')
    else:
        articles = Article.objects.all().order_by('-created_date')
    
    articles = articles.annotate(comments_count=Count('comments'))
    serializer = ArticleListSerializer(articles, many=True)
    return Response(serializer.data)

# Комментарии API
@api_view(['GET'])
@permission_classes([AllowAny])
def api_comments_list(request):
    """Список всех комментариев"""
    article_id = request.GET.get('article_id')
    
    if article_id:
        comments = Comment.objects.filter(article_id=article_id)
    else:
        comments = Comment.objects.all()
        
    serializer = CommentSerializer(comments, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def api_comment_detail(request, id):
    """Комментарий по ID"""
    try:
        comment = Comment.objects.get(id=id)
        serializer = CommentSerializer(comment)
        return Response(serializer.data)
    except Comment.DoesNotExist:
        return Response(
            {'error': 'Комментарий не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([AllowAny])
def api_create_comment(request):
    """Создать комментарий"""
    serializer = CommentSerializer(data=request.data)
    
    if serializer.is_valid():
        article_id = request.data.get('article')
        if not Article.objects.filter(id=article_id).exists():
            return Response(
                {'error': 'Статья не найдена'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        comment = serializer.save()
        return Response(
            CommentSerializer(comment).data, 
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def api_update_comment(request, id):
    """Обновить комментарий"""
    try:
        comment = Comment.objects.get(id=id)
    except Comment.DoesNotExist:
        return Response(
            {'error': 'Комментарий не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    if not request.user.is_superuser:
        return Response(
            {'error': 'У вас нет прав для редактирования комментариев!'},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = CommentSerializer(comment, data=request.data, partial=False)
    
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def api_delete_comment(request, id):
    """Удалить комментарий"""
    try:
        comment = Comment.objects.get(id=id)
    except Comment.DoesNotExist:
        return Response(
            {'error': 'Комментарий не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    if not request.user.is_superuser:
        return Response(
            {'error': 'У вас нет прав для удаления комментариев!'},
            status=status.HTTP_403_FORBIDDEN
        )

    comment.delete()
    return Response(
        {'message': 'Комментарий успешно удален'}, 
        status=status.HTTP_204_NO_CONTENT
    )