select
    fatura_no,
    max(musteri_id)             as musteri_id,
    max(ulke)                   as ulke,
    min(satis_tarihi)           as fatura_tarihi,
    sum(adet)                   as toplam_adet,
    round(sum(satir_tutari), 2) as fatura_tutari
from {{ ref('fct_satis') }}
group by fatura_no
