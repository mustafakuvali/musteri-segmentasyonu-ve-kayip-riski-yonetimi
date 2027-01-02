# Müşteri Segmentasyonu ve Kayıp (Churn) Riski Yönetimi

YBS305 İş Zekâsı ve Veri Madenciliği · Dönem Projesi · Bölüm 1 ve 2
Grup üyeleri: (Alperen DİNÇ, Mustafa Selim KUVALİ, Yunus Emre DENİZ)

**Canlı uygulama:** https://musteri-segmentasyonu-ve-kayip-riski-yonetimi-emb3xqxypj2s4eef.streamlit.app

## İş sorusu
Online Retail II müşterilerini RFM davranışına göre segmentlere ayırarak,
önümüzdeki 90 günde alışveriş yapmama (kayıp) riski yüksek müşterileri tespit etmek
ve her segment için farklı bir elde tutma aksiyonu önermek.

## Churn (kayıp) tanımı
Perakendede abonelik olmadığı için kayıp davranıştan türetilir.
Takvim 9 Eylül 2011'de (kesme tarihi) dondurulur. O tarihe kadarki alışverişlerden
RFM hesaplanır. Müşteri, kesme tarihinden sonraki 90 gün içinde hiç alışveriş
yapmadıysa churn_flag = 1 olur. Bu yöntem, Bölüm 2'deki modelde veri sızıntısını önler.

## Veri kaynakları
1. **Online Retail II** (UCI Machine Learning Repository), Chen, D. (2012),
   CC BY 4.0. UK merkezli online perakendecinin 01.12.2009 - 09.12.2011 arası
   işlemleri. https://archive.ics.uci.edu/dataset/502/online+retail+ii
2. **UK resmi tatil takvimi** (dış kaynak), https://www.gov.uk/bank-holidays.json
3. **Londra günlük hava durumu** (dış kaynak), Open-Meteo, https://open-meteo.com

## Veri temizleme kuralları (stg_satis)
Ham veride 1.067.371 satır vardı, temizlik sonrası 805.549 satır kaldı.
Atılanlar:
- Müşteri numarası boş satırlar (müşteri analizine girmez)
- İptal/iade faturaları (fatura numarası "C" ile başlar)
- Adedi 0 veya negatif satırlar
- Birim fiyatı 0 veya negatif satırlar

## Veri sınırlılıkları
- Veri 2009-2011 dönemine ait ve tek bir şirkete ait.
- Müşterilerin çoğu bireysel değil toptancıdır.
- Müşteri numarası boş satırlar (yaklaşık %23) analiz dışında kalmıştır.
- Hava verisi yalnızca Londra'ya ait, tüm İngiltere için yaklaşık bir değerdir.
- Kişisel veri içermez, müşteriler yalnızca anonim numarayla temsil edilir (KVKK uyumu).

---

# Bölüm 1: Veri, dbt ve Dashboard

## dbt Akış Şeması
Veri, ham dosyalardan staging modellerine, oradan mart tablolarına akar.
Her modelin açıklaması ve testleri `dbt docs generate` ile üretilen dokümantasyonda görülebilir.

![dbt akış şeması](dbt_lineage.png)

## dbt Testleri
Projede 13 model ve toplam 33 test var:
- **30 genel (generic) test:** `not_null`, `unique`, `accepted_values` ve `relationships` (satışlardaki müşteri numaralarının müşteri tablosunda bulunması).
- **3 özel (singular) SQL testi** (`dbt/tests/`): segmentlerdeki müşteri toplamı RFM tablosuyla aynı mı, RFM değerleri geçerli mi, satır tutarları pozitif mi.

Çalıştırma: `cd dbt` ardından `dbt test --profiles-dir .`

## Dashboard
![Dashboard](dashboard.png)
![Dashboard 2](dashboard2.png)

## Temel bulgular
- Analizdeki 5.281 müşterinin yaklaşık %57'si kesme tarihinden sonraki 90 günde geri dönmedi.
- Segmentlere göre churn oranı: Kaybedilmiş %82,0, Risk Altında %62,5,
  Potansiyel %56,7, Şampiyon %28,8.
- Öneri: Risk Altında segmentine kişiye özel kampanya, Kaybedilmiş segmentine
  düşük maliyetli geri kazanım e-postası, Şampiyonlara sadakat programı.

---

# Bölüm 2: Kayıp Tahmin Modeli ve Web Uygulaması

