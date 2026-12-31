with gun_sayisi as (
    select hava_durumu, count(*) as gun
    from {{ ref('mart_hava_satis') }}
    group by hava_durumu
),

segment_fatura as (
    select r.segment, h.hava_durumu, count(*) as fatura_sayisi
    from {{ ref('int_fatura') }} f
    join {{ ref('mart_musteri_rfm') }} r on f.musteri_id = r.musteri_id
    join {{ ref('stg_hava') }} h on f.fatura_tarihi = h.tarih
    where f.ulke = 'United Kingdom'
    group by r.segment, h.hava_durumu
)

select
    s.segment,
    s.hava_durumu,
    s.fatura_sayisi,
    g.gun                                    as gun_sayisi,
    round(s.fatura_sayisi * 1.0 / g.gun, 2)  as gunluk_ortalama_fatura
from segment_fatura s
join gun_sayisi g on s.hava_durumu = g.hava_durumu
