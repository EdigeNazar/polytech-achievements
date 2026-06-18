from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('add/', views.add_achievement, name='add_achievement'),
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile, name='profile'),
    path('teachers/<int:pk>/', views.teacher_detail, name='teacher_detail'),
    path('achievements/<int:pk>/', views.achievement_detail, name='achievement_detail'),
    path('edit/<int:pk>/', views.edit_achievement, name='edit_achievement'),
    path('delete/<int:pk>/', views.delete_achievement, name='delete_achievement'),
    path('teachers/', views.teachers_list, name='teachers'),
]