## Web uygulaması
- **Tahmin al:** müşteri bilgisi girilir, kayıp olasılığı ve önerilen aksiyon gösterilir.
- **Dashboard:** segment ve ülke filtresiyle değişen etkileşimli grafikler.
- **Hava durumu:** yağışlı ve yağışsız günlerde fatura sayıları, segment ve sıcaklık grafikleri.
- **Müşteri listesi:** riske göre sıralı, aranabilir ve CSV olarak indirilebilir liste.

## Model sonuçları
Test verisindeki (1.057 müşteri) sonuçlar:

| Model | ROC-AUC | PR-AUC |
|---|---|---|
| Lojistik Regresyon (seçilen) | 0.770 | 0.801 |
| Random Forest | 0.758 | 0.790 |
| Gradient Boosting | 0.750 | 0.783 |

Karşılaştırma için sadece son alışverişten geçen süreye (recency) bakan basit yöntemin ROC-AUC değeri 0.747'dir.

![ROC eğrileri](data/roc_egrileri.png)

## Model Kartı

**Amaç:** Alışverişi bırakma riski olan müşterileri bulup kampanyaları onlara yönlendirmek.

**Veri:** UCI Online Retail II, 5.281 müşteri. Kayıp: 9 Eylül 2011'den sonraki 90 günde alışveriş yapmamak (yaklaşık %57).

**Özellikler:** Son alışverişten geçen gün, fatura sayısı, toplam harcama (log), ortalama fatura tutarı, İngiltere'de olup olmaması.

**Model:** Lojistik Regresyon. Verinin %80'i eğitim, %20'si test. Uygulamadaki model tüm müşterilerle eğitilir.

**Başarı:** ROC-AUC 0.770, PR-AUC 0.801, doğruluk 0.69.

| | Tahmin: Kaldı | Tahmin: Kayıp |
|---|---|---|
| Gerçek: Kaldı | 324 | 134 |
| Gerçek: Kayıp | 189 | 410 |

**Yorum:** Model gerçekten kaybedilen her 100 müşterinin yaklaşık 68'ini yakalıyor. "Kayıp" dediği her 100 müşterinin yaklaşık 75'i gerçekten kayıp. En etkili bilgiler son alışverişten geçen süre ve toplam harcama.

**Sınırlılıklar:**
- Veri eski (2009–2011) ve tek bir şirkete ait.
- Model, sadece son alışveriş süresine bakan basit yöntemden (0.747) az farkla iyi.
- Olasılıklar kesin değil, müşterileri risk sırasına dizmek için kullanılmalı.

**Etik:** Müşteriler sadece numarayla tutulur, isim yoktur. Tahminler kampanya için kullanılmalı, müşteriye hizmeti kısıtlamak için kullanılmamalı.

---

# Kurulum ve Proje Yapısı

## Araç tercihleri
DuckDB (kurulumsuz yerel veri ambarı), dbt Core + dbt-duckdb (ETL ve test),
Power BI Desktop (görselleştirme), Parquet (Power BI'a aktarım, CSV'de Türkçe
ondalık ayracı sorun çıkarabildiği için), scikit-learn (model),
Streamlit ve Streamlit Community Cloud (ücretsiz canlı yayın).

## Proje yapısı
- `data/` : ham veri, dış kaynak dosyaları ve model çıktıları
- `dbt/models/staging/` : stg_satis, stg_tatil, stg_hava (temizleme)
- `dbt/models/intermediate/` : int_fatura (fatura başına tek satır)
- `dbt/models/marts/` : fct_satis, dim_musteri, mart_musteri_rfm, mart_segment_ozet, mart_aylik_satis, mart_hava_satis, mart_hava_segment, mart_urun_satis, mart_ulke_satis
- `dbt/models/schema.yml`, `dbt/models/marts/schema_marts.yml`, `dbt/models/marts/schema_yeni.yml`, `dbt/tests/` : dbt testleri (33 test)
- `scripts/` : prepare_data.py, prepare_tatil.py, prepare_hava.py, export_mart.py (veri hazırlama ve dışa aktarma)
- `notebooks/eda.ipynb` : keşifsel veri analizi (EDA)
- `model/churn_model.py` : churn tahmin modeli
- `app.py`, `.streamlit/config.toml`, `requirements.txt` : Streamlit web uygulaması
- `proje.pbix` : Power BI panosu
- `veri_sozlugu.md` : sütun açıklamaları

