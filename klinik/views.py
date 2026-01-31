from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Hasta, Doktor, Randevu, Tedavi, Odeme


def anasayfa(request):
    """Dashboard - Ana sayfa"""
    
    # İstatistikler
    toplam_hasta = Hasta.objects.count()
    toplam_doktor = Doktor.objects.filter(aktif=True).count()
    
    # Bu ayki randevular
    bugun = timezone.now().date()
    bu_ay_baslangic = bugun.replace(day=1)
    bu_ay_randevu = Randevu.objects.filter(tarih__gte=bu_ay_baslangic).count()
    
    # Bugünkü randevular
    bugunun_randevulari = Randevu.objects.filter(tarih=bugun).select_related('hasta', 'doktor').order_by('saat')
    
    # Bekleyen randevular
    bekleyen_randevular = Randevu.objects.filter(durum='bekliyor', tarih__gte=bugun).count()
    
    # Bu ayki gelir
    bu_ay_gelir = Odeme.objects.filter(tarih__gte=bu_ay_baslangic).aggregate(toplam=Sum('tutar'))['toplam'] or 0
    
    # Son eklenen hastalar
    son_hastalar = Hasta.objects.all()[:5]
    
    context = {
        'toplam_hasta': toplam_hasta,
        'toplam_doktor': toplam_doktor,
        'bu_ay_randevu': bu_ay_randevu,
        'bekleyen_randevular': bekleyen_randevular,
        'bu_ay_gelir': bu_ay_gelir,
        'bugunun_randevulari': bugunun_randevulari,
        'son_hastalar': son_hastalar,
    }
    
    return render(request, 'klinik/anasayfa.html', context)


def hasta_listesi(request):
    """Hasta listesi sayfası"""
    
    # Arama
    sorgu = request.GET.get('q', '')
    hastalar = Hasta.objects.all()
    
    if sorgu:
        hastalar = hastalar.filter(
            Q(ad__icontains=sorgu) |
            Q(soyad__icontains=sorgu) |
            Q(tc_no__icontains=sorgu) |
            Q(telefon__icontains=sorgu)
        )
    
    context = {
        'hastalar': hastalar,
        'sorgu': sorgu,
    }
    
    return render(request, 'klinik/hasta_listesi.html', context)


def hasta_detay(request, pk):
    """Hasta detay sayfası"""
    
    hasta = get_object_or_404(Hasta, pk=pk)
    randevular = Randevu.objects.filter(hasta=hasta).select_related('doktor').order_by('-tarih', '-saat')
    tedaviler = Tedavi.objects.filter(hasta=hasta).select_related('doktor').order_by('-tarih')
    
    # Toplam borç hesaplama
    toplam_borc = sum([tedavi.kalan_borc for tedavi in tedaviler])
    
    context = {
        'hasta': hasta,
        'randevular': randevular,
        'tedaviler': tedaviler,
        'toplam_borc': toplam_borc,
    }
    
    return render(request, 'klinik/hasta_detay.html', context)


def randevu_listesi(request):
    """Randevu listesi sayfası"""
    
    # Tarih filtresi
    tarih = request.GET.get('tarih', '')
    durum = request.GET.get('durum', '')
    
    randevular = Randevu.objects.select_related('hasta', 'doktor').order_by('-tarih', '-saat')
    
    if tarih:
        randevular = randevular.filter(tarih=tarih)
    
    if durum:
        randevular = randevular.filter(durum=durum)
    
    context = {
        'randevular': randevular,
        'tarih': tarih,
        'durum': durum,
    }
    
    return render(request, 'klinik/randevu_listesi.html', context)


def doktor_listesi(request):
    doktorlar = Doktor.objects.filter(aktif=True)
    return render(request, "klinik/doktor_listesi.html", {
        "doktorlar": doktorlar
    })


def randevu_listesi(request):
    randevular = Randevu.objects.select_related(
        "hasta", "doktor"
    ).order_by("-tarih", "-saat")
    return render(request, "klinik/randevu_listesi.html", {
        "randevular": randevular
    })



from django.shortcuts import render
from .models import Randevu


def randevu_listesi(request):
    randevular = Randevu.objects.select_related("hasta", "doktor").order_by("-tarih", "-saat")
    return render(request, "klinik/randevu_listesi.html", {
        "randevular": randevular
    })

