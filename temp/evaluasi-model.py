import csv, time
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

KAL = {
    "IF209": {"event": 600.0, "hari": 45.0, "tugas": 18.0, "jenis": 28.0},
    "IF207": {"event": 190.0, "hari": 36.0, "tugas": 8.0, "jenis": 14.0},
}
FITUR = ["event", "hari", "tugas", "jenis"]
for mk in ("IF209","IF207"):
    rows = list(csv.DictReader(open(f"temp/eval-{mk}.csv", encoding="utf-8")))
    X = np.array([[float(r[k]) for k in FITUR] for r in rows])
    X = np.clip(X / np.array([[KAL[mk][k] for k in FITUR]]), 0, 1)
    labels_stored = [r["cluster_label"] for r in rows]
    uniq = sorted(set(labels_stored))
    y_stored = np.array([uniq.index(l) for l in labels_stored])
    print(mk, "n=", len(rows), "labels=", {u: labels_stored.count(u) for u in uniq})
    print("  stored silhouette=", round(silhouette_score(X, y_stored),4),
          "dbi=", round(davies_bouldin_score(X, y_stored),4),
          "ch=", round(calinski_harabasz_score(X, y_stored),2))
    # fresh KMeans timing
    times=[]
    for _ in range(10):
        t=time.perf_counter()
        km=KMeans(n_clusters=3, random_state=42, n_init=10).fit(X)
        y=km.labels_
        s=silhouette_score(X,y)
        times.append(time.perf_counter()-t)
    print("  fresh kmeans silhouette=", round(s,4), "median_ms=", round(float(np.median(times))*1000,1),
          "dbi=", round(davies_bouldin_score(X,y),4), "ch=", round(calinski_harabasz_score(X,y),2))
