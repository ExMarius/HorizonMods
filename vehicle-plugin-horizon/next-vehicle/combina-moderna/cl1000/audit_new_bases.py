#!/usr/bin/env python3
"""Numerical orientation-only audit of all CL1000 display motion groups.

Requires numpy. Searches display orientations induced by each cuboid and each
vanilla element orientation, then solves a minimum set cover. It ignores item
bounds, pivot translations, UV, paint, transparency and client rendering; it
rounds matrices. It is an audit, not an exporter or a proof of render fidelity.
The groups reflect current independent animations, not possible future changes.
"""
import collections
import json
import zipfile
from pathlib import Path

import numpy as np
import audit_exact_candidates as audit

ROOT = Path(__file__).resolve().parent / 'assets'
OPTIONS = np.unique(np.round(np.asarray(audit.OPTIONS), 7), axis=0)


def motion_group(bone):
    # Seat is rigid on the chassis; each wheel has a distinct pivot/animation.
    return 'body+seat_driver' if bone in ('body', 'seat_driver') else bone


def minimum_bases(matrices):
    """Minimum orientation cover using vanilla element rotations/permutations."""
    matrices = np.asarray(matrices)
    candidates = {}
    for matrix in matrices:
        for option in OPTIONS:
            base = matrix @ option.T
            candidates.setdefault(tuple(np.round(base, 6).ravel()), base)
    masks = set()
    for base in candidates.values():
        relative = np.einsum('ij,njk->nik', base.T, matrices)
        matches = (np.max(np.abs(relative[:, None] - OPTIONS[None]), axis=(2, 3)) < 1e-6).any(axis=1)
        masks.add(sum(1 << i for i, match in enumerate(matches) if match))
    all_bits = (1 << len(matrices)) - 1
    by_bit = [[mask for mask in masks if mask & (1 << i)] for i in range(len(matrices))]
    best = len(matrices)
    visited = {}

    def search(remaining, used):
        nonlocal best
        if not remaining:
            best = min(best, used)
            return
        if used >= best - 1 or visited.get(remaining, best) <= used:
            return
        visited[remaining] = used
        indices = [i for i in range(len(matrices)) if remaining & (1 << i)]
        bit = min(indices, key=lambda i: len(by_bit[i]))
        for mask in sorted(by_bit[bit], key=lambda m: -(m & remaining).bit_count()):
            search(remaining & ~mask, used + 1)

    search(all_bits, 0)
    return best


def main():
    manifest = json.loads((ROOT / 'cl1000-cereale-manifest.json').read_text())
    groups = collections.defaultdict(list)
    unique = collections.defaultdict(dict)
    with zipfile.ZipFile(ROOT / 'cl1000-cereale-parts.zip') as archive:
        for part in manifest['parts']:
            name = part['item_model'].split(':')[1]
            model = json.loads(archive.read(f'assets/vehicle/models/item/{name}.json'))
            assert len(model['elements']) == part['element_count'], name
            group = motion_group(part['bone'])
            groups[group].append(part)
            for element in model['elements']:
                rotation = element.get('rotation')
                if rotation and rotation.get('rescale', False):
                    raise ValueError(f'{name}: rescaled element needs separate analysis')
                matrix = np.asarray(audit.euler(part['rotation_degrees_xyz']))
                if rotation:
                    matrix = matrix @ np.asarray(audit.rot(rotation['axis'], rotation['angle']))
                key = tuple(np.round(matrix, 7).ravel())
                unique[group][key] = unique[group].get(key, 0) + 1
    assert sum(len(parts) for parts in groups.values()) == 22
    assert sum(sum(counts.values()) for counts in unique.values()) == 453
    for group, parts in groups.items():
        matrices = [np.array(key).reshape(3, 3) for key in unique[group]]
        minimum = minimum_bases(matrices)
        ids = ','.join(p['item_model'][-4:] for p in parts)
        print(f'{group}: {len(parts)} displays [{ids}], {sum(unique[group].values())} cuboids, '
              f'{len(matrices)} orientations, numerical minimum {minimum}')
    candidates = audit.redistribution(ROOT)
    for name, choices in candidates.items():
        available = sum(bool(choice) for choice in choices)
        print(f'{name[-4:]}: {available}/{len(choices)} cuboids have existing compatible orientation targets')
    print('Orientation only: bounds, UV, paint, pivot translations and Minecraft rendering not checked.')


if __name__ == '__main__':
    main()
