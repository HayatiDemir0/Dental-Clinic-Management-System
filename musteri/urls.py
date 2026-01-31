from django.urls import path
from . import views

app_name = 'musteri'

urlpatterns = [
    path('', views.musteri_anasayfa, name='anasayfa'),
    path('hakkimizda/', views.hakkimizda, name='hakkimizda'),
    path('doktorlarimiz/', views.doktorlarimiz, name='doktorlarimiz'),
    path('doktor/<int:pk>/', views.doktor_detay, name='doktor_detay'),
    path('randevu-al/', views.randevu_al, name='randevu_al'),
    path('iletisim/', views.iletisim, name='iletisim'),
    path('randevularim/', views.randevularim, name='randevularim'),
    path('randevu-iptal/<int:pk>/', views.randevu_iptal, name='randevu_iptal'),
]