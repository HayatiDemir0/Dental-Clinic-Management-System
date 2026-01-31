"""
URL configuration for dishekimi project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Admin panel başlığını özelleştir
admin.site.site_header = "Diş Hekimi Yönetim Paneli"
admin.site.site_title = "Diş Kliniği"
admin.site.index_title = "Yönetim Paneline Hoş Geldiniz"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('yonetim/', include('klinik.urls')),
    path('doktor/', include('doktor_panel.urls')),  # Doktor paneli
    path('', include('musteri.urls')),
]

# Media files için URL pattern
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
