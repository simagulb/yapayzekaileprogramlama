import unittest
from hedef import siparis_tutari_hesapla

class TestSiparisTutariHesapla(unittest.TestCase):

    def test_normal_durum(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=100.0, adet=5, indirim_orani=10.0)
        self.assertEqual(sonuc, 500.0)

    def test_sifir_indirim(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=50.0, adet=10, indirim_orani=0.0)
        self.assertEqual(sonuc, 550.0)

    def test_tam_indirim(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=200.0, adet=2, indirim_orani=100.0)
        self.assertEqual(sonuc, 50.0)

    def test_kargo_esigi_alti(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=99.90, adet=5, indirim_orani=0.0, ucretsiz_kargo_siniri=500.0, kargo_ucreti=40.0)
        self.assertEqual(sonuc, 539.50)

    def test_kargo_esigi_ustu(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=100.0, adet=6, indirim_orani=0.0, ucretsiz_kargo_siniri=500.0, kargo_ucreti=40.0)
        self.assertEqual(sonuc, 600.0)

    def test_kargo_esigi_tam_sinir(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=100.0, adet=5, indirim_orani=0.0, ucretsiz_kargo_siniri=500.0, kargo_ucreti=40.0)
        self.assertEqual(sonuc, 500.0)

    def test_buyuk_deger(self):
        sonuc = siparis_tutari_hesapla(birim_fiyat=12500.50, adet=10, indirim_orani=15.0)
        self.assertEqual(sonuc, 106254.25)

    def test_negatif_fiyat_hata(self):
        with self.assertRaises(ValueError):
            siparis_tutari_hesapla(birim_fiyat=-10.0, adet=2)

    def test_sifir_fiyat_hata(self):
        with self.assertRaises(ValueError):
            siparis_tutari_hesapla(birim_fiyat=0.0, adet=2)

    def test_sifir_adet_hata(self):
        with self.assertRaises(ValueError):
            siparis_tutari_hesapla(birim_fiyat=50.0, adet=0)

    def test_negatif_adet_hata(self):
        with self.assertRaises(ValueError):
            siparis_tutari_hesapla(birim_fiyat=50.0, adet=-3)

    def test_negatif_indirim_hata(self):
        with self.assertRaises(ValueError):
            siparis_tutari_hesapla(birim_fiyat=50.0, adet=2, indirim_orani=-5.0)

    def test_fazla_indirim_hata(self):
        with self.assertRaises(ValueError):
            siparis_tutari_hesapla(birim_fiyat=50.0, adet=2, indirim_orani=105.0)

if __name__ == "__main__":
    unittest.main()
