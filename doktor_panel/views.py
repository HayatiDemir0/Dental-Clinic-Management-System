from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from datetime import timedelta
from klinik.models import Doktor, Randevu, Hasta, Tedavi, CalismaGunu, TedaviNotu
import re


# -------------------- YARDIMCI FONKSİYONLAR --------------------
def validate_password(password):
    """Şifre doğrulama fonksiyonu"""
    if len(password) < 8:
        return False, 'Şifre en az 8 karakter olmalıdır!'
    if not any(char.isdigit() for char in password):
        return False, 'Şifre en az bir rakam içermelidir!'
    if not any(char.isalpha() for char in password):
        return False, 'Şifre en az bir harf içermelidir!'
    return True, ''


def validate_phone(phone):
    """Telefon numarası doğrulama"""
    phone_pattern = re.compile(r'^[\d\s\-\+\(\)]+$')
    if not phone_pattern.match(phone):
        return False
    digits = re.sub(r'\D', '', phone)
    return len(digits) >= 10


# -------------------- DOKTOR KAYIT --------------------
def doktor_kayit(request):
    """Doktor kayıt sayfası"""
    # Eğer kullanıcı zaten giriş yapmışsa ve doktor ise dashboard'a yönlendir
    if request.user.is_authenticated:
        try:
            doktor = Doktor.objects.get(user=request.user)
            return redirect('doktor_panel:dashboard')
        except Doktor.DoesNotExist:
            pass
    
    if request.method == 'POST':
        # Form verilerini al ve temizle
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        ad = request.POST.get('ad', '').strip()
        soyad = request.POST.get('soyad', '').strip()
        uzmanlik = request.POST.get('uzmanlik', '').strip()
        telefon = request.POST.get('telefon', '').strip()
        diploma_no = request.POST.get('diploma_no', '').strip()
        
        # Boş alan kontrolü
        if not all([username, email, password, password2, ad, soyad, uzmanlik, telefon, diploma_no]):
            messages.error(request, 'Lütfen tüm alanları doldurunuz!')
            return redirect('doktor_panel:kayit')
        
        # Şifre kontrolü
        if password != password2:
            messages.error(request, 'Şifreler eşleşmiyor!')
            return redirect('doktor_panel:kayit')
        
        # Şifre güvenlik kontrolü
        is_valid, error_msg = validate_password(password)
        if not is_valid:
            messages.error(request, error_msg)
            return redirect('doktor_panel:kayit')
        
        # Email format kontrolü
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, 'Geçerli bir e-posta adresi giriniz!')
            return redirect('doktor_panel:kayit')
        
        # Telefon format kontrolü
        if not validate_phone(telefon):
            messages.error(request, 'Geçerli bir telefon numarası giriniz!')
            return redirect('doktor_panel:kayit')
        
        # Kullanıcı adı kontrolü
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Bu kullanıcı adı zaten kullanılıyor!')
            return redirect('doktor_panel:kayit')
        
        # Email kontrolü
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Bu e-posta adresi zaten kullanılıyor!')
            return redirect('doktor_panel:kayit')
        
        # Diploma no kontrolü
        if Doktor.objects.filter(diploma_no=diploma_no).exists():
            messages.error(request, 'Bu diploma numarası zaten kayıtlı!')
            return redirect('doktor_panel:kayit')
        
        # Transaction ile veritabanı işlemleri
        try:
            with transaction.atomic():
                # Kullanıcı oluştur
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=ad,
                    last_name=soyad
                )
                
                # Doktor profili oluştur
                doktor = Doktor.objects.create(
                    user=user,
                    ad=ad,
                    soyad=soyad,
                    uzmanlik=uzmanlik,
                    telefon=telefon,
                    email=email,
                    diploma_no=diploma_no,
                    aktif=False  # Admin onayı için pasif başlat
                )
                
                messages.success(
                    request, 
                    f'Kaydınız başarıyla oluşturuldu Dr. {ad} {soyad}! '
                    'Admin onayından sonra giriş yapabileceksiniz.'
                )
                return redirect('doktor_panel:giris')
            
        except Exception as e:
            messages.error(request, f'Kayıt sırasında bir hata oluştu. Lütfen tekrar deneyiniz.')
            return redirect('doktor_panel:kayit')
    
    return render(request, 'doktor_panel/kayit.html')


