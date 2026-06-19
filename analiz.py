import requests
from bs4 import BeautifulSoup

# --- 1. Adım: Kullanıcıdan Siteyi Almak ---
# Artık URL'yi elle yazmıyoruz, kullanıcıya soruyoruz.
hedef_site_url = input("Lütfen analiz edilecek sitenin tam URL'sini girin (örn: https://www.duzce.edu.tr): ")

# Kullanıcı http/https yazmazsa diye basit bir önlem
if not hedef_site_url.startswith('http'):
    hedef_site_url = 'https://' + hedef_site_url

print(f"Site analiz ediliyor: {hedef_site_url}")

# --- Puanlama ve Öneri Sistemi ---
seo_skoru = 100 # Başlangıç puanı
oneriler = []   # Boş öneri listesi
# ---------------------------------

try:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    sayfa_yaniti = requests.get(hedef_site_url, headers=headers)
    sayfa_icerigi = sayfa_yaniti.content
    soup = BeautifulSoup(sayfa_icerigi, 'html.parser')

    # --- ANALİZ BAŞLIYOR ---

    # 1. Title (Başlık) Kontrolü
    try:
        title_tag = soup.find('title')
        if title_tag:
            site_basligi = title_tag.text.strip()
            if not site_basligi:
                site_basligi_durum = "BULUNDU ANCAK İÇERİĞİ BOŞ"
                seo_skoru -= 30
                oneriler.append("[KRİTİK] Sitenizin 'Title' (Başlık) etiketi var ama içi boş. Arama motorları için en önemli etikettir, mutlaka doldurulmalı.")
            elif len(site_basligi) > 60:
                site_basligi_durum = f"ÇOK UZUN ({len(site_basligi)} Karakter)"
                seo_skoru -= 10
                oneriler.append("[ÖNERİ] Başlığınız 60 karakterden uzun. Google bunu kesebilir. İdeal uzunluk 50-60 karakter arasıdır.")
            elif len(site_basligi) < 30:
                site_basligi_durum = f"ÇOK KISA ({len(site_basligi)} Karakter)"
                seo_skoru -= 10
                oneriler.append("[ÖNERİ] Başlığınız 30 karakterden kısa. Bu, sayfa içeriğini tam yansıtmıyor olabilir. Daha açıklayıcı bir başlık yazın.")
            else:
                site_basligi_durum = "BAŞARILI (İdeal Uzunlukta)"
        else:
            site_basligi_durum = "BULUNAMADI (TİTLE ETİKETİ EKSİK)"
            seo_skoru -= 30
            oneriler.append("[KRİTİK] Sitenizde 'Title' (Başlık) etiketi bulunamadı. Bu, SEO için en temel ve en kritik eksikliktir. Mutlaka eklenmeli.")
    except Exception as e:
        site_basligi_durum = f"Title aranırken HATA oluştu: {e}"

    # 2. Meta Açıklama Kontrolü
    try:
        meta_tag = soup.find('meta', attrs={'name': 'description'})
        if meta_tag and meta_tag.has_attr('content'):
            meta_aciklama = meta_tag['content'].strip()
            if not meta_aciklama:
                meta_aciklama_durum = "BULUNDU ANCAK İÇERİĞİ BOŞ"
                seo_skoru -= 20
                oneriler.append("[ÖNEMLİ] 'Meta Description' (Açıklama) etiketi var ama içi boş. Arama sonuçlarında görünmesi için doldurulmalı.")
            elif len(meta_aciklama) > 160:
                meta_aciklama_durum = f"ÇOK UZUN ({len(meta_aciklama)} Karakter)"
                seo_skoru -= 5
                oneriler.append("[ÖNERİ] Meta açıklamanız 160 karakterden uzun. Google bunu kesebilir. İdeal uzunluk 150-160 karakter arasıdır.")
            elif len(meta_aciklama) < 70:
                meta_aciklama_durum = f"ÇOK KISA ({len(meta_aciklama)} Karakter)"
                seo_skoru -= 5
                oneriler.append("[ÖNERİ] Meta açıklamanız 70 karakterden kısa. Kullanıcıya yeterli bilgi vermeyebilir. 150 karaktere yakın olması idealdir.")
            else:
                meta_aciklama_durum = "BAŞARILI"
        else:
            meta_aciklama_durum = "BULUNAMADI (META DESCRIPTION ETİKETİ EKSİK)"
            seo_skoru -= 20
            oneriler.append("[ÖNEMLİ] 'Meta Description' (Açıklama) etiketi bulunamadı. Bu etiket, kullanıcının arama sonucunda sitenize tıklamasını sağlar. Mutlaka eklenmeli.")
    except Exception as e:
        meta_aciklama_durum = f"Meta açıklama aranırken HATA oluştu: {e}"

    # 3. H1 (Ana Başlık) Kontrolü
    try:
        h1_tags = soup.find_all('h1') 
        h1_sayisi = len(h1_tags)

        if h1_sayisi == 0:
            h1_durum = "BULUNAMADI (H1 ETİKETİ EKSİK)"
            seo_skoru -= 20
            oneriler.append("[ÖNEMLİ] Sayfada hiç 'H1' (Ana Başlık) etiketi bulunamadı. Sayfa hiyerarşisi için en az 1 tane H1 etiketi olmalıdır.")
        elif h1_sayisi == 1:
            h1_basligi = h1_tags[0].text.strip()
            if not h1_basligi:
                h1_durum = "BULUNDU ANCAK İÇERİĞİ BOŞ" 
                seo_skoru -= 20
                oneriler.append("[ÖNEMLİ] Sayfada 1 adet H1 etiketi var, ancak içi boş. H1 etiketi sayfanın ana başlığını içermelidir.")
            else:
                h1_durum = "BAŞARILI (1 Adet Bulundu)"
        else:
            h1_durum = f"ÇOK FAZLA ({h1_sayisi} Adet Bulundu)"
            seo_skoru -= 15
            oneriler.append(f"[ÖNEMLİ] Sayfada 1'den fazla ({h1_sayisi} adet) H1 etiketi bulundu. En iyi SEO pratiği, sayfa başına YALNIZCA 1 adet H1 etiketi kullanmaktır.")
    except Exception as e:
        h1_durum = f"H1 aranırken HATA oluştu: {e}"

    # 4. Görsel Alt Metin (Alt Text) Kontrolü
    try:
        img_tags = soup.find_all('img')
        toplam_gorsel = len(img_tags)
        alt_metni_olmayan = 0

        if toplam_gorsel > 0:
            for img in img_tags:
                if not img.has_attr('alt') or not img['alt'].strip():
                    alt_metni_olmayan += 1
            
            if alt_metni_olmayan > 0:
                gorsel_durum = f"KÖTÜ ({toplam_gorsel} görselden {alt_metni_olmayan} tanesinde 'alt' metni eksik)"
                seo_skoru -= 15
                oneriler.append(f"[ÖNEMLİ] Sayfadaki {toplam_gorsel} görselin {alt_metni_olmayan} tanesinde 'alt' (alternatif metin) eksik. Bu, görsellerinizin Google'da çıkmasını engeller.")
            else:
                gorsel_durum = "BAŞARILI (Tüm görsellerde 'alt' metni var)"
        else:
            gorsel_durum = "GÖRSEL BULUNAMADI"
    except Exception as e:
        gorsel_durum = f"Görseller aranırken HATA oluştu: {e}"

    # --- SONUÇLARI GÖSTER ---
    print("---------------------------------")
    print("SEO ANALİZ RAPORU:")
    print(f"1. Title Durumu: {site_basligi_durum}")
    print(f"2. Meta Açıklama Durumu: {meta_aciklama_durum}")
    print(f"3. H1 Başlık Durumu: {h1_durum}")
    print(f"4. Görsel Alt Metin Durumu: {gorsel_durum}")
    print("---------------------------------")
    
    # Final Skoru
    print(f"FİNAL SEO SKORU: {seo_skoru} / 100")
    print("---------------------------------")

    # Öneriler
    if not oneriler: 
        print("TEBRİKLER! Önemli bir SEO eksiği bulunamadı.")
    else:
        print("İyileştirme Önerileri:")
        for i, oneri in enumerate(oneriler, 1): 
            print(f"{i}. {oneri}")
    
    print("---------------------------------")


except requests.exceptions.RequestException as e:
    print(f"Siteye bağlanırken bir hata oluştu: {e}")