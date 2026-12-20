import random
from datetime import date, timedelta

import pandas as pd

REGIONS = [f"99{kab:02d}{kec:02d}" for kab in range(1, 11) for kec in range(1, 6)]
BIRTH_START = date(1945, 1, 1)
BIRTH_END = date(2007, 12, 31)


def make_nik(region, dob, sex, serial):
    day = dob.day + (40 if sex == "F" else 0)
    return f"{region}{day:02d}{dob.month:02d}{dob.year % 100:02d}{serial:04d}"


def make_people(n, seed):
    rng = random.Random(seed)
    span = (BIRTH_END - BIRTH_START).days + 1
    people = {}
    while len(people) < n:
        region = rng.choice(REGIONS)
        sex = rng.choice("MF")
        dob = BIRTH_START + timedelta(days=rng.randrange(span))
        nik = make_nik(region, dob, sex, rng.randint(1, 9999))
        people.setdefault(nik, (nik, region, dob, sex))
    return pd.DataFrame(list(people.values()), columns=["nik", "region", "dob", "sex"])


def make_datasets(size=10_000, overlap=3_000, seed=2026):
    people = make_people(2 * size - overlap, seed)
    parts = {
        "RS_A": people.iloc[:size],
        "KAMPUS_B": people.iloc[size - overlap:],
    }
    out = {}
    for i, (name, main) in enumerate(parts.items()):
        rng = random.Random(seed + 1 + i)
        main = main.sample(frac=1, random_state=seed + i).reset_index(drop=True)
        rows = [nik for nik in main["nik"] for _ in range(rng.randint(0, 5))]
        rng.shuffle(rows)
        detail = pd.DataFrame({"event_id": range(len(rows)), "nik": rows})
        out[name] = (main, detail)
    return out
