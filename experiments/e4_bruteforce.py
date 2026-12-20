import time
from datetime import date, timedelta
from hashlib import sha256
from multiprocessing import Pool

from common import demo_key, save
from baselines import hmac_hex, sha256_hex
from gen_data import make_datasets, make_nik
from pseudonym import NikPseudonymizer

BIRTH_START = date(1940, 1, 1)
BIRTH_END = date(2010, 12, 31)
SERIALS = [f"{s:04d}".encode() for s in range(1, 10_000)]
WORKERS = 8
CHUNK = 250


def result(scenario, method, targets, candidates, recovered, seconds):
    return {
        "scenario": scenario,
        "method": method,
        "targets": targets,
        "candidates": candidates,
        "recovered": recovered,
        "recovered_pct": 100 * recovered / targets,
        "total_seconds": seconds,
        "seconds_per_target": seconds / targets,
    }


def search_serial(prefix, target, guess):
    for serial in SERIALS:
        candidate = prefix + serial.decode()
        if guess(candidate) == target:
            return candidate
    return None


def attack_known_person(method, people, protect, guess):
    recovered = 0
    start = time.perf_counter()
    for nik, region, dob, sex in people:
        prefix = make_nik(region, dob, sex, 0)[:12]
        recovered += search_serial(prefix, protect(nik), guess) == nik
    seconds = time.perf_counter() - start
    scenario = "S1 region+birth date+sex known"
    return result(scenario, method, len(people), len(SERIALS), recovered, seconds)


def scan(args):
    prefixes, targets = args
    found = {}
    for prefix in prefixes:
        base = prefix.encode()
        for serial in SERIALS:
            digest = sha256(base + serial).digest()
            if digest in targets:
                found[digest] = (base + serial).decode()
    return found


def attack_known_region(people):
    region = people[0][1]
    victims = {person[0] for person in people if person[1] == region}
    targets = frozenset(sha256(nik.encode()).digest() for nik in victims)

    days = [BIRTH_START + timedelta(days=i) for i in range((BIRTH_END - BIRTH_START).days + 1)]
    prefixes = list(dict.fromkeys(make_nik(region, day, sex, 0)[:12] for day in days for sex in "MF"))
    chunks = [(prefixes[i:i + CHUNK], targets) for i in range(0, len(prefixes), CHUNK)]

    found = {}
    start = time.perf_counter()
    with Pool(WORKERS) as pool:
        for part in pool.imap_unordered(scan, chunks):
            found.update(part)
    seconds = time.perf_counter() - start

    scenario = f"S2 region known ({WORKERS} processes)"
    candidates = len(prefixes) * len(SERIALS)
    recovered = len(set(found.values()) & victims)
    return result(scenario, "SHA-256", len(victims), candidates, recovered, seconds)


def main():
    people = list(make_datasets()["RS_A"][0].itertuples(index=False, name=None))
    key, wrong_key = demo_key("master"), demo_key("attacker guess")
    ps, wrong_ps = NikPseudonymizer(key), NikPseudonymizer(wrong_key)
    rows = [
        attack_known_person("SHA-256", people[:200], sha256_hex, sha256_hex),
        attack_known_person(
            "HMAC (guessed key)",
            people[:200],
            lambda nik: hmac_hex(key, nik),
            lambda nik: hmac_hex(wrong_key, nik),
        ),
        attack_known_person(
            "FF1 (guessed key)",
            people[:20],
            lambda nik: ps.full(nik, "RS_A"),
            lambda nik: wrong_ps.full(nik, "RS_A"),
        ),
        attack_known_region(people),
    ]
    save(rows, "e4_bruteforce.csv")


if __name__ == "__main__":
    main()
