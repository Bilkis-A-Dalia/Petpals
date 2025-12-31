from django.urls import path
from . import views

urlpatterns = [
    path('', views.adoption_list, name='adoption_list'),
    path('request/<int:pet_id>/', views.adoption_request, name='adoption_request'),
    path('detail/<int:request_id>/', views.adoption_detail, name='adoption_detail'),

]
