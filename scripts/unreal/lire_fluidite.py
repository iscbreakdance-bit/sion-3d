"""Résume un CSV du profileur Unreal : 600 dernières images (le début contient chargement et shaders)."""
import csv, statistics as st, sys
nom, fichier = sys.argv[1:3]
csv.field_size_limit(10 ** 9)
L = [l for l in csv.reader(open(fichier, encoding="utf-8", errors="replace")) if l]
i = next(k for k, l in enumerate(L) if "FrameTime" in l)  # l'en-tête peut être au début ou à la fin
t = L[i]
def nombre(x):
    try:
        return float(x)
    except ValueError:
        return None
lignes = [l for k, l in enumerate(L) if k != i and len(l) >= len(t) - 1 and nombre(l[t.index("FrameTime")]) is not None][-600:]
def col(c):
    return [float(l[t.index(c)]) for l in lignes if nombre(l[t.index(c)]) is not None] if c in t else []
ft = sorted(col("FrameTime"))
print(f"{nom} : {1000 / st.mean(ft):.1f} images/s en moyenne, {1000 / ft[int(len(ft) * .99) - 1]:.1f} dans le pire 1 % ({len(ft)} images)")
print("   ms par image : " + ", ".join(f"{c} {st.mean(col(c)):.1f}" for c in ("GameThreadTime", "RenderThreadTime", "GPUTime", "RHIThreadTime") if col(c)))
