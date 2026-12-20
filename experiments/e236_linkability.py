from common import demo_key, save
from baselines import GcmEncryptor, hmac_hex, sha256_hex
from gen_data import make_datasets
from pseudonym import NikPseudonymizer

A, B = "RS_A", "KAMPUS_B"
KEY = demo_key("master")
ps = NikPseudonymizer(KEY)
gcm = GcmEncryptor(KEY)

METHODS = {
    "SHA-256": lambda nik, dataset: sha256_hex(nik),
    "HMAC, shared key": lambda nik, dataset: hmac_hex(KEY, nik),
    "HMAC, per-dataset key": lambda nik, dataset: hmac_hex(demo_key(dataset), nik),
    "AES-GCM, random nonce": lambda nik, dataset: gcm.encrypt(nik),
    "FF1, same tweak": lambda nik, dataset: ps.full(nik, "SHARED"),
    "FF1 mode A, per-dataset tweak": ps.full,
    "FF1 mode B, per-dataset tweak": ps.region,
}

QUASI_IDENTIFIERS = {
    "full birth date + sex + region": lambda row: (row.dob, row.sex, row.region),
    "birth year + sex + region": lambda row: (row.dob.year, row.sex, row.region),
    "birth year + sex": lambda row: (row.dob.year, row.sex),
}


def internal_join(data):
    rows = []
    for method, protect in METHODS.items():
        for dataset, (main_table, detail) in data.items():
            index = {}
            for nik in main_table["nik"]:
                index.setdefault(protect(nik, dataset), []).append(nik)
            correct = sum(index.get(protect(nik, dataset)) == [nik] for nik in detail["nik"])
            rows.append({
                "method": method,
                "dataset": dataset,
                "detail_rows": len(detail),
                "joined_correctly": correct,
                "pct": 100 * correct / len(detail),
            })
    return rows


def unique_keys(keys, niks):
    owner = {}
    for key, nik in zip(keys, niks):
        owner[key] = None if key in owner else nik
    return {key: nik for key, nik in owner.items() if nik is not None}


def link(keys_a, niks_a, keys_b, niks_b):
    common = len(set(niks_a) & set(niks_b))
    unique_a = unique_keys(keys_a, niks_a)
    unique_b = unique_keys(keys_b, niks_b)
    shared = unique_a.keys() & unique_b.keys()
    correct = sum(unique_a[key] == unique_b[key] for key in shared)
    return {
        "common_people": common,
        "links_claimed": len(shared),
        "links_correct": correct,
        "recall_pct": 100 * correct / common,
        "precision_pct": 100 * correct / len(shared) if shared else None,
    }


def link_by_pseudonym(niks_a, niks_b):
    rows = []
    for method, protect in METHODS.items():
        keys_a = [protect(nik, A) for nik in niks_a]
        keys_b = [protect(nik, B) for nik in niks_b]
        rows.append({"method": method, **link(keys_a, niks_a, keys_b, niks_b)})
    return rows


def link_by_quasi_identifiers(people_a, people_b):
    rows = []
    for columns, key in QUASI_IDENTIFIERS.items():
        keys_a = [key(row) for row in people_a.itertuples()]
        keys_b = [key(row) for row in people_b.itertuples()]
        rows.append({"columns": columns, **link(keys_a, people_a["nik"], keys_b, people_b["nik"])})
    return rows


def relink(niks_a, niks_b):
    owner_b = {ps.full(nik, B): nik for nik in niks_b}
    converted = {ps.relink(ps.full(nik, A), A, B): nik for nik in niks_a}
    matched = [(nik, owner_b[p]) for p, nik in converted.items() if p in owner_b]
    return {
        "converted": len(converted),
        "converted_correctly": sum(p == ps.full(nik, B) for p, nik in converted.items()),
        "common_people": len(set(niks_a) & set(niks_b)),
        "matched": len(matched),
        "matched_correctly": sum(a == b for a, b in matched),
    }


def main():
    data = make_datasets()
    people_a, people_b = data[A][0], data[B][0]
    niks_a, niks_b = people_a["nik"], people_b["nik"]
    save(internal_join(data), "e2_internal_join.csv")
    save(link_by_pseudonym(niks_a, niks_b), "e3_linkability.csv")
    save(link_by_quasi_identifiers(people_a, people_b), "e3b_quasi_identifiers.csv")
    save([relink(niks_a, niks_b)], "e6_relinking.csv")


if __name__ == "__main__":
    main()
