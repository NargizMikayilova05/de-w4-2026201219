import json, logging, os, random, time
import requests

BASE = "http://localhost:8000/v1/readings"
MAX_RETRIES = 6
BASE_DELAY = 1.0
TIMEOUT = 5

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
)
log = logging.getLogger("extract")

# Hesabat üçün sayğaclar
stats = {"requests": 0, "429": 0, "503": 0, "retries": 0, "max_wait": 0.0}


def fetch_page(day, page):
    """Bir səhifəni retry ilə çəkir."""
    for attempt in range(1, MAX_RETRIES + 1):
        stats["requests"] += 1
        try:
            r = requests.get(
                BASE,
                params={"date": day, "page": page, "per_page": 20},
                timeout=TIMEOUT,
            )
        except requests.RequestException as e:
            wait = BASE_DELAY * 2 ** (attempt - 1) + random.uniform(0, 1)
            log.warning("day=%s page=%s attempt=%s network error %s, wait %.2fs",
                        day, page, attempt, e, wait)
            stats["retries"] += 1
            stats["max_wait"] = max(stats["max_wait"], wait)
            time.sleep(wait)
            continue

        if r.status_code == 200:
            log.info("day=%s page=%s attempt=%s status=200", day, page, attempt)
            return r.json()

        if r.status_code == 429:
            stats["429"] += 1
            wait = float(r.headers.get("Retry-After", 2)) + random.uniform(0, 1)
        elif r.status_code in (500, 502, 503, 504):
            if r.status_code == 503:
                stats["503"] += 1
            wait = BASE_DELAY * 2 ** (attempt - 1) + random.uniform(0, 1)
        else:
            # 4xx (429 xaric) təkrarlanmır: səhvdir
            log.error("day=%s page=%s status=%s, retry yoxdur", day, page, r.status_code)
            raise RuntimeError(f"Retry edilməyən status {r.status_code}")

        stats["retries"] += 1
        stats["max_wait"] = max(stats["max_wait"], wait)
        log.warning("day=%s page=%s attempt=%s status=%s, wait %.2fs",
                    day, page, attempt, r.status_code, wait)
        time.sleep(wait)

    raise RuntimeError(f"day={day} page={page}: {MAX_RETRIES} cəhddən sonra uğursuz")


def iter_pages(day):
    """Generator: boş səhifəyə qədər bütün səhifələri verir."""
    page = 1
    while True:
        data = fetch_page(day, page)
        if not data["items"]:
            break
        yield page, data
        page += 1


def extract_day(day):
    folder = os.path.join("bronze", day)
    os.makedirs(folder, exist_ok=True)
    n = 0
    for page, data in iter_pages(day):
        with open(os.path.join(folder, f"page_{page}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        n += len(data["items"])
    log.info("day=%s extract bitdi: %s sətir", day, n)
    return n


if __name__ == "__main__":
    import sys
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-03"
    total = extract_day(day)
    log.info("STATS %s", stats)
    print("Gün:", day, "| sətir:", total)
    print("Statistika:", stats)