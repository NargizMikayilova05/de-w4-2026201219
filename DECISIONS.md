\# Qərarlar



1\. Retry: 6 cəhd, eksponensial backoff (1s, 2s, 4s...) + jitter. Sabit gecikməni rədd etdim, çünki çox klient eyni anda təkrarlasa serveri yenə yükləyər. API xətası 24% olduğundan 6 cəhd səhifənin uğursuz olma ehtimalını çox azaldır.

2\. Idempotentlik: DuckDB-də (sensor, day) PRIMARY KEY + ON CONFLICT DO UPDATE. DELETE sonra INSERT üsulunu rədd etdim, çünki yarımçıq qalsa data itir.

3\. Partisiyalama: bronze/silver/gold qovluqları tarixə görə bölünür. Tək böyük fayl rədd edildi, çünki bir günü yenidən işlətmək yalnız həmin qovluğa toxunur.

