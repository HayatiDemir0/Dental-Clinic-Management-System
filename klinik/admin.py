from django.contrib import admin
from django.utils.html import format_html
from .models import Hasta, Doktor, Randevu, Tedavi, Odeme, Egitim, Sertifika, Kongre
from .models import Hasta, Doktor, Randevu, Tedavi, Odeme, Egitim, Sertifika, Kongre, CalismaGunu, TedaviNotu
from .models import Hasta, Doktor, Randevu, Tedavi, Odeme, Egitim, Sertifika, Kongre, CalismaGunu, TedaviNotu

# Inline sınıflar - Hasta için
class RandevuInline(admin.TabularInline):
    model = Randevu
    extra = 0
    fields = ['doktor', 'tarih', 'saat', 'durum', 'sikayet']
    readonly_fields = ['olusturma_tarihi']


class TedaviInline(admin.TabularInline):
    model = Tedavi
    extra = 0
    fields = ['doktor', 'tarih', 'tedavi_adi', 'dis_no', 'ucret', 'odenen']


# Inline sınıflar - Tedavi için
class OdemeInline(admin.TabularInline):
    model = Odeme
    extra = 1
    fields = ['tutar', 'odeme_tipi', 'aciklama']
    readonly_fields = ['tarih']


# Inline sınıflar - Doktor için (Bunlar DoktorAdmin'den ÖNCE olmalı)
class EgitimInline(admin.TabularInline):
    model = Egitim
    extra = 1
    fields = ['egitim_turu', 'universite', 'bolum', 'baslangic_yili', 'bitis_yili', 'ortalama']


class SertifikaInline(admin.TabularInline):
    model = Sertifika
    extra = 1
    fields = ['sertifika_adi', 'kurum', 'tarih', 'sertifika_no']


class KongreInline(admin.TabularInline):
    model = Kongre
    extra = 1
    fields = ['kongre_adi', 'yer', 'tarih', 'katilim_turu']


# Admin Sınıfları
@admin.register(Hasta)
class HastaAdmin(admin.ModelAdmin):
    list_display = ['ad', 'soyad', 'tc_no', 'telefon', 'yas', 'cinsiyet', 'kayit_tarihi']
    list_filter = ['cinsiyet', 'kayit_tarihi']
    search_fields = ['ad', 'soyad', 'tc_no', 'telefon']
    date_hierarchy = 'kayit_tarihi'
    ordering = ['-kayit_tarihi']
    inlines = [RandevuInline, TedaviInline]
    
    fieldsets = (
        ('Kişisel Bilgiler', {
            'fields': ('ad', 'soyad', 'tc_no', 'dogum_tarihi', 'cinsiyet')
        }),
        ('İletişim Bilgileri', {
            'fields': ('telefon', 'email', 'adres')
        }),
    )
    
    def yas(self, obj):
        from datetime import date
        today = date.today()
        return today.year - obj.dogum_tarihi.year - ((today.month, today.day) < (obj.dogum_tarihi.month, obj.dogum_tarihi.day))
    yas.short_description = 'Yaş'


@admin.register(Doktor)
class DoktorAdmin(admin.ModelAdmin):
    list_display = ['tam_ad', 'uzmanlik', 'telefon', 'email', 'aktif_durum']
    list_filter = ['uzmanlik', 'aktif']
    search_fields = ['ad', 'soyad', 'diploma_no', 'telefon']
    inlines = [EgitimInline, SertifikaInline, KongreInline]  # Artık tanımlı oldukları için çalışacak
    
    fieldsets = (
        ('Kişisel Bilgiler', {
            'fields': ('ad', 'soyad', 'uzmanlik', 'diploma_no')
        }),
        ('İletişim Bilgileri', {
            'fields': ('telefon', 'email')
        }),
        ('Durum', {
            'fields': ('aktif',)
        }),
    )
    
    def tam_ad(self, obj):
        return f"Dr. {obj.ad} {obj.soyad}"
    tam_ad.short_description = 'Doktor'
    
    def aktif_durum(self, obj):
        if obj.aktif:
            return format_html('<span style="color: green;">●</span> Aktif')
        return format_html('<span style="color: red;">●</span> Pasif')
    aktif_durum.short_description = 'Durum'


@admin.register(Randevu)
class RandevuAdmin(admin.ModelAdmin):
    list_display = ['hasta', 'doktor', 'tarih', 'saat', 'durum_renkli', 'olusturma_tarihi']
    list_filter = ['durum', 'tarih', 'doktor']
    search_fields = ['hasta__ad', 'hasta__soyad', 'doktor__ad', 'doktor__soyad']
    date_hierarchy = 'tarih'
    autocomplete_fields = ['hasta', 'doktor']
    
    fieldsets = (
        ('Randevu Bilgileri', {
            'fields': ('hasta', 'doktor', 'tarih', 'saat')
        }),
        ('Durum ve Notlar', {
            'fields': ('durum', 'sikayet')
        }),
    )
    
    def durum_renkli(self, obj):
        renkler = {
            'bekliyor': 'orange',
            'onaylandi': 'blue',
            'tamamlandi': 'green',
            'iptal': 'red',
        }
        renk = renkler.get(obj.durum, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">●</span> {}',
            renk,
            obj.get_durum_display()
        )
    durum_renkli.short_description = 'Durum'


