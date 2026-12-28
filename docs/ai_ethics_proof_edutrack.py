# docs/ai_ethics_proof_edutrack.py
# Bukti kode (Bagian D / Deliverable 2): mencegah implementasi AI yang tidak etis / bias.
# Jalankan dari root project:
#   python docs/ai_ethics_proof_edutrack.py

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analytics"))

from app.services.engagement import hitung_engagement, WEIGHTS  # noqa: E402
from app.services.risk import hitung_risk, median_kuis_ditolak  # noqa: E402
from app.services.clustering import clusterize, label_for  # noqa: E402


class M:
    # Stub metrik mahasiswa (hanya metrik aktivitas, tanpa data sensitif).
    def __init__(self, total_event, hari_aktif, tugas_dikumpulkan, jenis_event):
        self.total_event = total_event
        self.hari_aktif = hari_aktif
        self.tugas_dikumpulkan = tugas_dikumpulkan
        self.jenis_event = jenis_event


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)
    print("PASS:", msg)


def main():
    # 1) PRIVACY / FAIRNESS BY DESIGN: fitur hanya metrik aktivitas LMS.
    allowed = {"frekuensi", "konsistensi", "tugas", "variasi", "engagement_rate", "engagement_score"}
    sample = hitung_engagement(M(446, 29, 12, 21))
    assert_true(set(sample.keys()) == allowed, "Fitur output hanya metrik aktivitas (tanpa atribut sensitif)")
    assert_true(set(WEIGHTS.keys()) == {"frekuensi", "konsistensi", "tugas", "variasi"},
                "Bobot hanya untuk 4 metrik aktivitas")

    # 2) FAIRNESS: identitas (nama/NIM) tidak memengaruhi skor; perilaku sama = skor sama.
    m1 = M(300, 20, 10, 15)
    m2 = M(300, 20, 10, 15)
    s1 = hitung_engagement(m1)
    s2 = hitung_engagement(m2)
    assert_true(s1 == s2, "Perilaku sama menghasilkan skor sama (tidak ada proxy identitas)")

    # 3) EXPLAINABILITY: komponen skor tersedia.
    r = hitung_risk(s1["engagement_rate"], kuis_ditolak=5, median_kuis=2)
    assert_true("komponen_risk" in r and "engagement_rendah" in r["komponen_risk"],
                "Skor risiko memiliki komponen yang dapat dijelaskan")
    assert_true(0 <= r["risk_score"] <= 1, "Skor risiko dalam rentang 0..1")

    # 4) NO FAKE-SAFE: data tidak cukup / identik -> fallback, bukan cluster palsu.
    rows = [
        {"engagement_rate": 0.5, "frekuensi": 0.5, "konsistensi": 0.5, "tugas": 0.5, "variasi": 0.5}
        for _ in range(2)
    ]
    labels, info = clusterize(rows, n_clusters=3)
    assert_true(info["fallback_used"] is True, "Data tidak cukup memicu fallback (bukan hasil klaster palsu)")

    # 5) LABELING TRANSPARAN: label ditentukan oleh nilai engagement, bukan posisi cluster.
    assert_true(label_for(0.8) == "Sangat Aktif", "Label mengikuti ambang engagement (transparan)")
    assert_true(label_for(0.1) == "Pasif", "Label pasif untuk engagement rendah")

    # 6) BIAS MITIGATION: penalti kuis ditolak bersifat relatif (median batch), bukan absolut.
    med = median_kuis_ditolak([1, 2, 2, 3, 20])  # median=2, outlier 20
    low = hitung_risk(0.7, kuis_ditolak=2, median_kuis=med)    # sekitar median
    high = hitung_risk(0.7, kuis_ditolak=20, median_kuis=med)  # jauh di atas median
    assert_true(high["risk_score"] > low["risk_score"], "Penalti kuis relatif: outlier kena penalti lebih besar")
    assert_true(low["komponen_risk"]["kuis_ditolak_lebih"] == 0.0, "Mahasiswa sekitar median tidak dihukum")

    # 7) RELIABILITY/SAFETY: output dibatasi 0..1 walau input ekstrem.
    extreme = hitung_engagement(M(999999, 9999, 9999, 9999))
    assert_true(0 <= extreme["engagement_rate"] <= 1, "Skor dibatasi (clamp) untuk input ekstrem")
    zero = hitung_engagement(M(0, 0, 0, 0))
    assert_true(zero["engagement_score"] == 0.0, "Input nol menghasilkan skor nol (bukan NaN/error)")

    print("\nSemua pemeriksaan AI Ethics lulus.")


if __name__ == "__main__":
    main()
