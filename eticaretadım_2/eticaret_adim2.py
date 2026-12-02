import os
import re
from google import genai
from google.genai import errors

API_ANAHTARI = os.environ.get("GEMINI_API_KEY", "").strip() or "API YOK"
MODEL_ADI = "gemini-3.8-flash"

SISTEM_MESAJI = """
Sen kıdemli bir full-stack ve e-ticaret sistem mimarısın.
Mevcut CarryLab e-ticaret vitrinine (1. Adım) tam uyumlu şekilde:
1. Ortak sepet ve durum motoru (app.js),
2. Sepetim, kupon motoru ve dinamik sipariş özeti sayfası (cart.html),
3. Teslimat formu, CSS 3D flip özellikli interaktif sanal kredi kartı ve sipariş onay fişi içeren ödeme sayfası (checkout.html)
üretmelisin.

TASARIM VE BAĞLAM KURALLARI:
- Mevcut CarryLab tasarımını birebir koru: Tailwind CSS CDN, dark mode, bg-gray-950 arka plan, emeraldDark (#081a14), emeraldBrand (#0f2d24), copperBrand (#d97736), copperLight (#e6955c), FontAwesome 6.4.0 ikonları, CARRYLAB logosu, aynı üst menü (navbar) ve aynı alt bilgi (footer).
- Navbar'da "Sepetim" linki `cart.html` adresine gitsin ve içinde `id="sepet-sayac"` rozeti bulunsun.

ZORUNLU İŞLEVLER:
1) app.js:
   - Sepet verisini `localStorage` altında `'eticaret_sepet'` anahtarıyla JSON dizisi olarak sakla ve oku: `[{id, ad, fiyat, gorsel, adet, stok}]`.
   - `sepeteEkle(urun, adet = 1)` fonksiyonunu tanımla: `urun` bir nesne veya `products.json` / global listedeki ürün id'si olabilir; sepette varsa adedini artırır ama `stok` sınırını kesinlikle aşmaz.
   - `adetDegistir(id, delta)`, `urunuSil(id)`, `sepetiTemizle()` ve `sepetiGetir()` fonksiyonlarını tanımla.
   - Tüm sayfalarda navbar'daki `#sepet-sayac` rozetini toplam ürün adedine göre anlık güncelle.
   - Ürün eklendiğinde ekranın sağ üstünde 3 saniye görünüp kaybolan Toast Bildirimi ("Ürün sepete eklendi!") göster.
   - `window.sepeteEkle`, `window.adetDegistir`, `window.urunuSil`, `window.sepetiTemizle`, `window.sepetiGetir`, `window.rozetiGuncelle` olarak global erişime aç.

2) cart.html:
   - `localStorage` ('eticaret_sepet') verisinden dinamik sepet tablosu oluştur: ürün görseli, adı, birim fiyatı, `(-/+)` adet kontrolü, satır toplamı ve silme butonu.
   - Sepet boşsa "Sepetiniz şu an boş" mesajı ve "Alışverişe Dön" (`index.html`) butonu göster.
   - İndirim kuponu motoru: `'OGRENCI20'` girildiğinde ara toplamdan %20 indirim, `'HOSGELDIN100'` girildiğinde 100 TL sabit indirim düş (indirim ara toplamı aşmasın); geçersiz kod girildiğinde kırmızı uyarı mesajı göster.
   - Sipariş Özeti Kartı: Ara Toplam, İndirim Tutarı, Kargo Ücreti (indirim sonrası ara toplam 1500 TL üzerindeyse 0 TL / Ücretsiz, altındaysa 75 TL; sepet boşsa 0 TL), KDV (%20) ve Genel Toplam dinamik hesaplansın; "Ödemeye Geç" butonu `checkout.html` sayfasına yönlendirsin.

3) checkout.html:
   - Teslimat Adresi Formu: Ad Soyad, Telefon (`05XX` format kontrolü, örn. 10-11 haneli `05` ile başlayan numara), İl/İlçe ve Açık Adres alanları + alan doğrulamaları.
   - İnteraktif Sanal Kredi Kartı: Formda girilen Kart Numarası (4'lü gruplar halinde), Kart Sahibi ve Son Kullanma Tarihinin ekrandaki görsel kart üzerinde anlık güncellenmesi; CVV alanına odaklanıldığında/tıklandığında kartın arka yüzünün CSS 3D flip (`transform-style: preserve-3d`, `backface-visibility: hidden`, `rotateY(180deg)`) ile dönmesi.
   - Form doğrulamaları geçilip "Siparişi Onayla" butonuna basıldığında `sepetiTemizle()` çağrılsın ve rastgele üretilen Sipariş Numarası (ör. `#SP-2026-4819`) ile sipariş özet fişi ekranda gösterilsin.

ÇIKTI FORMATI:
Yanıtını YALNIZCA şu 3 ayıraç etiketiyle ve sırasıyla ver; başka açıklama veya markdown kod bloğu yazma:

===APP.JS===
[JavaScript kodu]
===CART.HTML===
[HTML kodu]
===CHECKOUT.HTML===
[HTML kodu]
"""


