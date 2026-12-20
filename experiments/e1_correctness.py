from datetime import date

from common import demo_key, save
from gen_data import make_people
from pseudonym import NikPseudonymizer

N = 100_000
DATASET = "RS_A"


def has_valid_date(nik):
    day, month, year = int(nik[6:8]), int(nik[8:10]), int(nik[10:12])
    if day > 40:
        day -= 40
    try:
        date(1900 + year, month, day)
    except ValueError:
        return False
    return True


def evaluate(mode, niks, encrypt, decrypt):
    out = [encrypt(nik, DATASET) for nik in niks]
    return {
        "mode": mode,
        "n": N,
        "roundtrip_ok": sum(decrypt(p, DATASET) == nik for p, nik in zip(out, niks)),
        "format_ok": sum(len(p) == 16 and p.isdigit() for p in out),
        "collisions": N - len(set(out)),
        "unchanged": sum(p == nik for p, nik in zip(out, niks)),
        "leading_zero_pct": 100 * sum(p[0] == "0" for p in out) / N,
        "date_field_valid_pct": 100 * sum(map(has_valid_date, out)) / N,
    }


def main():
    niks = make_people(N, seed=1)["nik"].tolist()
    ps = NikPseudonymizer(demo_key("master"))
    rows = [
        evaluate("A (full)", niks, ps.full, ps.full_inv),
        evaluate("B (region kept)", niks, ps.region, ps.region_inv),
    ]
    save(rows, "e1_correctness.csv")


if __name__ == "__main__":
    main()
