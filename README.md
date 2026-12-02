# google-form-autofill
Script Python untuk mengisi dan menguji Google Form otomatis dari file CSV. Struktur form dibaca otomatis dan jawaban dikirim langsung tanpa browser. Khusus untuk form milik sendiri.

# Auto Fill Google Form

Script Python untuk mengisi dan menguji Google Form otomatis dari file CSV. Struktur form dibaca otomatis dan jawaban dikirim langsung tanpa browser. Khusus untuk form milik sendiri.

## Fitur

- Membaca ID field dan teks opsi form otomatis dari link
- Mengirim jawaban langsung ke Google tanpa browser
- Mendukung jawaban singkat, pilihan ganda, dan dropdown
- Mode `DRY_RUN` untuk preview tanpa mengirim
- Menampilkan skor per baris berdasarkan kunci jawaban

## Kebutuhan

- Python 3.8 atau lebih baru
- Library `requests`
- Form satu halaman dan tidak wajib login akun Google

## Cara pakai

**1. Instal Python** dari https://www.python.org/downloads/ (di Windows, centang "Add Python to PATH").

**2. Unduh project**

```bash
git clone https://github.com/USERNAME-ANDA/auto-fill-google-form.git
cd auto-fill-google-form
```

**3. Instal library**

```bash
pip install -r requirements.txt
```

Kalau gagal, coba `python -m pip install -r requirements.txt` atau `py -m pip install -r requirements.txt`.

**4. Siapkan form.** Di Setelan > Respons, matikan "Wajibkan login" dan "Batasi ke 1 respons". Pastikan form satu halaman, lalu salin link-nya (berakhiran `/viewform`).

**5. Atur script.** Buka `isi_pretest_uji.py`, lalu ubah bagian konfigurasi:

```python
VIEW_URL = (
    "https://docs.google.com/forms/d/e/"
    "ID_FORM_ANDA/viewform"
)
KUNCI = "ABCDABCDABCDABC"   # satu huruf per soal
DRY_RUN = True              # biarkan True dulu
```

**6. Isi `data_uji.csv`.** Kolomnya `nama`, `nim`, dan `jawaban`. Jumlah huruf di `jawaban` harus sama dengan jumlah soal.

```csv
nama,nim,jawaban
Uji Coba Satu,000000001,ABCDABCDABCDABC
Uji Coba Dua,000000002,DCBADCBADCBADCB
```

**7. Preview dulu**

```bash
python isi_pretest_uji.py
```

Pastikan jumlah soal yang terdeteksi sesuai, dan jawaban serta skor tiap baris sudah benar. Pada tahap ini belum ada yang dikirim.

**8. Kirim sungguhan.** Ubah `DRY_RUN = False`, lalu jalankan lagi. Hasil `OK` berarti jawaban terkirim, `GAGAL` berarti ditolak.

**9. Hapus respons uji** di tab Respons form supaya tidak tercampur dengan data asli.

## Masalah umum

| Masalah | Solusi |
|---|---|
| Data tidak masuk ke form | Pastikan `DRY_RUN = False` |
| `Struktur form tidak ditemukan` | Cek `VIEW_URL` dan matikan "Wajibkan login" |
| `KUNCI berisi X huruf, soal ada Y` | Samakan panjang `KUNCI` dengan jumlah soal |
| `jawaban berisi X huruf, seharusnya Y` | Perbaiki jumlah huruf di baris CSV tersebut |
| `GAGAL` di semua baris | Baca petunjuk di bawah baris itu, dan cek apakah form masih menerima respons |
| `pip` atau `python` tidak dikenali | Instal ulang Python dengan "Add Python to PATH", atau pakai `py` |

## Batasan

- Hanya untuk form satu halaman
- Form yang wajib login tidak didukung
- Pertanyaan upload file, grid, tanggal, dan waktu belum didukung
- Bergantung pada format internal Google yang bisa berubah

## Penggunaan yang bertanggung jawab

Gunakan hanya untuk form milik sendiri atau form yang Anda berwenang mengisinya, misalnya untuk menguji alur form dan penilaian. Jangan dipakai untuk memalsukan jawaban survei, penelitian, kuis, atau penilaian, dan jangan mengirim data atas nama orang yang tidak mengisinya sendiri.

## Lisensi

MIT
