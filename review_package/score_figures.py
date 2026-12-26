"""Review figures only. build.py runs this in a disposable tree after claims.py."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def read(path):
    with Path("project", path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

rows = read("followup/scores.csv")
pairs = read("scale_audit/pairs.csv")
assert len(rows) == 11 and len(pairs) == 22
blue, orange = "#096377", "#ab4116"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(1, 2, figsize=(7, 3.25), sharey=True)
for ax, model, title in zip(axes, ("UFD", "CNN"), ("UniversalFakeDetect", "CNNDetection")):
    y = range(len(rows))
    a, v = [[float(r[model+"_"+arm]) for r in rows] for arm in ("AHD", "VNG")]
    for i, p in enumerate(r for r in pairs if r["detector"] == model):
        assert p["sha256"] == rows[i]["sha256"]
        assert (a[i], v[i]) == (float(p["AHD_s"]), float(p["VNG_s"]))
    if model == "CNN":
        ax.set_xscale("log")
        ax.set_xlim(1e-14, 2)
        ax.set_xticks([1e-13, 1e-9, 1e-5, 1e-1])
    else:
        ax.set_xlim(-.04, 1.04)
    ax.set_title(title+"   /   sigmoid ("+("log" if model=="CNN" else "linear")+")", fontsize=10)
    ax.hlines(y, a, v, color="#687b83", lw=1.5)
    ax.scatter(a,y,s=44,facecolors="none",edgecolors=blue,label="AHD")
    ax.scatter(v,y,s=12,c=orange,marker="D",label="VNG")
    ax.set_yticks(y,[r["file"].split("-")[0].split(".")[0] for r in rows])
    ax.tick_params(axis="y",length=0)
    ax.spines["left"].set_visible(False)
    for n in (1.5,7.5):
        ax.axhline(n,lw=.65,color=".72")
axes[0].invert_yaxis()
fig.legend(*axes[0].get_legend_handles_labels(),loc="lower center",ncol=2,frameon=False)
fig.tight_layout(rect=[0,.08,1,1])
fig.savefig("paired_review.pdf",metadata={"CreationDate":None})

fig, ax = plt.subplots(figsize=(7,1.78))
ax.set_yscale("log")
ax.set(xlim=(-.04,2.83), ylim=(2e-14,6), yticks=[1e-12,1e-9,1e-6,1e-3,1],
       ylabel=r"Sigmoid $|\Delta s|$ (log)", xlabel=r"CNNDetection  /  absolute logit change $|\Delta z|$ (linear)")
ax.axhline(1e-6, color=".35",ls="--",lw=1)
ax.text(2.79,2e-6,"locked tolerance",ha="right",fontsize=8)
for p in pairs:
    if p["detector"] != "CNN":
        continue
    x,y = float(p["abs_z"]),float(p["abs_s"])
    tail = max(float(p["AHD_s"]),float(p["VNG_s"])) <= .001
    ax.scatter(x,y,c=blue if tail else orange,marker="o" if tail else "^",s=25)
    tag = p["file"].split(".")[0]
    if tag in ("pix1341","r001d260dt"):
        ax.annotate(tag,(x,y),xytext=(-7,-3),textcoords="offset points",ha="right")
fig.subplots_adjust(left=.115,bottom=.29,right=.98,top=.97)
fig.savefig("saturation.pdf",metadata={"CreationDate":None})
