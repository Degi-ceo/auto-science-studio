"""Trace the approved host drawing into vector parts for the skinned rig.

Geometry comes from the drawing, not from hand-typed coordinates:
the PNG is cut into parts along the dark seam lines, each part is traced
with VTracer (MIT) and written as absolute bezier points to JSON.

Usage: python3 tools/trace_host.py channel/host/stand.png remotion/src/toon/traced/host_parts.json
Needs: pip install vtracer pillow numpy
"""
import json
import re
import sys

import numpy as np
import vtracer
from PIL import Image, ImageDraw

W, H = 751, 1700

# Cut lines measured on a gridded 2x zoom of the drawing (image pixels).
ARM_L_SEAM = [(176, 596), (160, 640), (155, 700), (150, 760), (146, 820), (138, 880), (128, 940), (121, 985),
              (124, 1012), (132, 1060), (140, 1100), (140, 1270)]
ARM_R_SEAM = [(542, 586), (530, 640), (520, 700), (513, 760), (524, 800), (545, 840), (560, 872), (563, 900),
              (572, 950), (578, 1000), (588, 1030), (587, 1090), (562, 1120), (562, 1300)]
CHIN = [(0, 455), (58, 470), (78, 528), (108, 566), (150, 590), (200, 605), (260, 612), (340, 614), (420, 608),
        (470, 598), (506, 580), (536, 553), (562, 520), (590, 478), (640, 470), (751, 470)]

PARTS = {
    'head': [(0, 0)] + CHIN + [(W, 0)],
    'armL': [(0, 596)] + ARM_L_SEAM + [(0, 1270)],
    'armR': [(W, 586)] + ARM_R_SEAM + [(W, 1300)],
}
ORDER = ['body', 'armL', 'armR', 'head']

NUM = re.compile(r'-?\d+(?:\.\d+)?')
TOK = re.compile(r'([MLCZ])([^MLCZ]*)')


def parse(svg: str, min_area: float):
    out = []
    for m in re.finditer(r'<path d="([^"]+)" fill="([^"]+)"(?: transform="translate\(([-\d.]+),([-\d.]+)\)")?', svg):
        d, fill, tx, ty = m.group(1), m.group(2), float(m.group(3) or 0), float(m.group(4) or 0)
        ops, pts = '', []
        for op, args in TOK.findall(d):
            nums = [float(x) for x in NUM.findall(args)]
            n = {'M': 2, 'L': 2, 'C': 6, 'Z': 0}[op]
            if n == 0:
                ops += 'Z'
                continue
            for i in range(0, len(nums), n):
                ops += op if not (op == 'M' and i > 0) else 'L'
                for j in range(0, n, 2):
                    pts += [round(nums[i + j] + tx, 1), round(nums[i + j + 1] + ty, 1)]
        xs, ys = pts[0::2], pts[1::2]
        if (max(xs) - min(xs)) * (max(ys) - min(ys)) < min_area:
            continue
        out.append({'fill': fill, 'ops': ops, 'pts': pts})
    return out


def main(src: str, dst: str) -> int:
    im = Image.open(src).convert('RGBA')
    if im.size != (W, H):
        print(f'error: expected {W}x{H}, got {im.size}', file=sys.stderr)
        return 1
    px = np.asarray(im).copy()
    # hard alpha edge: the soft fringe traces as a dark halo
    px[..., 3] = np.where(px[..., 3] > 127, 255, 0)
    masks = {}
    taken = np.zeros((H, W), bool)
    for name, poly in PARTS.items():
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        mm = (np.asarray(m) > 0) & ~taken
        masks[name] = mm
        taken |= mm
    masks['body'] = ~taken
    cfg = vtracer.Config(hierarchical='stacked', mode='spline', filter_speckle=8, color_precision=6,
                         layer_difference=16, path_precision=1, optimize=0)
    parts = {}
    for name in ORDER:
        p = px.copy()
        p[~masks[name], 3] = 0
        p[p[..., 3] == 0] = 0
        svg = cfg.convert_pixels(p.tobytes(), W, H)
        parts[name] = parse(svg, 30)
        if not parts[name]:
            print(f'error: part {name} traced empty', file=sys.stderr)
            return 1
        print(name, len(parts[name]), 'paths', sum(len(q['pts']) for q in parts[name]) // 2, 'points')
    with open(dst, 'w') as f:
        json.dump({'width': W, 'height': H, 'source': src, 'order': ORDER, 'parts': parts}, f, separators=(',', ':'))
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
