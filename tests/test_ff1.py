import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ff1 import FF1
from pseudonym import NikPseudonymizer

K = "2B7E151628AED2A6ABF7158809CF4F3C"
K192 = K + "EF4359D8D580AA4F"
K256 = K192 + "7F036D6F04FC6A94"
T1 = "39383736353433323130"
T2 = "3737373770717273373737"
D = "0123456789"
L = "0123456789abcdefghi"

NIST_SAMPLES = [
    (K, 10, "", D, "2433477484"),
    (K, 10, T1, D, "6124200773"),
    (K, 36, T2, L, "a9tv40mll9kdu509eum"),
    (K192, 10, "", D, "2830668132"),
    (K192, 10, T1, D, "2496655549"),
    (K192, 36, T2, L, "xbj3kv35jrawxv32ysr"),
    (K256, 10, "", D, "6657667009"),
    (K256, 10, T1, D, "1001623463"),
    (K256, 36, T2, L, "xs8a0azh2avyalyzuwd"),
]


class TestFF1(unittest.TestCase):
    def test_nist_vectors(self):
        for i, (k, radix, t, pt, ct) in enumerate(NIST_SAMPLES, 1):
            with self.subTest(sample=i):
                f = FF1(bytes.fromhex(k), radix)
                self.assertEqual(f.encrypt(pt, bytes.fromhex(t)), ct)
                self.assertEqual(f.decrypt(ct, bytes.fromhex(t)), pt)

    def test_bijective_on_smallest_domain(self):
        f = FF1(bytes.fromhex(K256))
        out = {f.encrypt(f"{i:06d}", b"t") for i in range(10 ** 6)}
        self.assertEqual(len(out), 10 ** 6)

    def test_rejects_bad_input(self):
        f = FF1(bytes.fromhex(K256))
        for bad in ("12345", "12345a7890", ""):
            with self.assertRaises(ValueError):
                f.encrypt(bad)

    def test_pseudonymizer(self):
        p = NikPseudonymizer(bytes.fromhex(K256))
        rng = random.Random(1)
        for _ in range(2000):
            nik = f"{rng.randrange(10 ** 16):016d}"
            a, b = p.full(nik, "RS_A"), p.region(nik, "RS_A")
            self.assertEqual(p.full_inv(a, "RS_A"), nik)
            self.assertEqual(p.region_inv(b, "RS_A"), nik)
            self.assertEqual(b[:6], nik[:6])
            self.assertEqual(p.relink(a, "RS_A", "KAMPUS_B"), p.full(nik, "KAMPUS_B"))


if __name__ == "__main__":
    unittest.main()
