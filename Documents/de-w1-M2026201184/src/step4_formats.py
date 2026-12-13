import os, sys, time, statistics
import pandas as pd

csv_path = sys.argv[1]

# 1) CSV-ni oxu, amount-u təmizlə
df = pd.read_csv(csv_path, dtype={"amount": str})
df["amount"] = pd.to_numeric(df["amount"].str.replace(",", ".", regex=False))
print("sətir sayı:", len(df), "| amount tipi:", df["amount"].dtype)

def median3(fn):
    ts = []
    for _ in range(3):
        t = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t)
    return statistics.median(ts)

# 2) Hər format: (fayl, yaz, tam oxu, yalnız amount oxu)
formats = {
    "jsonl": (
        "out.jsonl",
        lambda: df.to_json("out.jsonl", orient="records", lines=True, force_ascii=False),
        lambda: pd.read_json("out.jsonl", lines=True),
        lambda: pd.read_json("out.jsonl", lines=True)["amount"],
    ),
    "parquet_snappy": (
        "out_snappy.parquet",
        lambda: df.to_parquet("out_snappy.parquet", compression="snappy"),
        lambda: pd.read_parquet("out_snappy.parquet"),
        lambda: pd.read_parquet("out_snappy.parquet", columns=["amount"]),
    ),
    "parquet_zstd": (
        "out_zstd.parquet",
        lambda: df.to_parquet("out_zstd.parquet", compression="zstd"),
        lambda: pd.read_parquet("out_zstd.parquet"),
        lambda: pd.read_parquet("out_zstd.parquet", columns=["amount"]),
    ),
}

print(f"CSV ölçüsü: {os.path.getsize(csv_path)/1e6:.1f} MB")
print("format | ölçü MB | yazma s | tam oxu s | amount oxu s")
for name, (path, write, read_all, read_amt) in formats.items():
    w = median3(write)                      # yazma 3 dəfə (fayl üzərinə yazılır)
    size = os.path.getsize(path) / 1e6
    ra = median3(read_all)
    rc = median3(read_amt)
    print(f"{name} | {size:.1f} | {w:.2f} | {ra:.2f} | {rc:.2f}")