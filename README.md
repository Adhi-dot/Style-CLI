# ✨ StyleCLI - Personal Fashion Assistant & Wardrobe Manager

**StyleCLI** adalah asisten fashion pribadi berbasis Command Line Interface (CLI) yang cerdas. Cukup ketik instruksi dalam bahasa sehari-hari (Bahasa Indonesia) di terminal untuk mengelola pakaian, mendapatkan rekomendasi outfit, hingga menjadwalkan pakaian harian.

---

## 🚀 Fitur Utama

1. **Natural Language Processing (NLP) Command Interface**
   * Kelola lemari dan minta rekomendasi dengan kalimat bebas (*"tambah kaos hitam kasual kategori atasan"* atau *"rekomendasi outfit formal untuk interview"*).
2. **Digital Wardrobe Management**
   * Menyimpan atribut pakaian: Nama, Kategori (Atasan, Bawahan, Outer, Sepatu, Aksesoris), Warna, dan Gaya (Kasual, Formal, Streetwear).
3. **Smart Outfit Recommendation Engine**
   * Mencocokkan kombinasi pakaian secara otomatis berdasarkan acara dan aturan gaya.
4. **Outfit Scheduler & Wear History**
   * Menjadwalkan outfit harian dan melacak riwayat pemakaian pakaian.

---

## 🛠️ Instalasi & Persiapan

1. **Prasyarat:** Pastikan Python 3.10+ terinstal.
2. **Install Dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 📖 Cara Penggunaan

### 1. Menambah Pakaian (Bahasa Sehari-hari)
```bash
python main.py "tambah kaos putih katun kategori atasan kasual"
python main.py "tambah celana jeans hitam kategori bawahan kasual"
python main.py "tambah blazer navy formal kategori outer formal"
python main.py "tambah sepatu oxfords kulit kategori sepatu formal"
```

### 2. Melihat Koleksi Lemari
```bash
python main.py "lihat daftar pakaian"
# Atau menggunakan perintah manual:
python main.py list
```

### 3. Meminta Rekomendasi Outfit (Bahasa Sehari-hari)
```bash
python main.py "rekomendasi outfit untuk formal"
python main.py "mau pakai apa buat kasual"
# Atau menggunakan perintah manual:
python main.py recommend formal
```

### 4. Melihat Jadwal Pakaian
```bash
python main.py schedule
```
