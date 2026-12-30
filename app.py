import pandas as pd
import streamlit as st

st.set_page_config(page_title="Müşteri Kayıp Riski", layout="wide")
st.title("Müşteri Kayıp Riski")

df = pd.read_csv("data/churn_tahminleri.csv", encoding="utf-8-sig")

segmentler = sorted(df["segment"].unique())
riskler = sorted(df["risk_grubu"].unique())

secili_segment = st.multiselect("Segment", segmentler, default=segmentler)
secili_risk = st.multiselect("Risk grubu", riskler, default=riskler)

sonuc = df[df["segment"].isin(secili_segment) & df["risk_grubu"].isin(secili_risk)]

if sonuc.empty:
    st.warning("Bu seçime uyan müşteri yok.")
    st.stop()

sol, sag = st.columns(2)
sol.metric("Müşteri sayısı", len(sonuc))
sag.metric("Ortalama kayıp olasılığı", f"%{sonuc['churn_olasiligi'].mean() * 100:.1f}")

st.subheader("Segmente göre ortalama kayıp olasılığı")
st.bar_chart(sonuc.groupby("segment")["churn_olasiligi"].mean())

st.subheader("En riskli müşteriler")
st.dataframe(sonuc.sort_values("churn_olasiligi", ascending=False), hide_index=True)