const SEPET_ANAHTARI = "eticaret_sepet";
let katalogOnbellek = null;

function sepetiGetir() {
    try {
        const ham = localStorage.getItem(SEPET_ANAHTARI);
        const dizi = ham ? JSON.parse(ham) : [];
        return Array.isArray(dizi) ? dizi : [];
    } catch {
        return [];
    }
}

function sepetiKaydet(sepet) {
    localStorage.setItem(SEPET_ANAHTARI, JSON.stringify(sepet));
    rozetiGuncelle();
    window.dispatchEvent(new CustomEvent("sepetGuncellendi", { detail: sepet }));
}

function rozetiGuncelle() {
    const sepet = sepetiGetir();
    const toplamAdet = sepet.reduce((acc, item) => acc + (Number(item.adet) || 0), 0);
    document.querySelectorAll("#sepet-sayac").forEach((el) => {
        el.textContent = toplamAdet;
    });
}

function toastGoster(mesaj = "Ürün sepete eklendi!") {
    let kapsayici = document.getElementById("toast-kapsayici");
    if (!kapsayici) {
        kapsayici = document.createElement("div");
        kapsayici.id = "toast-kapsayici";
        kapsayici.className = "fixed top-24 right-5 z-50 flex flex-col gap-2 pointer-events-none";
        document.body.appendChild(kapsayici);
    }

    const toast = document.createElement("div");
    toast.className = "bg-emeraldBrand border border-copperBrand/60 text-white px-4 py-3 rounded-xl shadow-xl flex items-center gap-3 text-sm font-semibold transition-opacity duration-300";
    toast.innerHTML = `<i class="fa-solid fa-circle-check text-copperBrand text-base"></i><span>${mesaj}</span>`;
    kapsayici.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

async function katalogdanUrunBul(id) {
    if (Array.isArray(window.tumUrunler)) {
        const bulunan = window.tumUrunler.find((u) => Number(u.id) === Number(id));
        if (bulunan) return bulunan;
    }

    if (!katalogOnbellek) {
        try {
            const resp = await fetch("products.json");
            if (resp.ok) {
                katalogOnbellek = await resp.json();
            }
        } catch {
            katalogOnbellek = [];
        }
    }

    if (Array.isArray(katalogOnbellek)) {
        return katalogOnbellek.find((u) => Number(u.id) === Number(id)) || null;
    }
    return null;
}

async function sepeteEkle(urunVeyaId, adet = 1) {
    const eklenecekAdet = Math.max(1, Number(adet) || 1);
    let urun = null;

    if (typeof urunVeyaId === "object" && urunVeyaId !== null) {
        urun = urunVeyaId;
    } else {
        urun = await katalogdanUrunBul(urunVeyaId);
    }

    if (!urun) {
        urun = {
            id: Number(urunVeyaId) || Date.now(),
            ad: "Ürün",
            fiyat: 0,
            gorsel: "https://placehold.co/600x400/0f2d24/d97736?text=CarryLab",
            stok: 10
        };
    }

    const stokLimiti = Math.max(1, Number(urun.stok) || 10);
    const sepet = sepetiGetir();
    const mevcutIndex = sepet.findIndex((item) => Number(item.id) === Number(urun.id));

    if (mevcutIndex > -1) {
        const yeniAdet = Math.min(stokLimiti, (Number(sepet[mevcutIndex].adet) || 0) + eklenecekAdet);
        sepet[mevcutIndex].adet = yeniAdet;
        sepet[mevcutIndex].stok = stokLimiti;
    } else {
        sepet.push({
            id: Number(urun.id),
            ad: urun.ad || "Ürün",
            fiyat: Number(urun.fiyat) || 0,
            gorsel: urun.gorsel || "https://placehold.co/600x400/0f2d24/d97736?text=CarryLab",
            adet: Math.min(stokLimiti, eklenecekAdet),
            stok: stokLimiti
        });
    }

    sepetiKaydet(sepet);
    toastGoster("Ürün sepete eklendi!");
}

function adetDegistir(id, delta) {
    const sepet = sepetiGetir();
    const index = sepet.findIndex((item) => Number(item.id) === Number(id));
    if (index === -1) return;

    const stokLimiti = Math.max(1, Number(sepet[index].stok) || 10);
    const yeniAdet = (Number(sepet[index].adet) || 1) + Number(delta);

    if (yeniAdet <= 0) {
        sepet.splice(index, 1);
    } else {
        sepet[index].adet = Math.min(stokLimiti, yeniAdet);
    }

    sepetiKaydet(sepet);
}

function urunuSil(id) {
    const yeniSepet = sepetiGetir().filter((item) => Number(item.id) !== Number(id));
    sepetiKaydet(yeniSepet);
}

function sepetiTemizle() {
    sepetiKaydet([]);
}

window.sepeteEkle = sepeteEkle;
window.adetDegistir = adetDegistir;
window.urunuSil = urunuSil;
window.sepetiTemizle = sepetiTemizle;
window.sepetiGetir = sepetiGetir;
window.rozetiGuncelle = rozetiGuncelle;

document.addEventListener("DOMContentLoaded", rozetiGuncelle);
rozetiGuncelle();