# -------------------- DOKTOR GİRİŞ --------------------
def doktor_giris(request):
    """Doktor giriş sayfası"""
    if request.user.is_authenticated:
        return redirect('doktor_panel:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Boş alan kontrolü
        if not username or not password:
            messages.error(request, 'Kullanıcı adı ve şifre giriniz!')
            return redirect('doktor_panel:giris')

        # Kullanıcı doğrulama
        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, 'Kullanıcı adı veya şifre hatalı!')
            return redirect('doktor_panel:giris')

        # Doktor kontrolü
        try:
            doktor = Doktor.objects.get(user=user)
        except Doktor.DoesNotExist:
            messages.error(request, 'Bu hesap bir doktor hesabı değil!')
            return redirect('doktor_panel:giris')

        # Aktiflik kontrolü
        if not doktor.aktif:
            messages.warning(
                request, 
                'Hesabınız henüz aktif değil. Admin onayı bekleniyor.'
            )
            return redirect('doktor_panel:giris')

        # Giriş yap
        login(request, user)
        messages.success(request, f'Hoş geldiniz Dr. {doktor.ad} {doktor.soyad}!')
        return redirect('doktor_panel:dashboard')

    return render(request, 'doktor_panel/giris.html')


# -------------------- DASHBOARD --------------------
@login_required(login_url='/doktor/')
def dashboard(request):
    """Doktor dashboard sayfası"""
    try:
        doktor = Doktor.objects.get(user=request.user)
    except Doktor.DoesNotExist:
        messages.error(
            request, 
            'Doktor profili bulunamadı! Lütfen yönetici ile iletişime geçiniz.'
        )
        logout(request)
        return redirect('doktor_panel:giris')
    
    # Aktiflik kontrolü
    if not doktor.aktif:
        messages.warning(
            request, 
            'Hesabınız henüz aktif değil. Admin onayı bekleniyor.'
        )
        logout(request)
        return redirect('doktor_panel:giris')
    
    bugun = timezone.now().date()

    # Bugünün randevuları
    bugunun_randevulari = Randevu.objects.filter(
        doktor=doktor,
        tarih=bugun
    ).select_related('hasta').order_by('saat')

    # İstatistikler
    bekleyen_randevular = Randevu.objects.filter(
        doktor=doktor,
        durum='bekliyor',
        tarih__gte=bugun
    ).count()

    bu_ay_randevular = Randevu.objects.filter(
        doktor=doktor,
        tarih__year=bugun.year,
        tarih__month=bugun.month
    ).count()

    bugun_gelen = Randevu.objects.filter(
        doktor=doktor,
        tarih=bugun,
        katilim_durumu='geldi'
    ).count()

    # Yaklaşan randevular (gelecek 7 gün)
    yaklasan_randevular = Randevu.objects.filter(
        doktor=doktor,
        tarih__range=[bugun + timedelta(days=1), bugun + timedelta(days=7)],
        durum__in=['bekliyor', 'onaylandi']
    ).select_related('hasta').order_by('tarih', 'saat')[:5]

    context = {
        'doktor': doktor,
        'bugunun_randevulari': bugunun_randevulari,
        'bekleyen_randevular': bekleyen_randevular,
        'bu_ay_randevular': bu_ay_randevular,
        'bugun_gelen': bugun_gelen,
        'yaklasan_randevular': yaklasan_randevular,
    }

    return render(request, 'doktor_panel/dashboard.html', context)


