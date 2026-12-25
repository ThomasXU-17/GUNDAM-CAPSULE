"""Helpers shared by the solid builder and geometric acceptance tests."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'cache/print_audit/lib'))
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from manifold3d import Mesh64, Manifold, ManifoldError, OpType
from igl.copyleft.cgal import remesh_self_intersections, intersect_other


def patches(v, f):
    a, b, c = f.T
    edges = (np.r_[a, b], np.r_[b, c])
    matrix = coo_matrix((np.ones(len(edges[0]), bool), edges), shape=(len(v),)*2)
    count, labels = connected_components(matrix.tocsr(), directed=False)
    ids = labels[a]
    ordered = np.argsort(ids, kind='stable')
    sizes = np.bincount(ids, minlength=count)
    if not sizes.all():
        raise ValueError('Unreferenced vertices')
    for ix in np.split(ordered, np.cumsum(sizes)[:-1]):
        vid, rev = np.unique(f[ix], return_inverse=True)
        yield v[vid], rev.reshape(-1,3), ix


def solid(v, f, tags=0):
    v = np.asarray(v, dtype=float, order='C')
    f = np.asarray(f, dtype=np.uint64, order='C')
    face_ids = np.broadcast_to(tags, (len(f),)).astype(np.uint64)
    return Manifold(Mesh64(v.copy(), f.copy(), face_id=face_ids))


def arrays(part):
    msh = part.to_mesh64()
    return msh.vert_properties[:, :3].copy(), msh.tri_verts.astype(np.int64), msh.face_id.astype(np.int64)


def exposed(a, b):
    return len(intersect_other(*a[:2], *b[:2], detect_only=True, first_only=True)[0]) > 0


def self_hits(v, f):
    return remesh_self_intersections(v, f, detect_only=True)[2]


def union(pieces):
    return Manifold.batch_boolean(pieces, OpType.Add)


def show(v):
    return ','.join(f'{x:.4g}' for x in v)
