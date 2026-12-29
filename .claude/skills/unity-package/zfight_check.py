#!/usr/bin/env python3
"""重なった面のちらつき(Z ファイティング)を FBX から探す。要 bpy / numpy。

  python3 zfight_check.py モデル.fbx [--ignore 名前,名前]

同じ向きの面が、ほぼ同じ平面上で重なっている場所を報告する。
許す隙間は、近くでは 2mm、原点から遠い背景では距離に応じて広げる。
外から見えない(立体の内側に埋まった)重なりは数えない。見つかれば終了コード 1。"""
import argparse, collections, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def clip_area(a, b):
    """2次元の三角形どうしの重なり (面積, 重心)。a, b は反時計回り。"""
    poly = [tuple(p) for p in a]
    for i in range(3):
        (x0, y0), (x1, y1) = b[i], b[(i + 1) % 3]
        side = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = out
        if len(poly) < 3:
            return 0, None
    s = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2
    return s, (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def find(objects, near=.002, min_area=2e-5):
    tris, tag = [], []
    for o in objects:
        me = o.data
        me.calc_loop_triangles()
        v = np.array([o.matrix_world @ x.co for x in me.vertices])
        mats = [m.name if m else '-' for m in me.materials] or ['-']
        for t in me.loop_triangles:
            tris.append(v[list(t.vertices)])
            tag.append((o.name, mats[min(t.material_index, len(mats) - 1)]))
    T = np.array(tris)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1)
    bvh = BVHTree.FromPolygons([Vector(p) for p in T.reshape(-1, 3)], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(T))])
    ok = ln > min_area
    n[ok] /= ln[ok, None]
    dist = np.linalg.norm(T.mean(1), axis=1)
    eps = np.maximum(near, dist * dist * 4e-5 * (dist > 25))       # 遠景は奥行きの精度が落ちるぶん広く取る
    lo, hi = T.min(1), T.max(1)
    buckets = collections.defaultdict(list)
    for i in np.nonzero(ok)[0]:
        buckets[tuple(np.round(n[i], 2) + 0.0)].append(i)
    found = {}
    for key, idx in buckets.items():
        if len(idx) < 2:
            continue
        idx = np.array(idx)
        nn = n[idx[0]]
        d = np.einsum('ij,j->i', T[idx].mean(1), nn)
        order = np.argsort(d)
        idx, d = idx[order], d[order]
        ref = np.array([1., 0, 0]) if abs(nn[0]) < .9 else np.array([0, 1., 0])
        u = np.cross(nn, ref); u /= np.linalg.norm(u); w = np.cross(nn, u)
        P = np.stack([T[idx] @ u, T[idx] @ w], 2)
        far = float(eps[idx].max())
        for a in range(len(idx) - 1):
            e = np.searchsorted(d, d[a] + far, 'right')
            js = np.arange(a + 1, e)
            if not len(js):
                continue
            i = idx[a]
            js = js[(d[js] - d[a] <= np.maximum(eps[idx[js]], eps[i])) &
                    np.all((lo[idx[js]] < hi[i] + 1e-3) & (hi[idx[js]] > lo[i] - 1e-3), 1)]
            for b in js:
                area, c = clip_area(P[a], P[b])
                if area < min_area:
                    continue
                j = idx[b]
                p = Vector(u * c[0] + w * c[1] + nn * (d[b] + max(eps[i], eps[j]) + .001))
                hit = bvh.ray_cast(p, Vector(nn))
                if hit[2] is not None and Vector(n[hit[2]]).dot(Vector(nn)) > 0:
                    continue                                        # 立体の内側なので見えない
                k = tuple(sorted((tag[i], tag[j])))
                r = found.setdefault(k, [0, 0, None, 0])
                r[0] += 1
                r[1] += area
                if area > r[3]:
                    r[2], r[3] = tuple(round(x, 2) for x in p), area
    return found


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fbx')
    ap.add_argument('--ignore', default='', help='調べないオブジェクト名(当たり判定用など)')
    o = ap.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=o.fbx)
    skip = set(o.ignore.split(','))
    bpy.context.view_layer.update()
    res = find([x for x in bpy.data.objects if x.type == 'MESH' and x.name not in skip])
    for (a, b), r in sorted(res.items(), key=lambda x: -x[1][1]):
        print('NG %s[%s] × %s[%s]  %d か所 計 %.4f m2  例 %s' % (*a, *b, r[0], r[1], r[2]))
    print('OK 重なった面はありません' if not res else 'NG 計 %d 組' % len(res))
    sys.exit(1 if res else 0)