@admin.register(Tedavi)
class TedaviAdmin(admin.ModelAdmin):
    list_display = ['hasta', 'doktor', 'tedavi_adi', 'tarih', 'ucret_display', 'odenen_display', 'kalan_borc_display', 'odeme_durumu']
    list_filter = ['tarih', 'doktor']
    search_fields = ['hasta__ad', 'hasta__soyad', 'tedavi_adi', 'dis_no']
    date_hierarchy = 'tarih'
    autocomplete_fields = ['hasta', 'doktor', 'randevu']
    inlines = [OdemeInline]
    
    fieldsets = (
        ('Tedavi Bilgileri', {
            'fields': ('hasta', 'doktor', 'randevu', 'tarih')
        }),
        ('Tedavi Detayları', {
            'fields': ('tedavi_adi', 'dis_no', 'aciklama')
        }),
        ('Ücret Bilgileri', {
            'fields': ('ucret', 'odenen')
        }),
    )
    
    def ucret_display(self, obj):
        return f"{obj.ucret} ₺"
    ucret_display.short_description = 'Ücret'
    
    def odenen_display(self, obj):
        return f"{obj.odenen} ₺"
    odenen_display.short_description = 'Ödenen'
    
    def kalan_borc_display(self, obj):
        kalan = obj.kalan_borc
        if kalan > 0:
            return format_html('<span style="color: red; font-weight: bold;">{} ₺</span>', kalan)
        return format_html('<span style="color: green;">0 ₺</span>')
    kalan_borc_display.short_description = 'Kalan Borç'
    
    def odeme_durumu(self, obj):
        if obj.kalan_borc == 0:
            return format_html('<span style="color: green;">✓</span> Ödendi')
        elif obj.odenen > 0:
            return format_html('<span style="color: orange;">⚠</span> Kısmi')
        return format_html('<span style="color: red;">✗</span> Ödenmedi')
    odeme_durumu.short_description = 'Ödeme'


@admin.register(Odeme)
class OdemeAdmin(admin.ModelAdmin):
    list_display = ['tedavi', 'hasta_adi', 'tutar_display', 'odeme_tipi', 'tarih']
    list_filter = ['odeme_tipi', 'tarih']
    search_fields = ['tedavi__hasta__ad', 'tedavi__hasta__soyad']
    date_hierarchy = 'tarih'
    
    def hasta_adi(self, obj):
        return obj.tedavi.hasta
    hasta_adi.short_description = 'Hasta'
    
    def tutar_display(self, obj):
        return f"{obj.tutar} ₺"
    tutar_display.short_description = 'Tutar'


@admin.register(Egitim)
class EgitimAdmin(admin.ModelAdmin):
    list_display = ['doktor', 'egitim_turu', 'universite', 'bolum', 'baslangic_yili', 'bitis_yili', 'ortalama']
    list_filter = ['egitim_turu', 'bitis_yili']
    search_fields = ['doktor__ad', 'doktor__soyad', 'universite', 'bolum']


@admin.register(Sertifika)
class SertifikaAdmin(admin.ModelAdmin):
    list_display = ['doktor', 'sertifika_adi', 'kurum', 'tarih', 'sertifika_no']
    list_filter = ['tarih', 'kurum']
    search_fields = ['doktor__ad', 'doktor__soyad', 'sertifika_adi', 'kurum']
    date_hierarchy = 'tarih'


@admin.register(Kongre)
class KongreAdmin(admin.ModelAdmin):
    list_display = ['doktor', 'kongre_adi', 'yer', 'tarih', 'katilim_turu']
    list_filter = ['tarih', 'yer']
    search_fields = ['doktor__ad', 'doktor__soyad', 'kongre_adi', 'yer']
    date_hierarchy = 'tarih'

@admin.register(CalismaGunu)
class CalismaGunuAdmin(admin.ModelAdmin):
    list_display = ['doktor', 'gun_display', 'baslangic_saati', 'bitis_saati', 'aktif']
    list_filter = ['gun', 'aktif', 'doktor']
    search_fields = ['doktor__ad', 'doktor__soyad']
    
    def gun_display(self, obj):
        return obj.get_gun_display()
    gun_display.short_description = 'Gün'


@admin.register(TedaviNotu)
class TedaviNotuAdmin(admin.ModelAdmin):
    list_display = ['randevu', 'doktor', 'islem', 'dis_no', 'olusturma_tarihi']
    list_filter = ['olusturma_tarihi', 'doktor']
    search_fields = ['randevu__hasta__ad', 'randevu__hasta__soyad', 'islem', 'notlar']
    date_hierarchy = 'olusturma_tarihi'
    readonly_fields = ['olusturma_tarihi']