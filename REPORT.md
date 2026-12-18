\# Həftə 4 Hesabat (ID 2026201219)



Şəhər: Şamaxı, 6 sensor (S35-1 ... S35-6), API xəta ehtimalı 24%.

Bir gün 8 səhifədir (6 sensor x 24 saat = 144 sətir, per\_page=20).



\## Log statistikası (logs/pipeline.log, sətir 128, 2026-11-01..07 üçün bir run)

\- Cəmi sorğu: 79

\- 429 sayı: 5

\- 503 sayı: 11

\- Təkrar cəhd: 16 (5 + 11)

\- Ən uzun gözləmə: 2,81 san



Sorğuların bölgüsü: 7 gün x 8 səhifə = 56 uğurlu sorğu, 7 gün üçün boş 9-cu səhifə yoxlaması = 7 sorğu, 16 təkrar cəhd. Cəmi 56 + 7 + 16 = 79.

Ən uzun gözləmə 429 cavabındakı Retry-After (2 san) və jitter-dən yaranıb.



\## Idempotentlik

Eyni gün (2026-11-03) iki dəfə yükləndi, COUNT(\*) hər iki dəfə 6 oldu. Upsert (sensor, day) açarı ilə ON CONFLICT DO UPDATE edir. 7 günlük yükləmədən sonra gold\_readings cədvəlində 42 sətir var (7 gün x 6 sensor).



\## PM2.5 həddini (35) ən çox aşan

Sensor S35-5, gün 2026-11-04: 9 saat həddi aşıb (ən çox).

İkinci: S35-1, 2026-11-04 (8 saat, max PM2.5 = 61,0, bu, ən yüksək pik dəyərdir).

Üçüncü: S35-4, 2026-11-02 (8 saat, max PM2.5 = 59,8).



\## Öyrəndiklərim

\- curl.exe -i ilə cavabın status kodunu və başlıqlarını gördüm (məsələn 429-da Retry-After: 2).

\- mock\_api\_w4.py kodunu oxuyub API-nin xətanı necə təsadüfi yaratdığını başa düşdüm.

