from django.urls import path
from . import views

urlpatterns = [
    path('videos/', views.video_list, name='video_list'),
    path('photos/', views.photo_list, name='photo_list'),
    path('nutrition/', views.nutrition_view, name='nutrition'),
]