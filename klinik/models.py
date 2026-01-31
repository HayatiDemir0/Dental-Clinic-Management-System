from django.db import models
from django.contrib.auth.models import User

class Hasta(models.Model):
    CINSIYET_CHOICES = [
        ('E', 'Erkek'),
        ('K', 'Kadın'),
    ]
    class Meta:
        verbose_name = "Hasta"
        verbose_name_plural = "Hastalar"
        ordering = ['-kayit_tarihi']
    
    ad = models.CharField(max_length=100, verbose_name="Ad")
    soyad = models.CharField(max_length=100, verbose_name="Soyad")
    tc_no = models.CharField(max_length=11, unique=True, verbose_name="TC Kimlik No")
    dogum_tarihi = models.DateField(verbose_name="Doğum Tarihi")
    cinsiyet = models.CharField(max_length=1, choices=CINSIYET_CHOICES, verbose_name="Cinsiyet")
    telefon = models.CharField(max_length=15, verbose_name="Telefon")
    email = models.EmailField(blank=True, null=True, verbose_name="E-posta")
    adres = models.TextField(verbose_name="Adres")
    kayit_tarihi = models.DateTimeField(auto_now_add=True, verbose_name="Kayıt Tarihi")
    
    class Meta:
        verbose_name = "Hasta"
        verbose_name_plural = "Hastalar"
        ordering = ['-kayit_tarihi']
    
    def __str__(self):
        return f"{self.ad} {self.soyad}"

class Doktor(models.Model):
    UZMANLIK_CHOICES = [
        ('genel', 'Genel Diş Hekimi'),
        ('ortodonti', 'Ortodonti'),
        ('pedodonti', 'Pedodonti (Çocuk Diş Hekimliği)'),
        ('endodonti', 'Endodonti (Kanal Tedavisi)'),
        ('periodontoloji', 'Periodontoloji (Diş Eti)'),
        ('protez', 'Protez'),
        ('cerrahi', 'Ağız, Diş ve Çene Cerrahisi'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Kullanıcı Hesabı")  # Bunu ekle
    ad = models.CharField(max_length=100, verbose_name="Ad")
    soyad = models.CharField(max_length=100, verbose_name="Soyad")
    uzmanlik = models.CharField(max_length=50, choices=UZMANLIK_CHOICES, verbose_name="Uzmanlık")
    telefon = models.CharField(max_length=15, verbose_name="Telefon")
    email = models.EmailField(verbose_name="E-posta")
    diploma_no = models.CharField(max_length=50, unique=True, verbose_name="Diploma No")
    aktif = models.BooleanField(default=True, verbose_name="Aktif")
    
    class Meta:
        verbose_name = "Doktor"
        verbose_name_plural = "Doktorlar"
        ordering = ['ad', 'soyad']
    
    def __str__(self):
        return f"Dr. {self.ad} {self.soyad} - {self.get_uzmanlik_display()}"


class Randevu(models.Model):
    DURUM_CHOICES = [
        ('bekliyor', 'Bekliyor'),
        ('onaylandi', 'Onaylandı'),
        ('tamamlandi', 'Tamamlandı'),
        ('iptal', 'İptal Edildi'),
    ]
    
    KATILIM_DURUMU = [
        ('beklemede', 'Beklemede'),
        ('geldi', 'Geldi'),
        ('gelmedi', 'Gelmedi'),
    ]
    
    hasta = models.ForeignKey(Hasta, on_delete=models.CASCADE, verbose_name="Hasta")
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, verbose_name="Doktor")
    tarih = models.DateField(verbose_name="Tarih")
    saat = models.TimeField(verbose_name="Saat")
    durum = models.CharField(max_length=20, choices=DURUM_CHOICES, default='bekliyor', verbose_name="Durum")
    katilim_durumu = models.CharField(max_length=20, choices=KATILIM_DURUMU, default='beklemede', verbose_name="Katılım Durumu")  # Bunu ekle
    sikayet = models.TextField(blank=True, null=True, verbose_name="Şikayet/Not")
    olusturma_tarihi = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturma Tarihi")
    
    # ... geri kalan kod aynı ...
    
    class Meta:
        verbose_name = "Randevu"
        verbose_name_plural = "Randevular"
        ordering = ['-tarih', '-saat']
        unique_together = ['doktor', 'tarih', 'saat']  # Aynı doktor aynı saatte iki randevu alamaz
    
    def __str__(self):
        return f"{self.hasta} - {self.doktor} ({self.tarih} {self.saat})"


class Tedavi(models.Model):
    hasta = models.ForeignKey(Hasta, on_delete=models.CASCADE, verbose_name="Hasta")
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, verbose_name="Doktor")
    randevu = models.ForeignKey(Randevu, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Randevu")
    tarih = models.DateField(verbose_name="Tedavi Tarihi")
    tedavi_adi = models.CharField(max_length=200, verbose_name="Tedavi Adı")
    dis_no = models.CharField(max_length=10, blank=True, null=True, verbose_name="Diş Numarası")
    aciklama = models.TextField(verbose_name="Açıklama")
    ucret = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ücret")
    odenen = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Ödenen")
    
    class Meta:
        verbose_name = "Tedavi"
        verbose_name_plural = "Tedaviler"
        ordering = ['-tarih']
    
    def __str__(self):
        return f"{self.hasta} - {self.tedavi_adi} ({self.tarih})"
    
    @property
    def kalan_borc(self):
        return self.ucret - self.odenen
    
class Odeme(models.Model):
    ODEME_TIPI = [
        ('nakit', 'Nakit'),
        ('kredi_karti', 'Kredi Kartı'),
        ('banka', 'Banka Transferi'),
    ]
    
    tedavi = models.ForeignKey(Tedavi, on_delete=models.CASCADE, related_name='odemeler', verbose_name="Tedavi")
    tarih = models.DateTimeField(auto_now_add=True, verbose_name="Ödeme Tarihi")
    tutar = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Tutar")
    odeme_tipi = models.CharField(max_length=20, choices=ODEME_TIPI, verbose_name="Ödeme Tipi")
    aciklama = models.TextField(blank=True, null=True, verbose_name="Açıklama")
    
    class Meta:
        verbose_name = "Ödeme"
        verbose_name_plural = "Ödemeler"
        ordering = ['-tarih']
    
    def __str__(self):
        return f"{self.tedavi.hasta} - {self.tutar} TL ({self.tarih.strftime('%d.%m.%Y')})"
    
class Egitim(models.Model):
    EGITIM_TURU = [
        ('lisans', 'Lisans'),
        ('yuksek_lisans', 'Yüksek Lisans'),
        ('doktora', 'Doktora'),
        ('uzmanlik', 'Uzmanlık'),
    ]
    
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, related_name='egitimler', verbose_name="Doktor")
    egitim_turu = models.CharField(max_length=20, choices=EGITIM_TURU, verbose_name="Eğitim Türü")
    universite = models.CharField(max_length=200, verbose_name="Üniversite")
    bolum = models.CharField(max_length=200, verbose_name="Bölüm")
    baslangic_yili = models.IntegerField(verbose_name="Başlangıç Yılı")
    bitis_yili = models.IntegerField(verbose_name="Bitiş Yılı")
    ortalama = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True, verbose_name="Not Ortalaması")
    aciklama = models.TextField(blank=True, null=True, verbose_name="Açıklama")
    
    class Meta:
        verbose_name = "Eğitim"
        verbose_name_plural = "Eğitimler"
        ordering = ['-bitis_yili']
    
    def __str__(self):
        return f"{self.doktor} - {self.get_egitim_turu_display()} ({self.universite})"


