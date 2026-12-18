import glob, json, logging, os, sys
import pandas as pd

log = logging.getLogger("transform")


def build_silver(day):
    rows = []
    for path in sorted(glob.glob(os.path.join("bronze", day, "page_*.json"))):
        with open(path, encoding="utf-8") as f:
            rows.extend(json.load(f)["items"])
    df = pd.DataFrame(rows)
    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = df["temp_c"].astype("float64")
    df["pm25"] = df["pm25"].astype("float64")
    df["sensor"] = df["sensor"].astype("string")
    df["city"] = df["city"].astype("string")
    df = df.drop_duplicates(subset=["sensor", "ts"])
    os.makedirs(os.path.join("silver", day), exist_ok=True)
    out = os.path.join("silver", day, "readings.parquet")
    df.to_parquet(out, index=False)
    log.info("day=%s silver: %s sətir -> %s", day, len(df), out)
    return df


def build_gold(df, day):
    df = df.copy()
    df["day"] = df["ts"].dt.date
    df["high_pm"] = (df["pm25"] > 35).astype(int)
    gold = (
        df.groupby(["sensor", "day"])
        .agg(avg_temp=("temp_c", "mean"),
             max_pm25=("pm25", "max"),
             high_pm_hours=("high_pm", "sum"))
        .reset_index()
    )
    gold["avg_temp"] = gold["avg_temp"].round(2)
    os.makedirs(os.path.join("gold", day), exist_ok=True)
    out = os.path.join("gold", day, "gold.parquet")
    gold.to_parquet(out, index=False)
    log.info("day=%s gold: %s sətir -> %s", day, len(gold), out)
    return gold


if __name__ == "__main__":
    logging.basicConfig(filename="logs/pipeline.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-03"
    silver = build_silver(day)
    gold = build_gold(silver, day)
    print(silver.dtypes)
    print(gold)