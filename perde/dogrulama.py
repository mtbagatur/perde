"""Türk kimlik ve finans numaraları için kontrol hanesi doğrulamaları."""


def rakamlar(s: str) -> str:
    return "".join(c for c in s if c.isdigit())


def tckn_gecerli(s: str) -> bool:
    d = rakamlar(s)
    if len(d) != 11 or d[0] == "0":
        return False
    n = [int(c) for c in d]
    d10 = ((sum(n[0:9:2]) * 7) - sum(n[1:8:2])) % 10
    d11 = sum(n[:10]) % 10
    return n[9] == d10 and n[10] == d11


def vkn_gecerli(s: str) -> bool:
    d = rakamlar(s)
    if len(d) != 10:
        return False
    n = [int(c) for c in d]
    toplam = 0
    for i in range(9):
        t = (n[i] + (9 - i)) % 10
        v = (t * 2 ** (9 - i)) % 9
        if t != 0 and v == 0:
            v = 9
        toplam += v
    return (10 - toplam % 10) % 10 == n[9]


def iban_gecerli(s: str) -> bool:
    t = "".join(c for c in s if c.isalnum()).upper()
    if not (t.startswith("TR") and len(t) == 26 and t[2:].isdigit()):
        return False
    yeni = t[4:] + t[:4]
    sayi = "".join(str(int(c, 36)) for c in yeni)
    return int(sayi) % 97 == 1


def luhn_gecerli(s: str) -> bool:
    d = rakamlar(s)
    if not 13 <= len(d) <= 19:
        return False
    toplam = 0
    for i, c in enumerate(reversed(d)):
        k = int(c)
        if i % 2:
            k *= 2
            if k > 9:
                k -= 9
        toplam += k
    return toplam % 10 == 0