# -------------------- RANDEVULARIM --------------------
@login_required(login_url='/doktor/')
def randevularim(request):
    """Doktorun tüm randevuları"""
    doktor = get_object_or_404(Doktor, user=request.user)

    # Filtreleme parametreleri
    tarih = request.GET.get('tarih', '').strip()
    durum = request.GET.get('durum', '').strip()
    katilim = request.GET.get('katilim', '').strip()
    
    # Temel sorgu
    randevular = Randevu.objects.filter(
        doktor=doktor
    ).select_related('hasta').order_by('-tarih', '-saat')
    
    # Filtreleme uygula
    if tarih:
        try:
            randevular = randevular.filter(tarih=tarih)
        except ValidationError:
            messages.warning(request, 'Geçersiz tarih formatı!')
    
    if durum:
        randevular = randevular.filter(durum=durum)
    
    if katilim:
        randevular = randevular.filter(katilim_durumu=katilim)

    context = {
        'doktor': doktor,
        'randevular': randevular,
        'tarih': tarih,
        'durum': durum,
        'katilim': katilim,
    }

    return render(request, 'doktor_panel/randevularim.html', context)


# -------------------- RANDEVU DETAY --------------------
@login_required(login_url='/doktor/')
def randevu_detay(request, pk):
    """Randevu detay sayfası"""
    doktor = get_object_or_404(Doktor, user=request.user)
    randevu = get_object_or_404(Randevu, pk=pk, doktor=doktor)

    # Tedavi notları
    tedavi_notlari = TedaviNotu.objects.filter(
        randevu=randevu
    ).order_by('-olusturma_tarihi')

    # Hastanın önceki randevuları
    onceki_randevular = Randevu.objects.filter(
        hasta=randevu.hasta,
        doktor=doktor
    ).exclude(pk=pk).order_by('-tarih', '-saat')[:5]

    context = {
        'doktor': doktor,
        'randevu': randevu,
        'tedavi_notlari': tedavi_notlari,
        'onceki_randevular': onceki_randevular,
    }

    return render(request, 'doktor_panel/randevu_detay.html', context)


# -------------------- RANDEVU DURUM GÜNCELLEMESİ --------------------
@login_required(login_url='/doktor/')
def randevu_durum_guncelle(request, pk):
    """Randevu durumu güncelleme"""
    doktor = get_object_or_404(Doktor, user=request.user)
    randevu = get_object_or_404(Randevu, pk=pk, doktor=doktor)

    if request.method == 'POST':
        durum = request.POST.get('durum', '').strip()
        katilim_durumu = request.POST.get('katilim_durumu', '').strip()
        
        # En az bir güncelleme olmalı
        if not durum and not katilim_durumu:
            messages.warning(request, 'Güncellenecek bir durum seçiniz!')
            return redirect('doktor_panel:randevu_detay', pk=pk)
        
        try:
            with transaction.atomic():
                if durum:
                    randevu.durum = durum
                if katilim_durumu:
                    randevu.katilim_durumu = katilim_durumu
                
                randevu.save()
                messages.success(request, 'Randevu durumu başarıyla güncellendi!')
        except Exception as e:
            messages.error(request, 'Güncelleme sırasında bir hata oluştu!')

    return redirect('doktor_panel:randevu_detay', pk=pk)


# -------------------- TEDAVİ NOTU EKLEME --------------------
@login_required(login_url='/doktor/')
def tedavi_notu_ekle(request, pk):
    """Randevuya tedavi notu ekleme"""
    doktor = get_object_or_404(Doktor, user=request.user)
    randevu = get_object_or_404(Randevu, pk=pk, doktor=doktor)

    if request.method == 'POST':
        islem = request.POST.get('islem', '').strip()
        dis_no = request.POST.get('dis_no', '').strip()
        notlar = request.POST.get('notlar', '').strip()
        
        # Boş alan kontrolü
        if not islem or not notlar:
            messages.warning(request, 'İşlem ve notlar alanları zorunludur!')
            return redirect('doktor_panel:randevu_detay', pk=pk)
        
        try:
            TedaviNotu.objects.create(
                randevu=randevu,
                doktor=doktor,
                islem=islem,
                dis_no=dis_no if dis_no else None,
                notlar=notlar
            )
            messages.success(request, 'Tedavi notu başarıyla eklendi!')
        except Exception as e:
            messages.error(request, 'Tedavi notu eklenirken bir hata oluştu!')

    return redirect('doktor_panel:randevu_detay', pk=pk)


