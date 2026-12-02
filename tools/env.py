"""Agent tools over one working copy of a case (rename table, 1D airway tree, value summary, airway mask, CT).
Read tools, image-evidence tools, one edit tool (rename row of one branch), a verify tool and finish.
Published copy for reference: the reader/writer of the case files (`Files`) is not part of this repository,
so this module documents the tools exactly as the agent saw them but does not run on its own."""
import math, os
from case_files import Files                        # reader / writer of the three case files: NOT included in this repository
from imaging import Volume

CAUSES = ["rename_omission", "spurious_structure", "segmentation_miss", "anatomical_absence", "no_fault"]
ACTIONS = ["repaired", "stop_for_review", "none"]
HU_AIR, RADIUS = -950, 15.0                         # fixed on the development cases, not tuned per case

TOOLS = """rename_table {}                                  -> every row "name:start_node-end_node" ("name:-" = blank row)
value {"branch": NAME}                           -> whether the branch has a value row, and its Dh
children {"node": N}                             -> links that start at node N: end_node, name ("-" = unnamed), length_mm, Dh_mm, links_below, terminal
parent_link {"node": N}                          -> the link that ends at node N
mask_check {"start_node": A, "end_node": B}      -> whether both nodes lie in the airway mask and are joined inside it (segmented = true), with each node's distance to the mask
ct_check {"node": N}                             -> air-like CT regions (HU < -950) that are outside the mask but touch it within 15 mm of node N
set_rename {"branch": NAME, "start_node": A, "end_node": B} -> writes the rename row of that one branch and recomputes its value
verify {}                                        -> checks every rename row (path exists, no link named twice) and the target value
finish {"cause": one of %s, "action": one of %s} -> ends the investigation""" % (CAUSES, ACTIONS)


class Env:
    def __init__(self, work, target):
        self.d, self.target = os.path.abspath(work), target
        self.F = Files(work); self._V = None; self.finished = None; self.edits = []

    # ---- helpers
    def _dh(self, l):
        A, P = float(l[7]), float(l[9]); return round(4 * A / P, 2) if P else None

    def _path(self, s, e):
        try: return self.F.span(s, e)
        except KeyError: return None

    def _node(self, n):
        n = int(n)
        if not 1 <= n <= len(self.F.vert): raise ValueError(f"node {n} does not exist (nodes are 1..{len(self.F.vert)})")
        return n

    def _link(self, l):
        below = self.F.below(int(l[1]))
        return {"start_node": int(l[0]), "end_node": int(l[1]), "name": l[6], "length_mm": round(float(l[4]), 1), "Dh_mm": self._dh(l),
                "links_below": len(below), "terminal": not below}

    @property
    def V(self):
        if self._V is None: self._V = Volume(self.d)
        return self._V

    # ---- read tools
    def rename_table(self):
        return {"rows": [f"{r[0]}:{r[1]}-{r[2]}" if r[1] else f"{r[0]}:-" for r in self.F.ren[1:]]}

    def value(self, branch):
        row = next((l.split() for l in self.F.sum if l.split()[0] == branch), None)
        if not row: return {"branch": branch, "has_value": False}
        A, P = float(row[9]), float(row[11]); return {"branch": branch, "has_value": True, "Dh_mm": round(4 * A / P, 2)}

    def children(self, node):
        return {"node": self._node(node), "links": [self._link(l) for l in self.F.kids(self._node(node))]}

    def parent_link(self, node):
        l = next((l for l in self.F.link if int(l[1]) == self._node(node)), None)
        return {"node": int(node), "link": self._link(l) if l else None}

    # ---- image evidence
    def mask_check(self, start_node, end_node):
        a, b = self._node(start_node), self._node(end_node)
        da, db, ok = self.V.link_in_mask(self.F.xyz(a), self.F.xyz(b))
        return {"start_node": a, "end_node": b, "start_node_to_mask_mm": da, "end_node_to_mask_mm": db, "segmented": ok,
                "reading": "both nodes lie in the airway mask and are joined inside it" if ok else "a node lies outside the mask or the two are not joined inside it"}

    def ct_check(self, node):
        c = self.V.unsegmented_lumen(self.F.xyz(self._node(node)), RADIUS, HU_AIR)
        return {"node": int(node), "unsegmented_airlike_regions": c[:3],
                "reading": "none found" if not c else "air-like lumen continues outside the mask near this node"}

    # ---- edit and verify
    def set_rename(self, branch, start_node, end_node):
        s, e = self._node(start_node), self._node(end_node); row = self.F.row(branch); path = self._path(s, e)
        if not path: return {"error": f"node {e} is not below node {s}: no path"}
        other = sorted({l[6] for l in path if l[6] not in ("-", branch)})
        if other: return {"error": f"links on this path already belong to {other}; a link cannot carry two names"}
        for l in self.F.link:
            if l[6] == branch: l[6] = "-"
        for l in path: l[6] = branch
        row[1], row[2] = str(s), str(e); self.F.drop_value(branch); f = path[0]; A, P = float(f[7]), float(f[9])
        if A and P:
            p = self.F.xyz(e); c = 4 * math.pi * A / P ** 2; v = [p[0], p[1], p[2], 0, 0, 0, float(f[5]), A, A, P, P, c, c, 0]
            self.F.sum.append(f"{branch:<8} {e:4d} " + " ".join(f"{x:.4E}" for x in v))
        self.F.write(); self.edits.append([branch, s, e])
        return {"written": f"{branch}:{s}-{e}", **self.value(branch)}

    def verify(self):
        issues, owner = [], {}
        for r in self.F.ren[1:]:
            if not r[1]: continue
            ok = r[1].isdigit() and r[2].isdigit() and int(r[1]) <= len(self.F.vert) and int(r[2]) <= len(self.F.vert)
            path = self._path(int(r[1]), int(r[2])) if ok else None
            if not path: issues.append(f"{r[0]}: no path from node {r[1]} to node {r[2]}"); continue
            for l in path:
                if l[2] in owner: issues.append(f"{r[0]} and {owner[l[2]]} both use the link {l[0]}->{l[1]}")
                owner[l[2]] = r[0]
            if not self.value(r[0])["has_value"]: issues.append(f"{r[0]}: named but no value")
        return {"issues": issues[:12], "target": self.value(self.target)}

    def finish(self, cause, action):
        if cause not in CAUSES or action not in ACTIONS: return {"error": f"cause must be one of {CAUSES}, action one of {ACTIONS}"}
        self.finished = {"cause": cause, "action": action}; return {"finished": True}

    def call(self, tool, args):
        allowed = ["rename_table", "value", "children", "parent_link", "mask_check", "ct_check", "set_rename", "verify", "finish"]
        if tool not in allowed: return {"error": f"unknown tool {tool!r}; tools: {allowed}"}
        try: return getattr(self, tool)(**(args or {}))
        except (TypeError, ValueError, StopIteration, KeyError) as x: return {"error": f"{type(x).__name__}: {str(x)[:200]}"}
