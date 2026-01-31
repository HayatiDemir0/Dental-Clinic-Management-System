from django.urls import path
from . import views

app_name = 'klinik'

urlpatterns = [
    path('', views.anasayfa, name='anasayfa'),
    path('hastalar/', views.hasta_listesi, name='hasta_listesi'),
    path('hasta/<int:pk>/', views.hasta_detay, name='hasta_detay'),
    path('randevular/', views.randevu_listesi, name='randevu_listesi'),
    path('doktorlar/', views.doktor_listesi, name='doktor_listesi'),
]