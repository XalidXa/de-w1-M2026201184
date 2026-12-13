import csv, sys, tracemalloc, time
from collections import defaultdict

def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)

def main(path):
    tracemalloc.start()
    t0 = time.perf_counter()
    totals = defaultdict(float)
    comma_rows = 0
    unparsable = 0
    total_rows = 0
    for r in read_rows(path):
        total_rows += 1
        raw = r["amount"]
        try:
            amt = float(raw)
        except ValueError:
            try:
                amt = float(raw.replace(",", "."))
                comma_rows += 1
            except ValueError:
                unparsable += 1
                continue
        totals[(r["category"], r["store"])] += amt
    cur, peak = tracemalloc.get_traced_memory()
    print(f"cəmi sətir: {total_rows}")
    print(f"vergüllü (düzəldilən): {comma_rows}, tam pozuq: {unparsable}")
    print(f"vaxt: {time.perf_counter()-t0:.2f}s, peak yaddaş: {peak/1e6:.2f} MB")
    print(f"qrup sayı: {len(totals)}")
    for k in sorted(totals):
        print(k, round(totals[k], 2))

if __name__ == "__main__":
    main(sys.argv[1])