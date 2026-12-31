select
    urun_kodu,
    max(urun_adi)               as urun_adi,
    sum(adet)                   as toplam_adet,
    count(distinct musteri_id)  as musteri_sayisi,
    round(sum(satir_tutari), 2) as ciro
from {{ ref('fct_satis') }}
where regexp_matches(urun_kodu, '^[0-9]{5}')
group by urun_kodu
