import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

st.set_page_config(page_title="Müşteri Kayıp Riski", page_icon="🎯", layout="wide")

BG, KART, YAZI, SOLUK = "#101A2B", "#18263D", "#EAF0FA", "#9DB0CE"
YESIL, SARI, KIRMIZI, MAVI = "#2FBF9B", "#F2B441", "#EF6A6A", "#6EA8FE"
SEGMENT_RENK = {"Şampiyon": YESIL, "Potansiyel": MAVI, "Risk Altında": SARI, "Kaybedilmiş": KIRMIZI}
SEGMENT_AD = {"Sampiyon": "Şampiyon", "Risk Altinda": "Risk Altında", "Kaybedilmis": "Kaybedilmiş"}

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600&family=Sora:wght@600;700&display=swap');
.stApp {{background: radial-gradient(ellipse at top, #1D3157 0%, {BG} 55%); color: {YAZI};}}
.stApp p, .stApp label, .stApp input, .stApp button {{font-family: 'Manrope', sans-serif;}}
.stApp p, .stApp label p {{font-size: 17px; color: {YAZI};}}
.stApp h1, .stApp h2, .stApp h3 {{font-family: 'Sora', sans-serif; color: {YAZI}; text-align: center;}}
.block-container {{max-width: 1180px; margin: auto; padding-top: 3rem;}}
.baslik h1 {{font-size: clamp(34px, 5vw, 56px); margin: 0;}}
.baslik p {{text-align: center; color: {SOLUK}; font-size: 19px; margin-bottom: 24px;}}
[role="tablist"] {{justify-content: center; gap: 18px; padding: 18px 8px; height: auto; overflow: visible; border: 0; box-shadow: none;}}
[data-testid="stTabs"] [role="tablist"]::after, .react-aria-SelectionIndicator {{display: none;}}
[role="tabpanel"] {{min-height: 100vh; padding-top: 12px;}}
[data-testid="stMain"] {{scrollbar-gutter: stable both-edges; overflow-y: scroll;}}
[role="tab"] {{padding: 12px 32px; border-radius: 30px; background: {KART}; height: auto; border: 0; outline: none; box-shadow: none;}}
[role="tab"]:focus-visible {{outline: 2px solid {MAVI};}}
[role="tab"][aria-selected="true"] {{background: #2F4A7A;}}
[role="tab"] p {{font-size: 18px; font-weight: 600;}}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{display: none;}}
[data-testid="stForm"] {{background: {KART}; border: 1px solid #2B3F63; border-radius: 20px; padding: 28px;}}
.stFormSubmitButton button {{width: 100%; background: {MAVI}; border: 0; border-radius: 12px; padding: 12px;}}
.stFormSubmitButton button p {{color: {BG}; font-weight: 600; font-size: 19px;}}
.kartlar {{display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin: 18px 0;}}
.kart {{background: {KART}; border-radius: 18px; padding: 20px; text-align: center; transition: transform .2s;}}
.kart:hover {{transform: translateY(-5px);}}
.kart span {{color: {SOLUK}; font-size: 15px;}}
.kart b {{display: block; font: 700 36px 'Sora', sans-serif; color: {YAZI};}}
.oneri {{border-radius: 16px; padding: 18px; text-align: center; font-size: 18px; border: 2px solid; animation: gel .6s ease;}}
@keyframes gel {{from {{opacity: 0; transform: translateY(14px);}} to {{opacity: 1; transform: none;}}}}
@media (prefers-reduced-motion: reduce) {{.oneri {{animation: none;}} .kart {{transition: none;}}}}
</style>""", unsafe_allow_html=True)


def ozellikler(df):
    return pd.DataFrame({
        "recency_gun": df["recency_gun"],
        "frequency": df["frequency"],
        "log_monetary": np.log1p(df["monetary"].clip(lower=0)),
        "ort_fatura_tutari": df["monetary"] / df["frequency"],
        "uk_mi": (df["ulke"] == "United Kingdom").astype(int),
    })


@st.cache_data
def veri_yukle():
    mart = pd.read_parquet("data/mart_musteri_rfm.parquet")
    tahmin = pd.read_csv("data/churn_tahminleri.csv", encoding="utf-8-sig")
    df = mart.drop(columns=["segment", "churn_flag"]).merge(tahmin, on="musteri_id")
    df["segment"] = df["segment"].replace(SEGMENT_AD)
    df["monetary"] = df["monetary"].astype(float)
    return df


@st.cache_resource
def model_egit():
    df = veri_yukle()
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    return model.fit(ozellikler(df), df["churn_flag"])


def sayi(x):
    return f"{x:,.0f}".replace(",", ".")


def kartlar(liste):
    ic = "".join(f'<div class="kart"><span>{ad}</span><b>{deger}</b></div>' for ad, deger in liste)
    st.markdown(f'<div class="kartlar">{ic}</div>', unsafe_allow_html=True)


def ciz(fig, yukseklik=380):
    fig.update_layout(height=yukseklik, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=YAZI, family="Manrope", size=14), margin=dict(l=40, r=40, t=60, b=40))
    fig.update_xaxes(automargin=True, gridcolor="#263A5C", zeroline=False, title_standoff=16)
    fig.update_yaxes(automargin=True, gridcolor="#263A5C", zeroline=False, title_standoff=16)
    st.plotly_chart(fig, theme=None)


df = veri_yukle()
st.markdown('<div class="baslik"><h1>Müşteri Kayıp Riski</h1>'
            '<p>Hangi müşteriyi kaybetmek üzere olduğunuzu önceden görün.</p></div>', unsafe_allow_html=True)

tahmin_s, pano_s, hava_s, liste_s = st.tabs(["Tahmin al", "Dashboard", "Hava durumu", "Müşteri listesi"])

with tahmin_s:
    sol, sag = st.columns(2, gap="large")
    with sol, st.form("form"):
        recency = st.number_input("Son alışverişten bu yana geçen gün", 0, 1000, 30)
        frequency = st.number_input("Toplam fatura sayısı", 1, 500, 3)
        monetary = st.number_input("Toplam harcama (£)", 0.0, 1000000.0, 500.0, step=50.0)
        uk = st.checkbox("Müşteri İngiltere'de", value=True)
        if st.form_submit_button("Riski hesapla"):
            girdi = pd.DataFrame([{"recency_gun": recency, "frequency": frequency, "monetary": monetary,
                                   "ulke": "United Kingdom" if uk else "Diger"}])
            p = float(model_egit().predict_proba(ozellikler(girdi))[0, 1])
            st.session_state["sonuc"] = (p, recency, monetary)

    with sag:
        if "sonuc" not in st.session_state:
            st.info("Soldaki bilgileri doldurup Riski hesapla düğmesine basın.")
        else:
            p, r, m = st.session_state["sonuc"]
            if p <= 0.33:
                ad, renk, oneri = "Düşük risk", YESIL, "Sadakat programı ile elde tutun."
            elif p <= 0.66:
                ad, renk, oneri = "Orta risk", SARI, "Hatırlatma ve küçük bir indirim gönderin."
            else:
                ad, renk, oneri = "Yüksek risk", KIRMIZI, "Kişiye özel geri kazanım teklifi gönderin."
            ciz(go.Figure(go.Indicator(
                mode="gauge+number", value=p * 100, number={"suffix": "%", "valueformat": ".1f"},
                title={"text": "Kayıp olasılığı"},
                gauge={"axis": {"range": [0, 100]}, "bar": {"color": renk}, "bgcolor": KART,
                       "borderwidth": 0})), 310)
            st.markdown(f'<div class="oneri" style="border-color:{renk}"><b>{ad}</b><br>{oneri}</div>',
                        unsafe_allow_html=True)

    if "sonuc" in st.session_state:
        st.subheader("Bu müşteri diğerlerinin neresinde?")
        p, r, m = st.session_state["sonuc"]
        fig = px.scatter(df, x="recency_gun", y="monetary", color="segment", log_y=True, opacity=0.45,
                         color_discrete_map=SEGMENT_RENK,
                         labels={"recency_gun": "Son alışverişten geçen gün", "monetary": "Toplam harcama (£)",
                                 "segment": "Segment"})
        fig.add_trace(go.Scatter(x=[r], y=[max(m, 1)], mode="markers", name="Girdiğiniz müşteri",
                                 marker=dict(symbol="star", size=24, color="white",
                                             line=dict(color="black", width=2))))
        ciz(fig, 460)

with pano_s:
    f1, f2 = st.columns(2)
    secili = f1.multiselect("Segment seçin", list(SEGMENT_RENK), default=list(SEGMENT_RENK))
    bolge = f2.selectbox("Ülke", ["Tümü", "İngiltere", "Diğer ülkeler"])
    d = df[df["segment"].isin(secili)]
    if bolge != "Tümü":
        d = d[(d["ulke"] == "United Kingdom") == (bolge == "İngiltere")]

    if d.empty:
        st.warning("Bu seçime uyan müşteri yok. Filtreyi genişletin.")
    else:
        kartlar([("Müşteri", sayi(len(d))), ("Kayıp oranı", f"%{d['churn_flag'].mean() * 100:.1f}"),
                 ("Toplam harcama", f"£{sayi(d['monetary'].sum())}"),
                 ("Kaybedilen müşterilerin harcaması", f"£{sayi(d.loc[d['churn_flag'] == 1, 'monetary'].sum())}")])
        ozet = d.groupby("segment", as_index=False).agg(
            musteri=("musteri_id", "count"), kayip=("churn_flag", "mean"), harcama=("monetary", "sum"))
        ozet["kayip"] *= 100
        g1, g2 = st.columns(2)
        with g1:
            ciz(px.pie(ozet, names="segment", values="musteri", hole=0.6, color="segment",
                       color_discrete_map=SEGMENT_RENK, title="Segment dağılımı"))
        with g2:
            fig = px.bar(ozet.sort_values("kayip"), x="segment", y="kayip", color="segment", text_auto=".1f",
                         color_discrete_map=SEGMENT_RENK, title="Segmente göre kayıp oranı (%)",
                         labels={"segment": "", "kayip": ""})
            fig.update_layout(showlegend=False)
            ciz(fig)
        g3, g4 = st.columns(2)
        with g3:
            fig = px.bar(ozet.sort_values("harcama"), x="harcama", y="segment", orientation="h", color="segment",
                         color_discrete_map=SEGMENT_RENK, title="Segmente göre harcama (£)",
                         labels={"segment": "", "harcama": ""})
            fig.update_layout(showlegend=False)
            ciz(fig)
        with g4:
            fig = px.histogram(d, x="churn_olasiligi", nbins=20, title="Kayıp olasılığı dağılımı",
                               labels={"churn_olasiligi": "Olasılık"}, color_discrete_sequence=[MAVI])
            fig.update_layout(yaxis_title="Müşteri", bargap=0.08)
            ciz(fig)

with hava_s:
    try:
        gunler = pd.read_parquet("data/mart_hava_satis.parquet")
        hava_seg = pd.read_parquet("data/mart_hava_segment.parquet")
    except FileNotFoundError:
        st.info("Hava durumu verisi henüz eklenmedi.")
    else:
        for tablo in (gunler, hava_seg):
            tablo["hava_durumu"] = tablo["hava_durumu"].replace({"Yagisli": "Yağışlı", "Yagissiz": "Yağışsız"})
        ort = gunler.groupby("hava_durumu")["fatura_sayisi"].mean()
        kartlar([(f"{durum}: günlük ortalama fatura", f"{deger:.1f}") for durum, deger in ort.items()])
        hava_seg["segment"] = hava_seg["segment"].replace(SEGMENT_AD)
        h1, h2 = st.columns(2)
        with h1:
            ciz(px.bar(hava_seg, x="segment", y="gunluk_ortalama_fatura", color="hava_durumu", barmode="group",
                       title="Segmente göre günlük fatura",
                       category_orders={"segment": list(SEGMENT_RENK)},
                       labels={"segment": "", "gunluk_ortalama_fatura": "", "hava_durumu": "Hava"}))
        with h2:
            ciz(px.scatter(gunler, x="sicaklik", y="fatura_sayisi", color="hava_durumu",
                           title="Sıcaklık ve fatura sayısı",
                           labels={"sicaklik": "Sıcaklık (°C)", "fatura_sayisi": "Fatura", "hava_durumu": "Hava"}))
        st.caption("Hava verisi Londra'ya aittir, satışlar İngiltere müşterilerinindir. "
                   "Grafikler ilişki gösterir, havanın satışa sebep olduğunu kanıtlamaz.")

with liste_s:
    f1, f2, f3 = st.columns(3)
    seg = f1.multiselect("Segment", list(SEGMENT_RENK), default=list(SEGMENT_RENK), key="liste_seg")
    risk = f2.multiselect("Risk grubu", ["Düşük", "Orta", "Yüksek"], default=["Yüksek"])
    ara = f3.text_input("Müşteri numarası ara")
    t = df[df["segment"].isin(seg) & df["risk_grubu"].isin(risk)]
    if ara:
        t = df[df["musteri_id"].astype(str).str.contains(ara.strip(), regex=False)]
    kartlar([("Listelenen müşteri", sayi(len(t))), ("Toplam harcamaları", f"£{sayi(t['monetary'].sum())}")])
    t = t.sort_values("churn_olasiligi", ascending=False)
    st.dataframe(
        t[["musteri_id", "segment", "churn_olasiligi", "risk_grubu", "recency_gun", "frequency", "monetary"]],
        hide_index=True, height=480,
        column_config={
            "musteri_id": st.column_config.NumberColumn("Müşteri no", format="%d"),
            "segment": "Segment",
            "churn_olasiligi": st.column_config.ProgressColumn("Kayıp olasılığı", min_value=0, max_value=1,
                                                               format="percent"),
            "risk_grubu": "Risk",
            "recency_gun": "Gün (son alışveriş)",
            "frequency": "Fatura",
            "monetary": st.column_config.NumberColumn("Harcama (£)", format="%.0f"),
        })
    st.download_button("Listeyi CSV olarak indir", t.to_csv(index=False).encode("utf-8-sig"),
                       "riskli_musteriler.csv", "text/csv")
