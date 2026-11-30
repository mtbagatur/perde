"""Uzunluğu koruyan Türkçe sadeleştirme: dizinler özgün metinle aynı kalır."""

_TABLO = str.maketrans(
    "İIıŞşĞğÜüÖöÇçÂâÎîÛû",
    "iiissgguuooccaaiiuu",
)


def sade(s: str) -> str:
    """Küçük harf + Türkçe karakterleri ASCII'ye indir. len(sade(s)) == len(s)."""
    cikti = s.translate(_TABLO).lower()
    if len(cikti) != len(s):  # nadir Unicode büyük harfler uzunluğu değiştirebilir
        cikti = "".join((c.translate(_TABLO).lower() or c)[0] for c in s)
    return cikti
