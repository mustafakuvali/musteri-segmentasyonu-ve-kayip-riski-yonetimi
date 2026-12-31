select
    h.tarih,
    h.sicaklik,
    h.yagis_mm,
    h.hava_durumu,
    count(*)                        as fatura_sayisi,
    count(distinct f.musteri_id)    as musteri_sayisi,
    round(sum(f.fatura_tutari), 2)  as ciro
from {{ ref('int_fatura') }} f
join {{ ref('stg_hava') }} h on f.fatura_tarihi = h.tarih
where f.ulke = 'United Kingdom'
group by h.tarih, h.sicaklik, h.yagis_mm, h.hava_durumu
