"""Redraw the S as clean curves on the traced outline's own shape.
Reads a big square render of assets/img/logo.svg, takes the S's edge at sub-pixel precision,
fits a periodic smoothing spline through it and writes it as a few cubic Beziers in the logo's
154-unit viewBox. Prints how far the redraw strays from the trace.
usage: redraw.py logo.svg.png [nodes] [smooth_units]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import splprep, splev
from scipy.ndimage import distance_transform_edt
from skimage.measure import find_contours

src = sys.argv[1]
NODES = int(sys.argv[2]) if len(sys.argv) > 2 else 28
SMOOTH = float(sys.argv[3]) if len(sys.argv) > 3 else 0.14  # rms distance allowed, in viewBox units

im = np.asarray(Image.open(src).convert('RGB')).astype(float)
n = im.shape[0]; k = n / 154
g = (im[..., 1] - 31) / (255 - 31)  # green: 31 in the red, 255 in the white
yy, xx = np.mgrid[:n, :n]
g[(xx - n / 2) ** 2 + (yy - n / 2) ** 2 > (n / 2 * 0.9) ** 2] = 0
c = max(find_contours(g, 0.5), key=len)  # (row, col), closed
c = c[:-1][::4]
x, y = c[:, 1] / k, c[:, 0] / k
tck, u = splprep([x, y], per=True, s=len(x) * SMOOTH ** 2)

# nodes evenly by arc length along the spline, as Hermite -> Bezier
uu = np.linspace(0, 1, 4001)
px, py = splev(uu, tck)
arc = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]
un = np.interp(np.linspace(0, arc[-1], NODES + 1), arc, uu)
P = np.array(splev(un, tck)).T
D = np.array(splev(un, tck, der=1)).T
segs = []
for i in range(NODES):
    h = (un[i + 1] - un[i]) / 3
    segs.append((P[i], P[i] + D[i] * h, P[i + 1] - D[i + 1] * h, P[i + 1]))
d = 'M%.2f %.2f' % tuple(segs[0][0]) + ''.join('C%.2f %.2f %.2f %.2f %.2f %.2f' % (*b, *c2, *e) for _, b, c2, e in segs) + 'Z'

# how far from the trace? rasterise the Beziers at the source size and compare
t = np.linspace(0, 1, 60)[:, None]
poly = np.vstack([(1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * e for a, b, c2, e in segs]) * k
m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
new = np.asarray(m) > 127; old = g > 0.5
iou = (new & old).sum() / (new | old).sum()
edge_old = old ^ np.roll(old, 1, 0) | old ^ np.roll(old, 1, 1)
dist = distance_transform_edt(~edge_old)
edge_new = new ^ np.roll(new, 1, 0) | new ^ np.roll(new, 1, 1)
dv = dist[edge_new] / k
print('nodes %d  smooth %.2f  IoU %.4f  edge distance units: mean %.3f  p95 %.3f  max %.3f' % (NODES, SMOOTH, iou, dv.mean(), np.percentile(dv, 95), dv.max()))
print('area old %.1f new %.1f units^2' % (old.sum() / k / k, new.sum() / k / k))
bx = poly / k
print('bbox x %.2f-%.2f y %.2f-%.2f' % (bx[:, 0].min(), bx[:, 0].max(), bx[:, 1].min(), bx[:, 1].max()))
print('path bytes', len(d))
open('work/s-path-%d.txt' % NODES, 'w').write(d)

# the same S moved so its box sits on the disc's centre (77, 77)
ox, oy = 77 - (bx[:, 0].min() + bx[:, 0].max()) / 2, 77 - (bx[:, 1].min() + bx[:, 1].max()) / 2
o = np.array([ox, oy])
dc = 'M%.2f %.2f' % tuple(segs[0][0] + o) + ''.join('C%.2f %.2f %.2f %.2f %.2f %.2f' % (*(b + o), *(c2 + o), *(e + o)) for _, b, c2, e in segs) + 'Z'
print('centring offset %.2f %.2f' % (ox, oy))
open('work/s-path-%d-centred.txt' % NODES, 'w').write(dc)
