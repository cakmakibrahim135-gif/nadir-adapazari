import re
import time

import requests
from bs4 import BeautifulSoup

SAHAFLAR = [19528, 1948050, 507592, 21303]
ARAMA_URL = "https://www.nadirkitap.com/kitapara.php"
BASLIKLAR = {"User-Agent": "Mozilla/5.0 (compatible; SahafAra/0.1)"}
URUN_LINKI = re.compile(r"-kitap\d+\.html")
FIYAT = re.compile(r"\d{1,3}(?:\.\d{3})*,\d{2}\s*TL")


def sadelestir(metin):
    """Büyük/küçük harf ve I-İ-ı farkını yok sayar."""
    return metin.translate(str.maketrans("Iİı", "iii")).lower()


def getir(url, parametreler=None):
    cevap = requests.get(url, params=parametreler,
                         headers=BASLIKLAR, timeout=15)

    if (cevap.status_code == 403
            or cevap.headers.get("cf-mitigated") == "challenge"
            or "<title>Just a moment" in cevap.text):
        raise RuntimeError(f"Erişim engellendi (403/Cloudflare), kod: {cevap.status_code}")

    cevap.raise_for_status()
    return cevap.text


def sonuclari_bul(html, kitap_adi):
    soup = BeautifulSoup(html, "html.parser")
    kelimeler = sadelestir(kitap_adi).split()
    sonuclar = {}

    for a in soup.find_all("a", href=URUN_LINKI):
        link = requests.compat.urljoin(ARAMA_URL, a["href"])
        baslik = a.get("title") or a.get_text(" ", strip=True)
        if link in sonuclar or not all(k in sadelestir(baslik) for k in kelimeler):
            continue

        # Fiyatı bulmak için linkten yukarı çık; başka ürüne taşarsan dur
        fiyat = "fiyat okunamadı"
        for kutu in a.parents:
            urunler = {x["href"] for x in kutu.find_all("a", href=URUN_LINKI)}
            if len(urunler) > 1:
                break
            bulunan = FIYAT.search(kutu.get_text(" ", strip=True))
            if bulunan:
                fiyat = bulunan.group()
                break

        sonuclar[link] = (baslik, fiyat)

    return sonuclar


def saticinin_mi(link, satici):
    """Ürün sayfasını açıp kitabı gerçekten bu sahafın sattığını kontrol eder."""
    html = getir(link).replace("&amp;", "&")
    bulunan = re.search(r"mesajat=1&uyeid=(\d+)&urun=", html)
    return bulunan is not None and bulunan.group(1) == str(satici)


def ara(satici, kitap_adi):
    parametreler = {"ara": "aramayap", "tip": "kitap",
                    "satici": satici, "kitap_Adi": kitap_adi}
    adaylar = sonuclari_bul(getir(ARAMA_URL, parametreler), kitap_adi)

    sonuclar = {}
    for link, bilgi in adaylar.items():
        time.sleep(1)  # siteyi yormamak için bekle
        if saticinin_mi(link, satici):
            sonuclar[link] = bilgi
    return sonuclar


def main():
    kitap_adi = input("Kitap adı: ").strip()
    if not kitap_adi:
        print("Kitap adı boş olamaz.")
        return

    for satici in SAHAFLAR:
        print(f"\n--- Sahaf {satici} ---")
        try:
            sonuclar = ara(satici, kitap_adi)
        except (requests.RequestException, RuntimeError) as hata:
            print("Hata:", hata)
        else:
            if not sonuclar:
                print("Bulunamadı")
            for link, (baslik, fiyat) in sonuclar.items():
                print(f"{baslik} | {fiyat}\n  {link}")
        time.sleep(2)  # siteyi yormamak için bekle


if __name__ == "__main__":
    main()
