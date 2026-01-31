from django.urls import path
from . import views

app_name = 'doktor_panel'

urlpatterns = [
    path('', views.doktor_giris, name='giris'),
    path('kayit/', views.doktor_kayit, name='kayit'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('randevularim/', views.randevularim, name='randevularim'),
    path('randevu/<int:pk>/', views.randevu_detay, name='randevu_detay'),
    path('randevu/<int:pk>/durum/', views.randevu_durum_guncelle, name='randevu_durum_guncelle'),
    path('randevu/<int:pk>/not/', views.tedavi_notu_ekle, name='tedavi_notu_ekle'),
    path('hasta/<int:pk>/', views.hasta_gecmisi, name='hasta_gecmisi'),
    path('calisma-saatleri/', views.calisma_saatleri, name='calisma_saatleri'),
    path('cikis/', views.doktor_cikis, name='cikis'),
]