# -------------------- HASTA GEÇMİŞİ --------------------
@login_required(login_url='/doktor/')
def hasta_gecmisi(request, pk):
    """Hastanın tedavi geçmişi"""
    doktor = get_object_or_404(Doktor, user=request.user)
    hasta = get_object_or_404(Hasta, pk=pk)

    # Hastanın randevuları
    randevular = Randevu.objects.filter(
        doktor=doktor,
        hasta=hasta
    ).order_by('-tarih', '-saat')

    # Tedaviler
    tedaviler = Tedavi.objects.filter(
        doktor=doktor,
        hasta=hasta
    ).order_by('-tarih')
    
    # Tedavi notları
    tedavi_notlari = TedaviNotu.objects.filter(
        randevu__hasta=hasta,
        doktor=doktor
    ).select_related('randevu').order_by('-olusturma_tarihi')

    context = {
        'doktor': doktor,
        'hasta': hasta,
        'randevular': randevular,
        'tedaviler': tedaviler,
        'tedavi_notlari': tedavi_notlari,
    }

    return render(request, 'doktor_panel/hasta_gecmisi.html', context)


# -------------------- ÇALIŞMA SAATLERİ --------------------
@login_required(login_url='/doktor/')
def calisma_saatleri(request):
    """Doktor çalışma saatleri yönetimi"""
    doktor = get_object_or_404(Doktor, user=request.user)

    if request.method == 'POST':
        gun = request.POST.get('gun', '').strip()
        baslangic_saati = request.POST.get('baslangic_saati', '').strip()
        bitis_saati = request.POST.get('bitis_saati', '').strip()
        aktif = request.POST.get('aktif') == 'on'
        
        # Boş alan kontrolü
        if not gun or not baslangic_saati or not bitis_saati:
            messages.warning(request, 'Lütfen tüm alanları doldurunuz!')
            return redirect('doktor_panel:calisma_saatleri')
        
        # Saat kontrolü
        if baslangic_saati >= bitis_saati:
            messages.error(request, 'Bitiş saati başlangıç saatinden sonra olmalıdır!')
            return redirect('doktor_panel:calisma_saatleri')
        
        try:
            CalismaGunu.objects.update_or_create(
                doktor=doktor,
                gun=gun,
                defaults={
                    'baslangic_saati': baslangic_saati,
                    'bitis_saati': bitis_saati,
                    'aktif': aktif
                }
            )
            messages.success(request, 'Çalışma saatleri başarıyla güncellendi!')
        except Exception as e:
            messages.error(request, 'Güncelleme sırasında bir hata oluştu!')
        
        return redirect('doktor_panel:calisma_saatleri')

    # Çalışma günleri listesi
    calisma_gunleri = CalismaGunu.objects.filter(
        doktor=doktor
    ).order_by('gun')

    context = {
        'doktor': doktor,
        'calisma_gunleri': calisma_gunleri,
    }

    return render(request, 'doktor_panel/calisma_saatleri.html', context)


# -------------------- DOKTOR DETAY (Public) --------------------
def doktor_detay(request, pk):
    """Doktor detay sayfası - eğitim ve sertifikalar (public)"""
    doktor = get_object_or_404(Doktor, pk=pk, aktif=True)
    
    # Eğitimler
    egitimler = doktor.egitimler.all().order_by('-bitis_yili')
    
    # Sertifikalar
    sertifikalar = doktor.sertifikalar.all().order_by('-tarih')
    
    # Kongreler (son 10)
    kongreler = doktor.kongreler.all().order_by('-tarih')[:10]
    
    context = {
        'doktor': doktor,
        'egitimler': egitimler,
        'sertifikalar': sertifikalar,
        'kongreler': kongreler,
    }
    
    return render(request, 'musteri/doktor_detay.html', context)


# -------------------- ÇIKIŞ --------------------
@login_required(login_url='/doktor/')
def doktor_cikis(request):
    """Doktor çıkış işlemi"""
    logout(request)
    messages.success(request, 'Başarıyla çıkış yaptınız.')
    return redirect('doktor_panel:giris')