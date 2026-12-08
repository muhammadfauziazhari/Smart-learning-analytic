import csv, numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
rows=[]
for mk in ("IF209","IF207"):
    rows+=list(csv.DictReader(open(f"temp/eval-{mk}.csv",encoding="utf-8")))
X=np.array([[float(r["engagement"])] for r in rows])
for k in (2,3,4):
    km=KMeans(n_clusters=k,random_state=42,n_init=10).fit(X)
    print("combined scalar k=",k,round(silhouette_score(X,km.labels_),4),np.bincount(km.labels_).tolist())
