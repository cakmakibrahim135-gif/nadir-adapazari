import time

import requests
import streamlit as st

from test_ara import SAHAFLAR, ara

st.title("Sahaflarda kitap ara")

with st.form("arama"):
    kitap_adi = st.text_input("Kitap adı").strip()
    basildi = st.form_submit_button("Ara")

if basildi and not kitap_adi:
    st.warning("Önce bir kitap adı yaz.")
elif basildi:
    for satici in SAHAFLAR:
        st.subheader(f"Sahaf {satici}")
        try:
            with st.spinner("Aranıyor..."):
                sonuclar = ara(satici, kitap_adi)
        except (requests.RequestException, RuntimeError) as hata:
            st.error(f"Aranamadı: {hata}")
        else:
            if not sonuclar:
                st.write("Bulunamadı")
            for link, (baslik, fiyat) in sonuclar.items():
                st.write(f"**{fiyat}**")
                st.link_button(baslik, link)
        time.sleep(2)  # siteyi yormamak için bekle
