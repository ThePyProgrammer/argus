"""Post-hoc E24 checker diagnosis; no acquisition, source tuning or permission.

Compare archived witnesses with Trimesh without its default scale tolerance,
and use exact rational closed-triangle squared distances on fixed probes.
The process-local tolerance change is restored; use in this offline tool only.
"""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np
import trimesh


def exact_squared_triangle_distance(point, triangle):
    """Exact distance squared for supplied finite binary floating coordinates."""
    p = tuple(Fraction(float(x)) for x in point)
    a, b, c = (tuple(Fraction(float(x)) for x in v) for v in triangle)
    if any(len(v)!=3 for v in (p,a,b,c)):
        raise ValueError('Three coordinates required')
    def sub(u,v):return tuple(x-y for x,y in zip(u,v))
    def dot(u,v):return sum(x*y for x,y in zip(u,v))
    def cross(u,v):return (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    ab, ac, ap = sub(b,a), sub(c,a), sub(p,a)
    normal = cross(ab,ac)
    n2 = dot(normal,normal)
    candidates = []
    for start,end in ((a,b),(b,c),(c,a)):
        edge,delta = sub(end,start),sub(p,start)
        denominator = dot(edge,edge)
        alpha = max(Fraction(0),min(Fraction(1),dot(delta,edge)/denominator)) if denominator else Fraction(0)
        residual = tuple(x-alpha*y for x,y in zip(delta,edge))
        candidates.append(dot(residual,residual))
    if n2:
        aa,cc,mixed = dot(ab,ab),dot(ac,ac),dot(ab,ac)
        u,v = dot(ap,ab),dot(ap,ac)
        beta,gamma = (cc*u-mixed*v)/n2,(aa*v-mixed*u)/n2
        if beta>=0 and gamma>=0 and beta+gamma<=1:
            candidates.append(dot(ap,normal)**2/n2)
    return min(candidates)


def zero_tolerance_distances(points, triangles):
    """Separate upstream region algorithm, with dimensionful fuzz disabled.

    Global setting is process-local and restored even after errors. This is
    not thread-safe and must not be wired into acquisition/navigation.
    """
    old = trimesh.constants.tol.zero
    try:
        trimesh.constants.tol.zero = 0.
        closest = trimesh.triangles.closest_point(triangles,points)
    finally:
        trimesh.constants.tol.zero = old
    distances = np.linalg.norm(np.asarray(points)-closest,axis=1)
    if not np.isfinite(distances).all():
        raise ValueError('Nonfinite independent checker result')
    return distances


def verify_archive(folder, output):
    folder,output = Path(folder),Path(output)
    if output.exists():
        raise ValueError('Use a fresh verification output')
    started = time.perf_counter()
    report_path = folder/'campaign-report.json'
    report = json.loads(report_path.read_text(encoding='utf-8'))
    if not report['artifact_complete']:
        raise ValueError('Complete archived campaign required; preserve interrupted attempts separately')
    digests = report['artifact_sha256']
    for name,expected in digests.items():
        if Path(name).name!=name or hashlib.sha256((folder/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Archive digest mismatch '+name)
    verification = dict(version='go2_archive_reanalysis_v1',
        original_campaign_sha256=hashlib.sha256(report_path.read_bytes()).hexdigest(),
        original_protocol_acceptance_passed=report['acceptance_passed'],
        interpretation='post_hoc_checker_diagnosis_not_new_reserved_trials',
        default_trimesh_zero_tolerance=trimesh.constants.tol.zero,
        reanalysis_trimesh_zero_tolerance=0.,agreement_limit_m=1e-9,
        source_candidate_and_witnesses_changed=False,operational_evidence_ready=False,
        archive_files_verified=len(digests),views=[])
    for case in report['cases']:
        name = case['case']['name']
        with np.load(folder/(name+'-reference.npz')) as ref:
            vertices,faces = ref['vertices'],ref['faces']
        for original in (v for v in report['views'] if v['case']==name):
            robot = original['robot']
            with np.load(folder/(name+'-'+robot+'-score.npz')) as data:
                points,ids = data['points_world_reference'],data['primitive_ids']
                witnesses,default = data['distances_m'],data['oracle_distances_m']
                triangles = vertices[faces[ids]]
                corrected = zero_tolerance_distances(points,triangles)
                difference = np.abs(corrected-witnesses)
                indices = sorted({0,len(points)//2,len(points)-1,int(np.argmax(np.abs(default-witnesses)))})
                probes = []
                for i in indices:
                    exact = exact_squared_triangle_distance(points[i],triangles[i])
                    distance = math.sqrt(float(exact))
                    probes.append(dict(point_index=i,exact_squared_distance=str(exact),
                        exact_distance_rounded_m=distance,witness_distance_m=float(witnesses[i]),
                        default_checker_distance_m=float(default[i]),corrected_checker_distance_m=float(corrected[i]),
                        witness_exact_disagreement_m=abs(float(witnesses[i])-distance),
                        corrected_exact_disagreement_m=abs(float(corrected[i])-distance)))
                remaining_failures = ([] if original['status']=='passed' else
                    [r for r in original['reason'].split(',') if r!='triangle_oracle_disagreement'])
                row = dict(case=name,robot=robot,original_status=original['status'],original_reason=original['reason'],
                    points=len(points),default_checker_disagreement_m=float(np.max(np.abs(default-witnesses))),
                    corrected_checker_disagreement_m=float(np.max(difference)),exact_probes=probes,
                    max_surface_witness_m=float(np.max(witnesses)),remaining_source_criteria_failures=remaining_failures)
                row['corrected_agreement_passed'] = row['corrected_checker_disagreement_m']<=1e-9 and all(
                    max(p['witness_exact_disagreement_m'],p['corrected_exact_disagreement_m'])<=1e-9 for p in probes)
                verification['views'].append(row)
    verification['corrected_reanalysis_passed'] = len(verification['views'])==16 and all(
        v['corrected_agreement_passed'] and not v['remaining_source_criteria_failures'] for v in verification['views'])
    verification['points_crosschecked'] = sum(v['points'] for v in verification['views'])
    verification['elapsed_wall_s'] = time.perf_counter()-started
    output.write_text(json.dumps(verification,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    return verification


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    report = verify_archive(args.campaign,args.output)
    print(json.dumps({k:v for k,v in report.items() if k!='views'}))
    return 0 if report['corrected_reanalysis_passed'] else 1


if __name__=='__main__':
    raise SystemExit(main())
