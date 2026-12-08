import csv
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

KAL = {
    "IF209": {"event": 600.0, "hari": 45.0, "tugas": 18.0, "jenis": 28.0},
    "IF207": {"event": 190.0, "hari": 36.0, "tugas": 8.0, "jenis": 14.0},
}
FITUR = ["event", "hari", "tugas", "jenis"]
def load(mk):
    rows = list(csv.DictReader(open(f"temp/eval-{mk}.csv", encoding="utf-8")))
    X = np.array([[float(r[k]) for k in FITUR] for r in rows])
    return np.clip(X / np.array([[KAL[mk][k] for k in FITUR]]), 0, 1)
for mk in ("IF209","IF207"):
    X=load(mk)
    for k in (2,3,4,5):
        km=KMeans(n_clusters=k, random_state=42, n_init=10).fit(X)
        print(mk, "k=",k,"sil=",round(silhouette_score(X,km.labels_),4),"dbi=",round(davies_bouldin_score(X,km.labels_),4),"ch=",round(calinski_harabasz_score(X,km.labels_),1),"sizes=",np.bincount(km.labels_).tolist())
allX=np.vstack([load('IF209'),load('IF207')])
for k in (2,3,4,5):
    km=KMeans(n_clusters=k, random_state=42, n_init=10).fit(allX)
    print("ALL k=",k,"sil=",round(silhouette_score(allX,km.labels_),4),"sizes=",np.bincount(km.labels_).tolist())
