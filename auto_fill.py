"""
Versi UJI untuk form pre-test milik sendiri.

Fitur tambahan:
  - KUNCI: kunci jawaban benar soal 1-15 (isi sendiri di bawah).
  - Kolom "akurasi" di CSV (0-100): peluang tiap soal dijawab benar.
    Soal yang "salah" diambil acak dari 3 opsi selain kunci.

Gunakan data uji fiktif saja (contoh: Uji Coba Satu, NIM 000000001),
lalu hapus respons percobaan di tab "Respons" setelah selesai.

Instalasi:  pip install requests
Jalankan :  python isi_pretest_uji.py
"""

import csv
import json
import random
import re
import time

import requests

# ====================== KONFIGURASI ======================
VIEW_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSfl9Jht9F2aUf9o-4KVdBkV5dDNB8BJKbrU7ryCiHzFx158ag/viewform"
)
POST_URL = VIEW_URL.replace("/viewform", "/formResponse")

# Kunci jawaban benar, urut soal 1-15. GANTI dengan kunci yang sebenarnya.
KUNCI = "CACDBCDBABACADB"

CSV_FILE = "data_uji.csv"       # kolom: nama,nim,akurasi
JEDA_MIN = 1.0
JEDA_MAX = 3.0
DRY_RUN = False                  # True = hanya tampilkan. Ubah ke False untuk kirim.
# =========================================================

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def ambil_struktur():
    html = requests.get(VIEW_URL, headers=HEADERS, timeout=20).text
    m = re.search(r"FB_PUBLIC_LOAD_DATA_\s*=\s*(.*?);\s*</script>", html, re.S)
    if not m:
        raise RuntimeError("Struktur form tidak ditemukan.")
    items = json.loads(m.group(1))[1][1]

    teks, pilihan = [], []
    for it in items:
        if len(it) < 5 or not it[4]:
            continue
        tipe, entry = it[3], it[4][0]
        entry_id = f"entry.{entry[0]}"
        if tipe in (0, 1):
            teks.append(entry_id)
        elif tipe in (2, 3):
            pilihan.append((entry_id, [o[0] for o in entry[1]]))
    return teks, pilihan


def opsi_dari_huruf(opsi_list, huruf):
    huruf = huruf.upper()
    for o in opsi_list:
        if o.strip().upper().startswith(huruf + "."):
            return o
    return opsi_list["ABCD".index(huruf)]


def susun_jawaban(akurasi):
    """Return string huruf jawaban sesuai peluang benar (akurasi 0-100)."""
    hasil = []
    for benar in KUNCI.upper():
        if random.random() * 100 < akurasi:
            hasil.append(benar)
        else:
            hasil.append(random.choice([h for h in "ABCD" if h != benar]))
    return "".join(hasil)


def bangun_payload(baris, teks_ids, pilihan):
    jawaban = re.sub(r"[^A-Da-d]", "", baris.get("jawaban", "") or "").upper()
    if len(jawaban) != len(pilihan):
        raise ValueError(
            f"{baris['nama']}: jawaban berisi {len(jawaban)} huruf, seharusnya {len(pilihan)}."
        )
    payload = {
        teks_ids[0]: baris["nama"].strip(),
        teks_ids[1]: baris["nim"].strip(),
    }
    for i, (entry_id, opsi) in enumerate(pilihan):
        payload[entry_id] = opsi_dari_huruf(opsi, jawaban[i])
    skor = sum(a == b for a, b in zip(jawaban, KUNCI.upper()))
    return payload, jawaban, skor


def kirim(payload):
    try:
        r = requests.post(
            POST_URL, data=payload,
            headers=dict(HEADERS, Referer=VIEW_URL), timeout=20,
        )
        teks = r.text
        sukses = r.status_code == 200 and (
            "freebirdFormviewerViewResponseConfirmContentContainer" in teks
            or "Jawaban Anda telah direkam" in teks
            or "Your response has been recorded" in teks
        )
        if not sukses:
            print(f"  Status HTTP: {r.status_code}")
            if "Login" in teks or "accounts.google.com" in r.url:
                print("  Form meminta login akun Google, tidak bisa dikirim lewat script ini.")
            elif "required" in teks.lower() or "wajib" in teks.lower():
                print("  Ada pertanyaan wajib yang belum terisi / format jawaban tidak cocok.")
        return sukses
    except requests.RequestException as e:
        print(f"  Error jaringan: {e}")
        return False


def main():
    teks_ids, pilihan = ambil_struktur()
    print(f"Terdeteksi: {len(teks_ids)} kolom teks, {len(pilihan)} soal pilihan ganda.")
    if len(teks_ids) < 2:
        raise RuntimeError("Kolom Nama/NIM tidak terdeteksi.")
    if len(KUNCI) != len(pilihan):
        raise ValueError(f"KUNCI berisi {len(KUNCI)} huruf, soal ada {len(pilihan)}.")

    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        data = list(csv.DictReader(f))

    berhasil = 0
    for n, baris in enumerate(data, 1):
        payload, jawaban, skor = bangun_payload(baris, teks_ids, pilihan)
        info = f"{baris['nama']} | jawaban {jawaban} | benar {skor}/{len(KUNCI)}"
        if DRY_RUN:
            print(f"[{n}/{len(data)}] (dry run) {info}")
            continue
        ok = kirim(payload)
        berhasil += ok
        print(f"[{n}/{len(data)}] {info} -> {'OK' if ok else 'GAGAL'}")
        time.sleep(random.uniform(JEDA_MIN, JEDA_MAX))

    if not DRY_RUN:
        print(f"\nSelesai. Berhasil: {berhasil}/{len(data)}")


if __name__ == "__main__":
    main()