"""Offline empirical pose/range/history decomposition on preserved scan archives.

Uses diagnostic truth exclusively for measurement. None of these extrema are
certified bounds, calibrated uncertainty estimates, or inputs to live control.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.pose_map_archive import read_scans
from src.exploration.pose_uncertainty import placement_allowance


def decompose(scan):
    estimated, truth, points = scan['estimated'], scan['truth'], scan['points']
    translation = float(np.linalg.norm(estimated[:3, 3] - truth[:3, 3]))
    attitude = float(Rotation.from_matrix(estimated[:3, :3].T @ truth[:3, :3]).magnitude())
    distance = float(np.linalg.norm(points - estimated[:3, 3], axis=1).max(initial=0.))
    correction = truth @ np.linalg.inv(estimated)
    actual = points @ correction[:3, :3].T + correction[:3, 3]
    error = float(np.linalg.norm(points - actual, axis=1).max(initial=0.))
    return dict(time_s=scan['time_s'], points=len(points), translation_m=translation,
                attitude_rad=attitude, range_m=distance,
                attitude_range_term_m=placement_allowance(0., attitude, distance),
                pose_induced_envelope_m=placement_allowance(translation, attitude, distance),
                measured_max_placement_m=error)


def audit(attempt):
    diagnosis = json.loads((attempt / 'diagnosis.json').read_text())
    manifest_path = attempt / 'scans/manifest.json'
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    if not manifest['complete']:
        raise ValueError('Incomplete scan archive')
    robots = {}
    for rid in manifest['robots']:
        rows, history = [], 0.
        for scan in read_scans(attempt / 'scans', rid):
            row = decompose(scan)
            history = max(history, row['pose_induced_envelope_m'])
            row['historical_envelope_m'] = history
            # Current camera translation + historical point envelope only.
            # Excludes the additional mount/stopping-path attitude term.
            row['camera_plus_history_m'] = row['translation_m'] + history
            rows.append(row)
        poses = [r for r in diagnosis['poses'] if r['robot'] == rid]
        full_rank = [r for r in poses if r['registration'].get('accepted')
                     and r['registration'].get('observable_rank') == 6]
        fields = ('translation_m', 'attitude_rad', 'range_m', 'attitude_range_term_m',
                  'pose_induced_envelope_m', 'measured_max_placement_m', 'camera_plus_history_m')
        robots[rid] = dict(scans=len(rows), points=sum(r['points'] for r in rows),
            accepted_full_rank_diagnostic_frames=len(full_rank),
            max_accepted_full_rank_camera_error_m=max((r['camera_translation_error_m'] for r in full_rank), default=None),
            maxima={field: max((r[field] for r in rows), default=None) for field in fields},
            camera_plus_history_above_50mm=sum(r['camera_plus_history_m'] > .05 for r in rows),
            frames=rows)
    return dict(attempt=str(attempt), scope='offline empirical diagnostic measurements; not certified bounds; no live control inputs',
                archive_manifest_sha256=hashlib.sha256(raw).hexdigest(), robots=robots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('attempts', type=Path, nargs='+')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    reports = [audit(attempt) for attempt in args.attempts]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[1]
    report = dict(attempts=reports, source_sha256={name: hashlib.sha256((root / name).read_bytes()).hexdigest()
        for name in ('scripts/audit_pose_uncertainty.py', 'scripts/pose_map_archive.py', 'src/exploration/pose_uncertainty.py')})
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps([dict(attempt=r['attempt'], robots={rid: {k: v for k, v in data.items() if k != 'frames'}
          for rid, data in r['robots'].items()}) for r in reports], indent=2))


if __name__ == '__main__':
    main()
