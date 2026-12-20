from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"
MIN_DOMAIN = 1_000_000


def _to_str(x, radix, m):
    if radix == 10:
        return str(x).zfill(m)
    out = []
    for _ in range(m):
        x, r = divmod(x, radix)
        out.append(ALPHABET[r])
    return "".join(reversed(out))


class FF1:
    def __init__(self, key: bytes, radix: int = 10):
        if not 2 <= radix <= 36:
            raise ValueError("radix must be between 2 and 36")
        self.radix = radix
        self._symbols = set(ALPHABET[:radix])
        self._aes = Cipher(algorithms.AES(key), modes.ECB()).encryptor().update

    def _prf(self, data):
        y = 0
        for i in range(0, len(data), 16):
            block = y ^ int.from_bytes(data[i:i + 16], "big")
            y = int.from_bytes(self._aes(block.to_bytes(16, "big")), "big")
        return y.to_bytes(16, "big")

    def _setup(self, x, tweak):
        n, t = len(x), len(tweak)
        if not set(x) <= self._symbols:
            raise ValueError("input contains symbols outside the radix")
        if n < 2 or self.radix ** n < MIN_DOMAIN:
            raise ValueError("domain is too small for FF1")
        u = n // 2
        v = n - u
        b = ((self.radix ** v - 1).bit_length() + 7) // 8
        d = 4 * ((b + 3) // 4) + 4
        p = bytes([1, 2, 1]) + self.radix.to_bytes(3, "big") + bytes([10, u % 256])
        p += n.to_bytes(4, "big") + t.to_bytes(4, "big")
        prefix = p + tweak + bytes((-t - b - 1) % 16)
        return u, v, b, d, prefix

    def _round(self, prefix, i, half, b, d):
        r = self._prf(prefix + bytes([i]) + half.to_bytes(b, "big"))
        s = r
        j = 1
        while len(s) < d:
            x = int.from_bytes(r, "big") ^ j
            s += self._aes(x.to_bytes(16, "big"))
            j += 1
        return int.from_bytes(s[:d], "big")

    def encrypt(self, x: str, tweak: bytes = b"") -> str:
        u, v, b, d, prefix = self._setup(x, tweak)
        mod = (self.radix ** u, self.radix ** v)
        A, B = int(x[:u], self.radix), int(x[u:], self.radix)
        for i in range(10):
            c = (A + self._round(prefix, i, B, b, d)) % mod[i % 2]
            A, B = B, c
        return _to_str(A, self.radix, u) + _to_str(B, self.radix, v)

    def decrypt(self, x: str, tweak: bytes = b"") -> str:
        u, v, b, d, prefix = self._setup(x, tweak)
        mod = (self.radix ** u, self.radix ** v)
        A, B = int(x[:u], self.radix), int(x[u:], self.radix)
        for i in reversed(range(10)):
            c = (B - self._round(prefix, i, A, b, d)) % mod[i % 2]
            A, B = c, A
        return _to_str(A, self.radix, u) + _to_str(B, self.radix, v)