## Çalıştırma
1. Python 3.12 kurun, sanal ortam açın ve paketleri kurun:
```
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install dbt-duckdb pandas openpyxl duckdb requests
python -m pip install -r requirements.txt
```
2. UCI sitesinden `online_retail_II.xlsx` dosyasını indirip `data/` içine koyun.
3. Verileri hazırlayın:
```
python scripts/prepare_data.py
python scripts/prepare_tatil.py
python scripts/prepare_hava.py
```
4. dbt modellerini çalıştırın ve test edin:
```
cd dbt
dbt run --profiles-dir .
dbt test --profiles-dir .
dbt docs generate --profiles-dir .
```
5. Tabloları dışa aktarın ve proje klasörüne dönün:
```
python ..\scripts/export_mart.py
cd ..
```
6. Modeli ve web uygulamasını çalıştırın:
```
python model/churn_model.py
streamlit run app.py
```
7. `proje.pbix` dosyasını Power BI Desktop ile açın.

## Sık Karşılaşılan Sorunlar (Windows)

- **`py` komutu bulunamıyor:** Python'u python.org'dan kurarken
  "Add python.exe to PATH" kutucuğunu işaretleyin, sonra VS Code'u kapatıp açın.
  Sürüm olarak Python 3.12 kullanın.
- **`Activate.ps1` çalıştırılamıyor ("running scripts is disabled"):**
  Terminale şunu yazın, sonra tekrar deneyin:
  `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- **Excel dosyası repoda yok:** `online_retail_II.xlsx` dosyasını UCI sitesinden
  indirip `data/` klasörüne koyun, ardından `python scripts/prepare_data.py` çalıştırın.

Bölüm 1 kurulum adımları temiz bir Windows bilgisayarında repo baştan kurularak test edilmiştir.
`dbt run` ve `dbt test` hatasız çalışmıştır.

---

# Ekip ve Görev Dağılımı

## Bölüm 1

Proje Google Meet üzerinden ortak yürütülmüştür. Üç üye de hattın adımlarını (veri hazırlama, dbt, dashboard) kendi bilgisayarında uygulayıp çalıştırarak doğrulamıştır. Kod GitHub'a ağırlıklı olarak repo sahibi hesabından gönderildiği için commit geçmişinde bu hesap öne çıkmaktadır. Sorumluluk alanları ekip içinde aşağıdaki gibi paylaşılmıştır.

| Üye | Öğrenci No | GitHub | Sorumluluk alanı |
|---|---|---|---|
| Mustafa Selim Kuvali | 030424021 | [mustafakuvali](https://github.com/mustafakuvali) | dbt hattı (7 model, 22 test, dbt docs), Power BI dashboard, repo yönetimi |
| Alperen Dinç | 030424037 | [alpeerendnc](https://github.com/alpeerendnc) | Model çalışması (`model/churn_model.py`, Bölüm 2 başlangıcı), README ve veri sözlüğü |
| Yunus Emre Deniz | 030424038 | [yunusedeniz3403](https://github.com/yunusedeniz3403) | Veri toplama ve hazırlama (Online Retail II, UK tatil takvimi), EDA notebook, temiz kurulum testi ve sorun giderme dokümantasyonu |

## Bölüm 2

Çalışma ekipçe, yapay zekâ desteğiyle yürütülmüştür. Her üye adımları kendi bilgisayarında uygulamıştır. Kod repo sahibinin hesabından gönderilmiştir.

| Üye | Sorumluluk alanı |
|---|---|
| Mustafa Selim Kuvali | Streamlit uygulaması ve canlı yayın |
| Alperen Dinç | Model başlangıç kodu ve 6 yeni dbt modeli |
| Yunus Emre Deniz | Model kartı ve hava durumu verisi |

---

# Kaynakça

**Veri kaynakları**
- Chen, D. (2012). *Online Retail II* [Veri seti]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D (CC BY 4.0)
- HM Government. (t.y.). *UK bank holidays* [Veri seti]. GOV.UK. https://www.gov.uk/bank-holidays (Erişim: 1 Kasım 2026)
- Open-Meteo. (t.y.). *Historical Weather API* [Veri seti]. https://open-meteo.com (CC BY 4.0, Erişim: Aralık 2026)

**Yöntem**
- Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. *Journal of Database Marketing & Customer Strategy Management, 19*(3), 197-208.

**Araç dokümantasyonları**
- dbt Labs. (t.y.). *dbt documentation*. https://docs.getdbt.com
- DuckDB. (t.y.). *DuckDB documentation*. https://duckdb.org/docs
- Microsoft. (t.y.). *Power BI Desktop documentation*. https://learn.microsoft.com/power-bi/

**Yapay zekâ desteği**
- Bu projede kod yazımı (model ve uygulama kodu dahil) ve adım adım açıklama için yapay zekâ asistanı (Claude, Anthropic) yardımcı olarak kullanılmıştır. Üretilen kodlar ekip tarafından çalıştırılmış ve test edilmiştir.
