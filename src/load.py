import logging, sys
import duckdb
import pandas as pd

DB = "warehouse.duckdb"
log = logging.getLogger("load")


def load(day):
    gold = pd.read_parquet(f"gold/{day}/gold.parquet")
    gold["sensor"] = gold["sensor"].astype(str)
    con = duckdb.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS gold_readings (
            sensor VARCHAR NOT NULL,
            day DATE NOT NULL,
            avg_temp DOUBLE,
            max_pm25 DOUBLE,
            high_pm_hours INTEGER,
            PRIMARY KEY (sensor, day)
        )
    """)
    con.register("g", gold)
    con.execute("""
        INSERT INTO gold_readings
        SELECT sensor, CAST(day AS DATE), avg_temp, max_pm25, high_pm_hours FROM g
        ON CONFLICT (sensor, day) DO UPDATE SET
            avg_temp = excluded.avg_temp,
            max_pm25 = excluded.max_pm25,
            high_pm_hours = excluded.high_pm_hours
    """)
    n = con.execute("SELECT COUNT(*) FROM gold_readings").fetchone()[0]
    log.info("day=%s load bitdi, cədvəldə cəmi %s sətir", day, n)
    con.close()
    return n


if __name__ == "__main__":
    logging.basicConfig(filename="logs/pipeline.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-03"
    print("COUNT(*) =", load(day))