class Sertifika(models.Model):
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, related_name='sertifikalar', verbose_name="Doktor")
    sertifika_adi = models.CharField(max_length=200, verbose_name="Sertifika Adı")
    kurum = models.CharField(max_length=200, verbose_name="Veren Kurum")
    tarih = models.DateField(verbose_name="Alınma Tarihi")
    sertifika_no = models.CharField(max_length=100, blank=True, null=True, verbose_name="Sertifika No")
    aciklama = models.TextField(blank=True, null=True, verbose_name="Açıklama")
    belge = models.FileField(upload_to='sertifikalar/', blank=True, null=True, verbose_name="Belge Dosyası")
    
    class Meta:
        verbose_name = "Sertifika"
        verbose_name_plural = "Sertifikalar"
        ordering = ['-tarih']
    
    def __str__(self):
        return f"{self.doktor} - {self.sertifika_adi}"


class Kongre(models.Model):
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, related_name='kongreler', verbose_name="Doktor")
    kongre_adi = models.CharField(max_length=200, verbose_name="Kongre/Seminer Adı")
    yer = models.CharField(max_length=200, verbose_name="Yer")
    tarih = models.DateField(verbose_name="Tarih")
    katilim_turu = models.CharField(max_length=100, blank=True, null=True, verbose_name="Katılım Türü")
    aciklama = models.TextField(blank=True, null=True, verbose_name="Açıklama")
    
    class Meta:
        verbose_name = "Kongre/Seminer"
        verbose_name_plural = "Kongreler/Seminerler"
        ordering = ['-tarih']
    
    def __str__(self):
        return f"{self.doktor} - {self.kongre_adi}"
    
class CalismaGunu(models.Model):
    GUNLER = [
        (0, 'Pazartesi'),
        (1, 'Salı'),
        (2, 'Çarşamba'),
        (3, 'Perşembe'),
        (4, 'Cuma'),
        (5, 'Cumartesi'),
        (6, 'Pazar'),
    ]
    
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, related_name='calisma_gunleri', verbose_name="Doktor")
    gun = models.IntegerField(choices=GUNLER, verbose_name="Gün")
    baslangic_saati = models.TimeField(verbose_name="Başlangıç Saati")
    bitis_saati = models.TimeField(verbose_name="Bitiş Saati")
    aktif = models.BooleanField(default=True, verbose_name="Aktif")
    
    class Meta:
        verbose_name = "Çalışma Günü"
        verbose_name_plural = "Çalışma Günleri"
        unique_together = ['doktor', 'gun']
        ordering = ['gun']
    
    def __str__(self):
        return f"{self.doktor} - {self.get_gun_display()} ({self.baslangic_saati} - {self.bitis_saati})"


class TedaviNotu(models.Model):
    randevu = models.ForeignKey(Randevu, on_delete=models.CASCADE, related_name='tedavi_notlari', verbose_name="Randevu")
    doktor = models.ForeignKey(Doktor, on_delete=models.CASCADE, verbose_name="Doktor")
    islem = models.CharField(max_length=200, verbose_name="İşlem (Dolgu, Kanal vb.)")
    dis_no = models.CharField(max_length=10, blank=True, null=True, verbose_name="Diş No")
    notlar = models.TextField(verbose_name="Tedavi Notları")
    olusturma_tarihi = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturma Tarihi")
    
    class Meta:
        verbose_name = "Tedavi Notu"
        verbose_name_plural = "Tedavi Notları"
        ordering = ['-olusturma_tarihi']
    
    def __str__(self):
        return f"{self.randevu.hasta} - {self.islem} ({self.olusturma_tarihi.strftime('%d.%m.%Y')})"