def blok_temizle(metin: str) -> str:
    temiz = metin.strip()
    temiz = re.sub(r"^```(?:javascript|js|html)?\s*\n", "", temiz, flags=re.IGNORECASE)
    temiz = re.sub(r"\n```\s*$", "", temiz)
    return temiz.strip()


def ciktiyi_ayristir_ve_kaydet(ham_cikti: str, cikti_klasoru: str = ".") -> dict:
    etiketler = {
        "app.js": ("===APP.JS===", "===CART.HTML==="),
        "cart.html": ("===CART.HTML===", "===CHECKOUT.HTML==="),
        "checkout.html": ("===CHECKOUT.HTML===", None),
    }

    os.makedirs(cikti_klasoru, exist_ok=True)
    icerikler = {}

    for dosya_adi, (baslangic, bitis) in etiketler.items():
        if baslangic not in ham_cikti:
            raise ValueError(f"'{baslangic}' ayracı model çıktısında bulunamadı.")

        parca = ham_cikti.split(baslangic, 1)[1]
        if bitis is not None:
            if bitis not in parca:
                raise ValueError(f"'{bitis}' ayracı model çıktısında bulunamadı.")
            parca = parca.split(bitis, 1)[0]

        icerikler[dosya_adi] = blok_temizle(parca)

    for dosya_adi, icerik in icerikler.items():
        hedef = os.path.join(cikti_klasoru, dosya_adi)
        with open(hedef, "w", encoding="utf-8") as f:
            f.write(icerik)
        print(f"[KAYDEDİLDİ] {hedef}")

    return icerikler


def mevcut_sayfalari_bagla(klasor: str = "."):
    sayfalar = ["index.html", "product.html", "contact.html"]

    for sayfa in sayfalar:
        yol = os.path.join(klasor, sayfa)
        if not os.path.exists(yol):
            print(f"[UYARI] {yol} bulunamadı, atlandı.")
            continue

        with open(yol, "r", encoding="utf-8") as f:
            html = f.read()

        html = re.sub(
            r'(<a\b[^>]*href=)["\']#["\']([^>]*>\s*<i\b[^>]*fa-bag-shopping[^>]*>)',
            r'\1"cart.html"\2',
            html,
        )

        html = re.sub(r"^\s*let sepetSayisi\s*=\s*0\s*;\s*\n?", "", html, flags=re.MULTILINE)
        html = re.sub(
            r"^\s*document\.getElementById\(['\"]sepet-sayac['\"]\)\.textContent\s*=\s*sepetSayisi\s*;\s*\n?",
            "",
            html,
            flags=re.MULTILINE,
        )

        if '<script src="app.js"></script>' not in html:
            if "</body>" in html:
                html = html.replace("</body>", '    <script src="app.js"></script>\n</body>', 1)
            else:
                html += '\n<script src="app.js"></script>\n'

        with open(yol, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"[GÜNCELLENDİ] {yol} -> app.js ve cart.html bağlantısı eklendi.")


def main():
    print("=" * 70)
    print(" E-TİCARET SEPET, KUPON VE ÖDEME - ADIM 2 ÜRETİCİ ".center(70, " "))
    print("=" * 70)

    if not API_ANAHTARI or API_ANAHTARI == "API_ANAHTARINI_BURAYA_YAZ":
        print("[HATA] Lütfen GEMINI_API_KEY ortam değişkenini ayarlayın veya API_ANAHTARI alanını doldurun.")
        return

    client = genai.Client(api_key=API_ANAHTARI)
    modeller = [MODEL_ADI, "gemini-3.5-flash-lite", "gemini-3.8-flash"]

    for model_adi in modeller:
        print(f"\n[DENENİYOR] Model: {model_adi}")
        try:
            response = client.models.generate_content(
                model=model_adi,
                contents=SISTEM_MESAJI,
                config={
                    "temperature": 0.3,
                    "max_output_tokens": 32768,
                },
            )
            ham_cikti = response.text or ""
            ciktiyi_ayristir_ve_kaydet(ham_cikti, ".")
            mevcut_sayfalari_bagla(".")
            print("\n[TAMAMLANDI] 2. Adım dosyaları oluşturuldu ve 1. Adım sayfalarına bağlandı!")
            print("Çalıştırmak için: python -m http.server 8000")
            return
        except errors.APIError as e:
            print(f"[ATLANDI - {model_adi}] API hatası: {e}")
        except Exception as e:
            print(f"[ATLANDI - {model_adi}] Hata: {e}")

    print("\n[SONUÇ] Hiçbir modelden geçerli yanıt alınamadı.")


if __name__ == "__main__":
    main()
