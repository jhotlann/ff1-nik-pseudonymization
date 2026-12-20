from ff1 import FF1


class NikPseudonymizer:
    def __init__(self, key: bytes):
        if len(key) != 32:
            raise ValueError("key must be 256 bits")
        self._ff1 = FF1(key, 10)

    @staticmethod
    def _check(nik):
        if len(nik) != 16 or not (nik.isascii() and nik.isdigit()):
            raise ValueError("NIK must be 16 digits")

    @staticmethod
    def _tweak_a(dataset):
        return f"A|{dataset}".encode()

    @staticmethod
    def _tweak_b(dataset, region):
        return f"B|{region}|{dataset}".encode()

    def full(self, nik, dataset):
        self._check(nik)
        return self._ff1.encrypt(nik, self._tweak_a(dataset))

    def full_inv(self, p, dataset):
        self._check(p)
        return self._ff1.decrypt(p, self._tweak_a(dataset))

    def region(self, nik, dataset):
        self._check(nik)
        return nik[:6] + self._ff1.encrypt(nik[6:], self._tweak_b(dataset, nik[:6]))

    def region_inv(self, p, dataset):
        self._check(p)
        return p[:6] + self._ff1.decrypt(p[6:], self._tweak_b(dataset, p[:6]))

    def relink(self, p, source, target):
        return self.full(self.full_inv(p, source), target)
