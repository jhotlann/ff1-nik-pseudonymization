import json
import os
import platform
import statistics
import time

import cryptography
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from common import RESULTS, demo_key, save
from baselines import GcmEncryptor, hmac_hex, sha256_hex
from gen_data import make_people
from pseudonym import NikPseudonymizer

N = 20_000
REPEATS = 15
KEY = demo_key("master")
BLOCK = bytes(16)

ps = NikPseudonymizer(KEY)
gcm = GcmEncryptor(KEY)
aes = Cipher(algorithms.AES(KEY), modes.ECB()).encryptor().update


def twenty_aes_calls(_):
    for _ in range(20):
        aes(BLOCK)


def throughput(func, values):
    start = time.perf_counter()
    for value in values:
        func(value)
    return len(values) / (time.perf_counter() - start)


def measure(cases):
    for _, func, values in cases:
        throughput(func, values)
    rates = {name: [] for name, _, _ in cases}
    for _ in range(REPEATS):
        for name, func, values in cases:
            rates[name].append(throughput(func, values))
    return rates


def summarize(name, rates, output):
    mean = statistics.mean(rates)
    return {
        "method": name,
        "n": N,
        "repeats": REPEATS,
        "mean_per_s": mean,
        "sd_per_s": statistics.stdev(rates),
        "median_per_s": statistics.median(rates),
        "us_per_nik": 1e6 / mean,
        "stored_chars": len(output) if output else None,
    }


def save_environment():
    env = {
        "cpu": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "os": platform.platform(),
        "python": platform.python_version(),
        "cryptography": cryptography.__version__,
    }
    (RESULTS / "environment.json").write_text(json.dumps(env, indent=2))


def main():
    niks = make_people(N, seed=5)["nik"].tolist()
    pseudonyms = [ps.full(nik, "RS_A") for nik in niks]
    cases = [
        ("SHA-256", sha256_hex, niks),
        ("HMAC-SHA256", lambda nik: hmac_hex(KEY, nik), niks),
        ("AES-256-GCM", gcm.encrypt, niks),
        ("FF1 mode A, encrypt", lambda nik: ps.full(nik, "RS_A"), niks),
        ("FF1 mode A, decrypt", lambda p: ps.full_inv(p, "RS_A"), pseudonyms),
        ("FF1 mode B, encrypt", lambda nik: ps.region(nik, "RS_A"), niks),
        ("20 AES calls only (reference)", twenty_aes_calls, niks),
    ]
    rates = measure(cases)
    rows = [summarize(name, rates[name], func(values[0])) for name, func, values in cases]
    save(rows, "e5_performance.csv")
    save_environment()


if __name__ == "__main__":
    main()
