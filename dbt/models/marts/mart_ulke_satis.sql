select
    ulke,
    count(*)                      as fatura_sayisi,
    count(distinct musteri_id)    as musteri_sayisi,
    round(sum(fatura_tutari), 2)  as ciro,
    round(avg(fatura_tutari), 2)  as ortalama_fatura
from {{ ref('int_fatura') }}
group by ulke
