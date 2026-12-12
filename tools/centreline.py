"""Fit the S's centreline from a raster of logo.svg, in the logo's 154-unit viewBox.
usage: centreline.py logo.svg.png   (a square render of assets/img/logo.svg)
Prints stroke-width stats and an SVG path for the mask stroke."""
import sys
import numpy as np
from PIL import Image
from skimage.morphology import skeletonize
from scipy.ndimage import distance_transform_edt

im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
n = im.shape[0]
k = n / 154  # px per viewBox unit
white = (im.min(axis=2) > 200)
yy, xx = np.mgrid[:n, :n]
inside = (xx - n / 2) ** 2 + (yy - n / 2) ** 2 < (n / 2 * 0.9) ** 2
s = white & inside
print('S bbox (units): x %.1f-%.1f y %.1f-%.1f' % (xx[s].min() / k, xx[s].max() / k, yy[s].min() / k, yy[s].max() / k))
sk = skeletonize(s)
dt = distance_transform_edt(s)
pts = set(zip(*np.nonzero(sk)))
nb = lambda p: [(p[0] + dy, p[1] + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and (p[0] + dy, p[1] + dx) in pts]
ends = [p for p in pts if len(nb(p)) == 1]
print('skeleton px', len(pts), 'endpoints', len(ends))
# walk from the top endpoint
cur = min(ends); order = [cur]; seen = {cur}
while True:
    nx = [q for q in nb(cur) if q not in seen]
    if not nx: break
    cur = min(nx, key=lambda q: abs(q[0] - cur[0]) + abs(q[1] - cur[1])); order.append(cur); seen.add(cur)
order = np.array(order, float)
w = np.array([dt[int(y), int(x)] for y, x in order]) * 2 / k
print('walked', len(order), 'stroke width units: min %.2f median %.2f max %.2f' % (w.min(), np.median(w), w.max()))
# resample evenly by arc length, then Catmull-Rom to cubic Beziers
d = np.r_[0, np.cumsum(np.hypot(*np.diff(order, axis=0).T))]
N = 14
t = np.linspace(0, d[-1], N)
P = np.c_[np.interp(t, d, order[:, 1]), np.interp(t, d, order[:, 0])] / k
print('length units %.1f' % (d[-1] / k))
E = np.vstack([P[0], P, P[-1]])
path = 'M%.1f %.1f' % tuple(P[0])
for i in range(1, N):
    p0, p1, p2, p3 = E[i - 1], E[i], E[i + 1], E[i + 2]
    c1, c2 = p1 + (p2 - p0) / 6, p2 - (p3 - p1) / 6
    path += 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (*c1, *c2, *p2)
print(path)
