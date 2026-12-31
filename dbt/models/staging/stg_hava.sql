select
    cast(tarih as date)              as tarih,
    try_cast(sicaklik as double)     as sicaklik,
    try_cast(yagis_mm as double)     as yagis_mm,
    case when try_cast(yagis_mm as double) >= 1 then 'Yagisli' else 'Yagissiz' end as hava_durumu
from read_csv('../data/uk_hava.csv', header=true, all_varchar=true)
