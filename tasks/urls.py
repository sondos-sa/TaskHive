from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Auth
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Tasks
    path('task/new/', views.post_task, name='post_task'),
    path('task/<int:pk>/', views.task_detail, name='task_detail'),
    path('task/<int:pk>/bid/', views.place_bid, name='place_bid'),
    path('task/<int:pk>/bids/', views.task_bids, name='task_bids'),
    path('task/<int:pk>/bids/<int:bid_id>/choose/', views.choose_winner, name='choose_winner'),
]