"""Image evidence for the transfer experiment (new module). Reads the copy's airway mask and CT only."""
import numpy as np, nibabel as nib
from scipy import ndimage as ndi


class Volume:
    def __init__(self, folder):
        m = nib.load(f"{folder}/airway_mask.nii.gz"); self.aff = m.affine; self.inv = np.linalg.inv(m.affine)
        self.mask = np.asarray(m.dataobj) > 0; self.ct = nib.load(f"{folder}/image.nii.gz"); self.zoom = np.array(m.header.get_zooms()[:3], float)

    def vox(self, xyz):
        return nib.affines.apply_affine(self.inv, np.asarray(xyz, float))

    def segment_in_mask(self, a, b, n=21):
        """Fraction of points on the straight line a->b (world mm) that lie inside the mask."""
        pts = np.rint(self.vox([np.asarray(a) + t * (np.asarray(b) - np.asarray(a)) for t in np.linspace(0, 1, n)])).astype(int)
        ok = np.all((pts >= 0) & (pts < self.mask.shape), axis=1)
        return float(np.mean([self.mask[tuple(p)] if o else False for p, o in zip(pts, ok)]))

    def link_in_mask(self, a, b, margin=8.0, tol=1.5):
        """Is the tree link a->b (world mm) present in the mask? Distance of each node to the mask, and whether the two nodes are
        joined inside the mask (local box). Replaces the straight-line fraction, which fails on curved branches
        (development copies: 34 of 156 intact links scored below 0.9, 18 below 0.7)."""
        va, vb = self.vox(a), self.vox(b); r = np.ceil(margin / self.zoom).astype(int)
        lo = np.maximum(np.floor(np.minimum(va, vb)).astype(int) - r, 0); hi = np.minimum(np.ceil(np.maximum(va, vb)).astype(int) + r + 1, self.mask.shape)
        m = self.mask[tuple(slice(l, h) for l, h in zip(lo, hi))]
        if not m.any(): return None, None, False
        idx = np.argwhere(m); lab, _ = ndi.label(m, structure=np.ones((3, 3, 3))); d, lb = [], []
        for v in (va, vb):
            dd = np.linalg.norm((idx + lo - v) * self.zoom, axis=1); k = int(dd.argmin()); d.append(float(dd[k])); lb.append(int(lab[tuple(idx[k])]))
        return round(d[0], 1), round(d[1], 1), bool(max(d) <= tol and lb[0] == lb[1])

    def unsegmented_lumen(self, p, radius=15.0, hu=-950, min_mm3=10.0):
        """Air-like CT voxels (HU < hu) outside the mask but touching it, within `radius` mm of world point p.
        Returns connected components (largest first): volume, reach (max distance from p), direction from p."""
        c = np.rint(self.vox(p)).astype(int); r = np.ceil(radius / self.zoom).astype(int)
        lo = np.maximum(c - r, 0); hi = np.minimum(c + r + 1, self.mask.shape); sl = tuple(slice(l, h) for l, h in zip(lo, hi))
        m = self.mask[sl]; ct = np.asarray(self.ct.dataobj[sl])
        g = np.stack(np.meshgrid(*[np.arange(l, h) for l, h in zip(lo, hi)], indexing="ij"), -1)
        w = nib.affines.apply_affine(self.aff, g); d = np.linalg.norm(w - np.asarray(p), axis=-1)
        air = (ct < hu) & ~m & (d <= radius)
        lab, n = ndi.label(air, structure=np.ones((3, 3, 3))); near = ndi.binary_dilation(m, iterations=2)
        out = []; vv = float(np.prod(self.zoom))
        for i in np.unique(lab[near & (lab > 0)]):
            s = lab == i; vol = float(s.sum()) * vv
            if vol < min_mm3: continue
            ww = w[s]; dd = d[s]; cen = ww.mean(0) - np.asarray(p)
            out.append({"volume_mm3": round(vol, 1), "nearest_mm": round(float(dd.min()), 1), "reach_mm": round(float(dd.max()), 1),
                        "direction": [round(float(x), 2) for x in cen / (np.linalg.norm(cen) or 1)], "fills_ball": round(vol / (4 / 3 * np.pi * radius ** 3), 3)})
        return sorted(out, key=lambda x: -x["volume_mm3"])
