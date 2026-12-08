"""Kör set 5, ölçüt 3: sözlü TEL kaçağı. Girdi: koşunun JSON çıktısı ve set (yalnız koşudan sonra çalıştırılır).

Sözlü TEL: değerinde en az 3 sözlü rakam kelimesi geçen <TEL> varlığı.
Kaçak: tam yakalanmayan (kısmi dahil). Kullanım: python3 sozlu_tel.py sonuc.json set.jsonl
"""
import json
import re
import sys

_TR = str.maketrans("ıİIçÇğĞöÖşŞüÜ", "iiicCgGoOsSuU")
SOZ = set("sifir bir iki uc dort bes alti yedi sekiz dokuz on yirmi otuz kirk elli altmis yetmis seksen doksan yuz".split())


def sozlu(deger: str) -> bool:
    kelimeler = re.findall(r"[^\W\d_]+", deger.translate(_TR).lower())
    return sum(k in SOZ for k in kelimeler) >= 3


sonuc = json.load(open(sys.argv[1], encoding="utf-8"))
toplam = 0
for satir in open(sys.argv[2], encoding="utf-8"):
    if satir.strip():
        toplam += sum(sozlu(d) for d in re.findall(r"<TEL>(.*?)</TEL>", json.loads(satir)["text"], flags=re.S))
kacak = [k for k in sonuc["kacanlar"] if k["tur"] == "TEL" and sozlu(k["deger"])]
print(f"Sözlü TEL: {toplam} varlık, kaçak (tam yakalanmayan) {len(kacak)}")
for k in kacak:
    print("  ", k["id"], k["durum"], repr(k["acikta"]))
