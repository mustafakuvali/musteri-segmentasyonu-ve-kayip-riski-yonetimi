import numpy as np
import pandas as pd
import streamlit as st
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

st.set_page_config(page_title="Müşteri Kayıp Riski", layout="wide")
st.title("Müşteri Kayıp Riski")


def ozellikler(df):
    return pd.DataFrame({
        "recency_gun": df["recency_gun"],
        "frequency": df["frequency"],
        "log_monetary": np.log1p(df["monetary"].clip(lower=0)),
        "ort_fatura_tutari": df["monetary"] / df["frequency"],
        "uk_mi": (df["ulke"] == "United Kingdom").astype(int),
    })


@st.cache_resource
def model_egit():
    veri = pd.read_parquet("data/mart_musteri_rfm.parquet")
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    model.fit(ozellikler(veri), veri["churn_flag"])
    return model


tahmin_sekmesi, liste_sekmesi, pano_sekmesi = st.tabs(["Tahmin Al", "Müşteri Listesi", "Dashboard"])

with tahmin_sekmesi:
    st.write("Müşteri bilgilerini girin, kayıp riskini hesaplayalım.")
    recency = st.number_input("Son alışverişten bu yana geçen gün", 0, 1000, 30)
    frequency = st.number_input("Toplam fatura sayısı", 1, 500, 3)
    monetary = st.number_input("Toplam harcama (£)", 0.0, 1000000.0, 500.0)
    uk = st.checkbox("Müşteri İngiltere'de (UK)", value=True)

    if st.button("Tahmin et"):
        girdi = pd.DataFrame([{
            "recency_gun": recency,
            "frequency": frequency,
            "monetary": monetary,
            "ulke": "United Kingdom" if uk else "Diger",
        }])
        olasilik = model_egit().predict_proba(ozellikler(girdi))[0, 1]
        risk = "Düşük" if olasilik <= 0.33 else "Orta" if olasilik <= 0.66 else "Yüksek"
        st.metric("Kayıp olasılığı", f"%{olasilik * 100:.1f}")
        st.write(f"Risk grubu: **{risk}**")

with liste_sekmesi:
    df = pd.read_csv("data/churn_tahminleri.csv", encoding="utf-8-sig")
    segmentler = sorted(df["segment"].unique())
    riskler = sorted(df["risk_grubu"].unique())
    secili_segment = st.multiselect("Segment", segmentler, default=segmentler)
    secili_risk = st.multiselect("Risk grubu", riskler, default=riskler)
    sonuc = df[df["segment"].isin(secili_segment) & df["risk_grubu"].isin(secili_risk)]

    if sonuc.empty:
        st.warning("Bu seçime uyan müşteri yok.")
    else:
        sol, sag = st.columns(2)
        sol.metric("Müşteri sayısı", len(sonuc))
        sag.metric("Ortalama kayıp olasılığı", f"%{sonuc['churn_olasiligi'].mean() * 100:.1f}")
        st.subheader("Segmente göre ortalama kayıp olasılığı")
        st.bar_chart(sonuc.groupby("segment")["churn_olasiligi"].mean())
        st.subheader("En riskli müşteriler")
        st.dataframe(sonuc.sort_values("churn_olasiligi", ascending=False), hide_index=True)

with pano_sekmesi:
    st.image("dashboard.png")
    st.image("dashboard2.png")