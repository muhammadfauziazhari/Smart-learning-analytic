# Menghasilkan gambar "matriks model" dari data asli proyek:
# 1) diagram siluet (pengganti confusion matrix, karena model unsupervised)
# 2) sebaran klaster (PCA 2D)
# 3) matriks profil klaster (heatmap centroid klaster x fitur)
# Konfigurasi = clustering.py: KMeans k=3, random_state=42, n_init=10,
# normalisasi 0..1 dengan batas kalibrasi per mata kuliah.

import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_samples, silhouette_score

KALIBRASI = {
    "IF209": {"event": 600.0, "hari": 45.0, "tugas": 18.0, "jenis": 28.0},
    "IF207": {"event": 190.0, "hari": 36.0, "tugas": 8.0, "jenis": 14.0},
}
FITUR = ["event", "hari", "tugas", "jenis"]
NAMA = ["Sangat Aktif", "Aktif", "Pasif"]  # urut engagement tertinggi-rendah
WARNA = ["#2e7d32", "#f9a825", "#c62828"]

def muat(mk):
    X, nims = [], []
    with open(f"C:/laragon/www/smart-learning-analytic/temp/fitur-{mk}.csv", encoding="utf-8") as f:
        for baris in csv.DictReader(f):
            X.append([float(baris[k]) for k in FITUR])
            nims.append(baris["nim"])
    X = np.array(X)
    batas = np.array([[KALIBRASI[mk][k] for k in FITUR]])
    return np.clip(X / batas, 0.0, 1.0), nims  # normalisasi 0..1 sesuai engagement.py

def label_klaster(X, y):
    rata = [X[y == c][:, 0].mean() for c in range(3)]  # kolom 0 = frekuensi event
    urut = np.argsort(rata)[::-1]
    peta = {asal: NAMA[i] for i, asal in enumerate(urut)}
    return np.array([peta[c] for c in y])

hasil_semua = {}
for mk in ("IF209", "IF207"):
    X, nims = muat(mk)
    km = KMeans(n_clusters=3, random_state=42, n_init=10)
    y = km.fit_predict(X)
    sil = silhouette_samples(X, y)
    skor = silhouette_score(X, y)
    label = label_klaster(X, y)
    hasil_semua[mk] = (X, y, sil, skor, label, nims, km)
    print(f"{mk}: silhouette = {skor:.4f}, n = {len(nims)}")

# ---- Gambar 1: diagram siluet gabungan kedua mata kuliah ----
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, mk in zip(axes, ("IF209", "IF207")):
    X, y, sil, skor, label, nims, km = hasil_semua[mk]
    ybot = 10
    for i, nama in enumerate(NAMA):
        nilai = np.sort(sil[label == nama])
        plt.sca(ax)
        plt.fill_betweenx(np.arange(ybot, ybot + len(nilai)), 0, nilai,
                          alpha=0.8, color=WARNA[i])
        plt.text(-0.05, ybot + len(nilai) / 2, nama, ha="right", fontsize=9)
        ybot += len(nilai) + 10
    plt.axvline(skor, color="navy", ls="--", lw=1.5)
    plt.title(f"{mk} — silhouette = {skor:.4f}", fontsize=11)
    plt.xlabel("Koefisien siluet")
    plt.yticks([])
    plt.xlim(-0.1, 1.0)
plt.tight_layout()
fig.savefig("C:/laragon/www/smart-learning-analytic/temp/gambar-silhouette.png", dpi=200)

# ---- Gambar 2: sebaran klaster (PCA 2D) ----
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, mk in zip(axes, ("IF209", "IF207")):
    X, y, sil, skor, label, nims, km = hasil_semua[mk]
    p = PCA(n_components=2, random_state=42).fit_transform(X)
    for i, nama in enumerate(NAMA):
        m = label == nama
        plt.sca(ax)
        plt.scatter(p[m, 0], p[m, 1], s=28, alpha=0.75, color=WARNA[i], label=nama)
    plt.title(f"Sebaran Klaster {mk} (PCA 2D)", fontsize=11)
    plt.xlabel("Komponen utama 1")
    plt.ylabel("Komponen utama 2")
    plt.legend(fontsize=9)
plt.tight_layout()
fig.savefig("C:/laragon/www/smart-learning-analytic/temp/gambar-klaster-pca.png", dpi=200)

# ---- Gambar 3: matriks profil klaster (heatmap centroid x fitur) ----
fig, axes = plt.subplots(1, 2, figsize=(13, 3.6))
for ax, mk in zip(axes, ("IF209", "IF207")):
    X, y, sil, skor, label, nims, km = hasil_semua[mk]
    urutan_nama = list(NAMA[::-1])  # k = 0..2 sesuai indeks KMeans
    centroide = np.zeros((3, 4))
    for i, nama in enumerate(urutan_nama):
        m = label == nama
        if m.sum():
            centroide[i] = X[m].mean(axis=0)
    plt.sca(ax)
    plt.imshow(centroide, cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
    plt.xticks(range(4), ["Frekuensi\n(event)", "Konsistensi\n(hari)", "Tugas", "Variasi\n(jenis)"], fontsize=9)
    plt.yticks(range(3), urutan_nama, fontsize=9)
    for i in range(3):
        for j in range(4):
            plt.text(j, i, f"{centroide[i, j]:.2f}", ha="center", va="center", fontsize=9)
    plt.title(f"Matriks Profil Klaster {mk}", fontsize=11)
plt.tight_layout()
fig.savefig("C:/laragon/www/smart-learning-analytic/temp/gambar-matriks-klaster.png", dpi=200)

# ---- Angka untuk tabel laporan ----
print("\nProfil klaster (nilai 0..1, rata-rata per klaster): jumlah anggota")
for mk in ("IF209", "IF207"):
    X, y, sil, skor, label, nims, km = hasil_semua[mk]
    for nama in NAMA:
        m = label == nama
        if m.sum():
            r = X[m].mean(axis=0)
            print(f"{mk} | {nama:12s} | {m.sum():3d} mhs | event={r[0]:.2f} hari={r[1]:.2f} tugas={r[2]:.2f} jenis={r[3]:.2f}")
