from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/donor/', views.donor_signup, name='donor_signup'),
    path('signup/patient/', views.patient_signup, name='patient_signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('donate/', views.donate_blood, name='donate_blood'),
    path('request/', views.request_blood, name='request_blood'),
]
