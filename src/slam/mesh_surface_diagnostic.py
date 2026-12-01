"""Offline E24 sensing-surface witnesses; never source/pose/map authority.

Compiled geometry and camera truth are diagnostic reference inputs ONLY.
Float32 CPU acceleration selects a triangle; double computations measure a
witness on that original triangle. This is not selected-face/visibility proof.
"""
from itertools import product

import numpy as np


def _points(values):
    p = np.asarray(values)
    if p.ndim != 2 or p.shape[1:] != (3,) or p.dtype.kind != 'f' or not np.isfinite(p).all():
        raise ValueError('Finite floating Nx3 coordinates required')
    return np.asarray(p, dtype=np.float64)


def corresponding_triangle_distances(points, triangles):
    """Distance to each corresponding closed triangle, including degenerates.

    Plane projection/barycentric interior test, otherwise minimum closed-edge
    distance; independent from the reference check's region-classification code.
    Double precision only: no certified arithmetic claim.
    """
    p = _points(points)
    t = np.asarray(triangles, dtype=np.float64)
    if t.shape != (len(p), 3, 3) or not np.isfinite(t).all():
        raise ValueError('One finite three-vertex triangle per point required')
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    ab, ac = b-a, c-a
    normal = np.cross(ab, ac)
    n2 = np.einsum('ij,ij->i', normal, normal)
    numerator = np.einsum('ij,ij->i', p-a, normal)
    weight = np.divide(numerator, n2, out=np.zeros(len(p)), where=n2 > 0)
    projection = p-weight[:, None]*normal
    u = np.einsum('ij,ij->i', projection-a, ab)
    v = np.einsum('ij,ij->i', projection-a, ac)
    aa = np.einsum('ij,ij->i', ab, ab)
    cc = np.einsum('ij,ij->i', ac, ac)
    mixed = np.einsum('ij,ij->i', ab, ac)
    beta = np.divide(cc*u-mixed*v, n2, out=np.zeros(len(p)), where=n2 > 0)
    gamma = np.divide(aa*v-mixed*u, n2, out=np.zeros(len(p)), where=n2 > 0)
    inside = (n2 > 0) & (beta >= 0) & (gamma >= 0) & (beta+gamma <= 1)
    edges = []
    for start, end in ((a, b), (b, c), (c, a)):
        edge = end-start
        denominator = np.einsum('ij,ij->i', edge, edge)
        alpha = np.divide(np.einsum('ij,ij->i', p-start, edge), denominator,
                          out=np.zeros(len(p)), where=denominator > 0)
        delta = p-start-np.clip(alpha, 0., 1.)[:, None]*edge
        edges.append(np.linalg.norm(delta, axis=1))
    plane = np.divide(np.abs(numerator), np.sqrt(n2), out=np.zeros(len(p)), where=n2 > 0)
    result = np.where(inside, plane, np.minimum.reduce(edges))
    if not np.isfinite(result).all():
        raise ValueError('Nonfinite reference computation')
    return result


def box_triangles(halfsize):
    size = np.asarray(halfsize, dtype=np.float64)
    if size.shape != (3,) or not np.isfinite(size).all() or np.any(size <= 0):
        raise ValueError('Three positive finite box halfsizes required')
    vertices = np.array(list(product((-1., 1.), repeat=3)))*size
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
             (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    faces = np.array([(q[0], q[1], q[2]) for q in quads]+
                     [(q[0], q[2], q[3]) for q in quads], dtype=np.int64)
    return vertices, faces


def compiled_sensing_reference(model, data):
    """Extract declared default-group box/mesh union, offline truth inspection.

    Compiled mesh vertices already include compiler ref/scale/principal-axis
    processing; geom transforms place those vertices. Do NOT reapply mesh_pos
    or mesh_quat. No collision inclusion or source calibration is inferred.
    """
    import mujoco

    option = mujoco.MjvOption()
    vertices, faces, owners, geometry = [], [], [], []
    vertex_count = 0
    for geom in range(model.ngeom):
        if not option.geomgroup[int(model.geom_group[geom])] or model.geom_rgba[geom, 3] <= 0:
            continue
        kind = int(model.geom_type[geom])
        if kind == int(mujoco.mjtGeom.mjGEOM_BOX):
            local, triangles = box_triangles(model.geom_size[geom])
        elif kind == int(mujoco.mjtGeom.mjGEOM_MESH):
            mesh = int(model.geom_dataid[geom])
            vstart, fstart = int(model.mesh_vertadr[mesh]), int(model.mesh_faceadr[mesh])
            local = np.asarray(model.mesh_vert[vstart:vstart+int(model.mesh_vertnum[mesh])], dtype=np.float64)
            triangles = np.asarray(model.mesh_face[fstart:fstart+int(model.mesh_facenum[mesh])], dtype=np.int64)
        else:
            raise ValueError('Unsupported included sensing geom '+str(kind)+' at '+str(geom))
        rotation = np.asarray(data.geom_xmat[geom]).reshape(3, 3)
        world = local @ rotation.T+data.geom_xpos[geom]
        vertices.append(world)
        faces.append(triangles+vertex_count)
        owners.append(np.full(len(triangles), geom, dtype=np.int32))
        vertex_count += len(local)
        geometry.append(dict(id=geom, name=model.geom(geom).name, type=kind,
            group=int(model.geom_group[geom]), triangles=len(triangles),
            automatic_contact_masks=[int(model.geom_contype[geom]), int(model.geom_conaffinity[geom])]))
    if not vertices:
        raise ValueError('No supported sensing reference geometry')
    return np.concatenate(vertices), np.concatenate(faces), np.concatenate(owners), geometry


class TriangleSurfaceIndex:
    """CPU Float32 candidate index with original-double triangle witnesses."""
    def __init__(self, vertices, faces, geom_ids):
        import open3d as o3d

        v = _points(vertices).copy()
        f, owners = np.asarray(faces), np.asarray(geom_ids)
        if (not len(v) or f.ndim != 2 or f.shape[1:] != (3,) or not len(f)
                or f.dtype.kind not in 'iu' or np.min(f) < 0 or np.max(f) >= len(v)
                or owners.shape != (len(f),) or owners.dtype.kind not in 'iu' or np.min(owners) < 0
                or not np.isfinite(v.astype(np.float32)).all()):
            raise ValueError('Nonempty finite vertices, indexed triangles and geom ownership required')
        self.vertices = v
        self.faces = np.asarray(f, dtype=np.int64).copy()
        self.geom_ids = np.asarray(owners, dtype=np.int32).copy()
        for array in (self.vertices, self.faces, self.geom_ids):
            array.setflags(write=False)
        self._o3d = o3d
        self._scene = o3d.t.geometry.RaycastingScene()
        self._scene.add_triangles(o3d.core.Tensor(v.astype(np.float32)),
                                  o3d.core.Tensor(f.astype(np.uint32)))

    def witnesses(self, points):
        p = _points(points)
        if not len(p) or not np.isfinite(p.astype(np.float32)).all():
            raise ValueError('Nonempty finite Float32-query-compatible observation required')
        result = self._scene.compute_closest_points(self._o3d.core.Tensor(p.astype(np.float32)))
        ids = result['primitive_ids'].numpy().astype(np.int64)
        if ids.shape != (len(p),) or np.any(ids < 0) or np.any(ids >= len(self.faces)):
            raise ValueError('Invalid candidate triangle IDs')
        distances = corresponding_triangle_distances(p, self.vertices[self.faces[ids]])
        return dict(distances_m=distances, primitive_ids=ids, geom_ids=self.geom_ids[ids])
