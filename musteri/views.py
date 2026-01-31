from django.shortcuts import render, redirect
from django.contrib import messages
from klinik.models import Doktor, Randevu, Hasta
from datetime import datetime, timedelta
from django.utils import timezone
from klinik.models import Doktor
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
import requests


def musteri_anasayfa(request):
    """Müşteri ana sayfa"""
    aktif_doktorlar = Doktor.objects.filter(aktif=True).count()
    
    context = {
        'aktif_doktorlar': aktif_doktorlar,
    }
    return render(request, 'musteri/anasayfa.html', context)


def hakkimizda(request):
    """Hakkımızda sayfası"""
    return render(request, 'musteri/hakkimizda.html')


def doktorlarimiz(request):
    """Doktorlarımız sayfası"""
    doktorlar = Doktor.objects.filter(aktif=True)
    
    context = {
        'doktorlar': doktorlar,
    }
    return render(request, 'musteri/doktorlarimiz.html', context)


def randevu_al(request):
    """Randevu alma formu"""
    doktorlar = Doktor.objects.filter(aktif=True)
    
    if request.method == 'POST':
        # Form verilerini al
        ad = request.POST.get('ad')
        soyad = request.POST.get('soyad')
        tc_no = request.POST.get('tc_no')
        telefon = request.POST.get('telefon')
        email = request.POST.get('email')
        dogum_tarihi = request.POST.get('dogum_tarihi')
        cinsiyet = request.POST.get('cinsiyet')
        adres = request.POST.get('adres')
        doktor_id = request.POST.get('doktor')
        tarih = request.POST.get('tarih')
        saat = request.POST.get('saat')
        sikayet = request.POST.get('sikayet')
        
        try:
            # Hasta var mı kontrol et, yoksa oluştur
            hasta, created = Hasta.objects.get_or_create(
                tc_no=tc_no,
                defaults={
                    'ad': ad, 'soyad': soyad, 'telefon': telefon,
                    'email': email, 'dogum_tarihi': dogum_tarihi,
                    'cinsiyet': cinsiyet, 'adres': adres,
                }
            )
            
            if not created:
                hasta.ad, hasta.soyad, hasta.telefon = ad, soyad, telefon
                hasta.email, hasta.dogum_tarihi = email, dogum_tarihi
                hasta.cinsiyet, hasta.adres = cinsiyet, adres
                hasta.save()
            
            doktor = Doktor.objects.get(id=doktor_id)
            
            # Randevu oluştur
            randevu = Randevu.objects.create(
                hasta=hasta, doktor=doktor, tarih=tarih,
                saat=saat, durum='bekliyor', sikayet=sikayet
            )

            # --- BİLDİRİM ENTEGRASYONU BAŞLANGICI ---

            # 1. OTOMATİK E-POSTA GÖNDERİMİ
            try:
                konu = f"Randevu Onayı - {ad} {soyad}"
                mesaj_metni = f"""
                Sayın {ad} {soyad},
                
                Diş kliniğimizden randevunuz başarıyla alınmıştır.
                
                Randevu Bilgileri:
                Doktor: Dr. {doktor.ad} {doktor.soyad}
                Tarih: {tarih}
                Saat: {saat}
                
                Lütfen randevu saatinden 10 dakika önce klinikte olunuz.
                İptal etmek isterseniz web sitemiz üzerinden TC numaranız ile işlem yapabilirsiniz.
                """
                send_mail(
                    konu,
                    mesaj_metni,
                    settings.EMAIL_HOST_USER, # settings.py'da tanımladığın senin mailin
                    [email], # Formu dolduran hastanın maili
                    fail_silently=True,
                )
            except:
                pass # Mail gitmezse kullanıcıya hata verme, randevu tamam kalsın

            # 2. SMS GÖNDERİMİ (MANTIK OLARAK)
            # Eğer bir SMS API'n varsa requests ile buraya bağlarsın. 
            # Şu an sadece terminale simülasyon yapıyoruz:
            print(f"SMS GÖNDERİLDİ -> Alıcı: {telefon} Mesaj: Randevunuz onaylandı: {tarih} {saat}")

            # --- BİLDİRİM ENTEGRASYONU BİTİŞİ ---
            
            messages.success(request, f'Randevunuz başarıyla oluşturuldu ve {email} adresine onay maili gönderildi!')
            return redirect('musteri:randevu_al')
            
        except Exception as e:
            messages.error(request, f'Randevu oluşturulurken bir hata oluştu: {str(e)}')
    
    context = {'doktorlar': doktorlar}
    return render(request, 'musteri/randevu_al.html', context)


def iletisim(request):
    """İletişim sayfası"""
    if request.method == 'POST':
        ad = request.POST.get('ad')
        email = request.POST.get('email')
        konu = request.POST.get('konu')
        mesaj = request.POST.get('mesaj')
        
        # Burada mesajı veritabanına kaydedebilir veya email gönderebilirsiniz
        messages.success(request, 'Mesajınız başarıyla gönderildi. En kısa sürede size dönüş yapacağız.')
        return redirect('musteri:iletisim')
    
    return render(request, 'musteri/iletisim.html')

def doktor_detay(request, pk):
    """Doktor detay sayfası - eğitim ve sertifikalar"""
    doktor = get_object_or_404(Doktor, pk=pk, aktif=True)
    
    # Eğitimler
    egitimler = doktor.egitimler.all().order_by('-bitis_yili')
    
    # Sertifikalar
    sertifikalar = doktor.sertifikalar.all().order_by('-tarih')
    
    # Kongreler
    kongreler = doktor.kongreler.all().order_by('-tarih')[:10]
    
    context = {
        'doktor': doktor,
        'egitimler': egitimler,
        'sertifikalar': sertifikalar,
        'kongreler': kongreler,
    }
    
    return render(request, 'musteri/doktor_detay.html', context)

def randevularim(request):
    """Müşterinin TC ile randevularını sorguladığı sayfa"""
    randevular = None
    tc_no = request.GET.get('tc_no')
    
    if tc_no:
        # TC No'ya göre randevuları buluyoruz
        randevular = Randevu.objects.filter(hasta__tc_no=tc_no).order_by('-tarih')
        if not randevular:
            messages.warning(request, "Bu TC numarasına ait bir kayıt bulunamadı.")
            
    return render(request, 'musteri/randevularım.html', {
        'randevular': randevular, 
        'tc_no': tc_no
    })

def randevu_iptal(request, pk):
    """Randevuyu iptal etme işlemi"""
    randevu = get_object_or_404(Randevu, pk=pk)
    randevu.durum = 'iptal'
    randevu.save()
    
    messages.success(request, 'Randevunuz başarıyla iptal edildi.')
    
    # redirect yaparken parametreyi bu şekilde göndermek daha sağlıklıdır:
    url = reverse('musteri:randevularim')
    return redirect(f"{url}?tc_no={randevu.hasta.tc_no}")