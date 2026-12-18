import logging
from datetime import date, timedelta

logging.basicConfig(filename="logs/pipeline.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")

import extract, transform, load

d = date(2026, 11, 1)
while d <= date(2026, 11, 7):
    day = d.isoformat()
    extract.extract_day(day)
    silver = transform.build_silver(day)
    transform.build_gold(silver, day)
    n = load.load(day)
    print(day, "bitdi, gold cədvəlində cəmi:", n)
    d += timedelta(days=1)

print("Extract statistikası:", extract.stats)
extract.log.info("FINAL STATS %s", extract.stats)