import React, {useMemo} from 'react';
import {HostPose, NEUTRAL, mouthPath} from '../rig/HostRig';
import data from './host_parts.json';

// Host built from the traced drawing (tools/trace_host.py). Limbs are not rotated as rigid shapes:
// every path point is moved as a weighted blend of bone transforms (linear blend skinning),
// so the sleeve stays attached at the shoulder and bends smoothly at the elbow.

type P = [number, number];
type TPath = {fill: string; ops: string; pts: number[]};
const PARTS = (data as unknown as {parts: Record<string, TPath[]>}).parts;
// seam slivers: hairline strips the cut left on the body side of the right arm; they fly off when the arm bends
PARTS.armR = PARTS.armR.filter((p) => {
  let x0 = 1e9, x1 = -1e9;
  for (let i = 0; i < p.pts.length; i += 2) { x0 = Math.min(x0, p.pts[i]); x1 = Math.max(x1, p.pts[i]); }
  return !(x1 - x0 < 8 && x1 < 570);
});

const SKIN = '#f7ac83';
const LINE = '#10162e';

// grow: how much of the sleeve width is hidden behind the jacket in the drawing (0 = none)
type Chain = {S: P; E: P; W: P; rs: number; re: number; grow: number; edge: number};
// joints measured on the drawing (image pixels)
const ARM_L: Chain = {S: [146, 690], E: [98, 862], W: [76, 1022], rs: 60, re: 36, grow: 0.5, edge: -92};
const ARM_R: Chain = {S: [592, 652], E: [646, 884], W: [664, 1052], rs: 44, re: 36, grow: 0, edge: 0};

const sub = (a: P, b: P): P => [a[0] - b[0], a[1] - b[1]];
const norm = (a: P): P => { const l = Math.hypot(a[0], a[1]) || 1; return [a[0] / l, a[1] / l]; };
const dot = (a: P, b: P) => a[0] * b[0] + a[1] * b[1];
const ss = (lo: number, hi: number, x: number) => { const t = Math.min(1, Math.max(0, (x - lo) / (hi - lo))); return t * t * (3 - 2 * t); };
const rotAbout = (p: P, c: P, cos: number, sin: number, to: P = c): P => {
  const x = p[0] - c[0], y = p[1] - c[1];
  return [to[0] + x * cos - y * sin, to[1] + x * sin + y * cos];
};

// Rest points with the occluded sleeve width restored, and per-point weights [upper, fore, hand].
// The drawing shows only the part of the sleeve that is not behind the jacket front, so the points are
// pushed towards the body, away from the outer edge, fading out at the shoulder and before the cuff.
const prepare = (paths: TPath[], c: Chain) => {
  const d1 = norm(sub(c.E, c.S)), d2 = norm(sub(c.W, c.E));
  const bis = norm([d1[0] + d2[0], d1[1] + d2[1]]);
  const nrm: P = [d1[1], -d1[0]]; // towards the body for the viewer-left arm
  return paths.map((p) => {
    const n = p.pts.length / 2, w = new Float32Array(n * 3), rest = p.pts.slice();
    for (let i = 0; i < n; i++) {
      const q: P = [p.pts[2 * i], p.pts[2 * i + 1]];
      const u = ss(-c.rs, c.rs * 0.6, dot(sub(q, c.S), d1));
      w[3 * i] = u;
      w[3 * i + 1] = ss(-c.re, c.re, dot(sub(q, c.E), bis));
      w[3 * i + 2] = ss(-14, 14, dot(sub(q, c.W), d2));
      if (c.grow) {
        const fade = ss(-c.rs * 0.4, c.rs * 1.2, dot(sub(q, c.S), d1)) * (1 - ss(-110, -30, dot(sub(q, c.W), d2)));
        const k = Math.max(0, dot(sub(q, c.S), nrm) - c.edge) * c.grow * fade;
        rest[2 * i] += nrm[0] * k;
        rest[2 * i + 1] += nrm[1] * k;
      }
    }
    return {w, rest};
  });
};

const emit = (ops: string, pts: number[]) => {
  let s = '', k = 0;
  for (const op of ops) {
    if (op === 'Z') { s += 'Z'; continue; }
    const n = op === 'C' ? 6 : 2;
    s += op;
    for (let j = 0; j < n; j++) s += (j ? ' ' : '') + pts[k++].toFixed(1);
  }
  return s;
};

const STATIC = Object.fromEntries(Object.entries(PARTS).map(([k, v]) => [k, v.map((p) => emit(p.ops, p.pts))]));

const Flat: React.FC<{name: string}> = ({name}) => (
  <>{PARTS[name].map((p, i) => <path key={i} d={STATIC[name][i]} fill={p.fill} />)}</>
);

// au, af, ah: screen rotation in degrees (clockwise positive) of upper arm, forearm and hand, relative to the drawing
const Arm: React.FC<{name: string; chain: Chain; au: number; af: number; ah: number}> = ({name, chain, au, af, ah}) => {
  const paths = PARTS[name];
  const prep = useMemo(() => prepare(paths, chain), [paths, chain]);
  const r = Math.PI / 180;
  const E2 = rotAbout(chain.E, chain.S, Math.cos(au * r), Math.sin(au * r));
  const W2 = rotAbout(chain.W, chain.E, Math.cos(af * r), Math.sin(af * r), E2);
  const still = au === 0 && af === 0 && ah === 0 && !chain.grow;
  return (
    <>
      {paths.map((p, i) => {
        if (still) return <path key={i} d={STATIC[name][i]} fill={p.fill} />;
        const out = new Array<number>(p.pts.length), wi = prep[i].w, rest = prep[i].rest;
        for (let k = 0; k < p.pts.length / 2; k++) {
          // blend the rotation angle, not the positions: a point half-way through a joint turns half the angle,
          // so the limb keeps its width instead of collapsing
          const u = wi[3 * k], f = wi[3 * k + 1], h = wi[3 * k + 2];
          const a1 = au * u * r;
          let q = rotAbout([rest[2 * k], rest[2 * k + 1]], chain.S, Math.cos(a1), Math.sin(a1));
          if (f > 0) { const a2 = (af - au) * f * r; q = rotAbout(q, E2, Math.cos(a2), Math.sin(a2)); }
          if (h > 0) { const a3 = ah * h * r; q = rotAbout(q, W2, Math.cos(a3), Math.sin(a3)); }
          out[2 * k] = q[0];
          out[2 * k + 1] = q[1];
        }
        return <path key={i} d={emit(p.ops, out)} fill={p.fill} />;
      })}
    </>
  );
};

const EYES: {cx: number; cy: number; rx: number; ry: number}[] = [
  {cx: 169, cy: 351, rx: 64, ry: 84},
  {cx: 382, cy: 355, rx: 78, ry: 86},
];

const FaceOverlay: React.FC<{pose: HostPose; mouthScale?: number}> = ({pose, mouthScale = 1}) => {
  const id = React.useId().replace(/:/g, '');
  const b = pose.blink;
  const m = pose.mouth === 'smile' ? null : mouthPath(pose.mouth);
  return (
    <g>
      {b > 0.02 && EYES.map((e, i) => {
        const top = e.cy - e.ry, yy = top + 2 * e.ry * Math.min(1, b);
        return (
          <g key={i}>
            <clipPath id={`${id}e${i}`}><ellipse cx={e.cx} cy={e.cy} rx={e.rx} ry={e.ry} /></clipPath>
            {b < 0.85 ? (
              <g clipPath={`url(#${id}e${i})`}>
                <rect x={e.cx - e.rx} y={top - 2} width={2 * e.rx} height={yy - top + 2} fill={SKIN} />
                <path d={`M ${e.cx - e.rx} ${yy} Q ${e.cx} ${yy + 14} ${e.cx + e.rx} ${yy}`} stroke={LINE} strokeWidth={12} fill="none" />
              </g>
            ) : (
              <g>
                <ellipse cx={e.cx} cy={e.cy} rx={e.rx} ry={e.ry} fill={SKIN} />
                <path d={`M ${e.cx - e.rx + 12} ${e.cy + 22} Q ${e.cx} ${e.cy + 58} ${e.cx + e.rx - 12} ${e.cy + 22}`} stroke={LINE} strokeWidth={13} strokeLinecap="round" fill="none" />
              </g>
            )}
          </g>
        );
      })}
      {m && (
        <g>
          <ellipse cx={292} cy={484} rx={108} ry={40} fill={SKIN} />
          {m.open ? (
            <g transform={`translate(288 478) scale(1 ${mouthScale}) translate(-288 -478)`}>
              <clipPath id={`${id}m`}><path d={m.d} /></clipPath>
              <path d={m.d} fill="#5b1b26" />
              <g clipPath={`url(#${id}m)`}>
                {m.teeth && <rect x={200} y={440} width={180} height={pose.mouth === 'G' ? 58 : 50} fill="#fff" />}
                {m.tongue && <ellipse cx={288} cy={m.tongue} rx={48} ry={26} fill="#e8736b" />}
              </g>
              <path d={m.d} fill="none" stroke={LINE} strokeWidth={11} strokeLinejoin="round" />
            </g>
          ) : (
            <path d={m.d} fill="none" stroke={LINE} strokeWidth={12} strokeLinecap="round" />
          )}
        </g>
      )}
    </g>
  );
};

// Body with planted feet: everything above the hips takes the full hip move, the legs take a share that
// falls to zero at the ankles, and the knees spread a little when the hips drop.
const HIP: P = [340, 1130];
const ANKLE_Y = 1560;
const Body: React.FC<{dx: number; dy: number; deg: number}> = ({dx, dy, deg}) => {
  const paths = PARTS.body;
  const share = useMemo(() => paths.map((p) => {
    const n = p.pts.length / 2, w = new Float32Array(n);
    for (let i = 0; i < n; i++) w[i] = ss(0, 1, (ANKLE_Y - p.pts[2 * i + 1]) / (ANKLE_Y - HIP[1]));
    return w;
  }), [paths]);
  if (dx === 0 && dy === 0 && deg === 0) return <Flat name="body" />;
  const r = Math.PI / 180;
  return (
    <>
      {paths.map((p, i) => {
        const out = new Array<number>(p.pts.length), w = share[i];
        for (let k = 0; k < p.pts.length / 2; k++) {
          const t = w[k], a = deg * t * r;
          const q = rotAbout([p.pts[2 * k], p.pts[2 * k + 1]], HIP, Math.cos(a), Math.sin(a));
          const knee = t < 1 ? Math.sin(Math.PI * t) * Math.max(0, dy) * 0.5 * (p.pts[2 * k] < HIP[0] ? -1 : 1) : 0;
          out[2 * k] = q[0] + dx * t + knee;
          out[2 * k + 1] = q[1] + dy * t;
        }
        return <path key={i} d={emit(p.ops, out)} fill={p.fill} />;
      })}
    </>
  );
};

// pupils and their highlights are separate traced shapes inside the eye whites
const isPupil = (p: TPath) => {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (let i = 0; i < p.pts.length; i += 2) { x0 = Math.min(x0, p.pts[i]); x1 = Math.max(x1, p.pts[i]); y0 = Math.min(y0, p.pts[i + 1]); y1 = Math.max(y1, p.pts[i + 1]); }
  const inL = x0 > 140 && x1 < 226 && y0 > 295 && y1 < 412, inR = x0 > 340 && x1 < 440 && y0 > 295 && y1 < 415;
  return (inL || inR) && x1 - x0 < 95;
};
const PUPIL = PARTS.head.map(isPupil);

const Head: React.FC<{look: P}> = ({look}) => (
  <>
    {PARTS.head.map((p, i) => (
      <path key={i} d={STATIC.head[i]} fill={p.fill} transform={PUPIL[i] && (look[0] || look[1]) ? `translate(${look[0]} ${look[1]})` : undefined} />
    ))}
  </>
);

// Pose uses the same fields as the first rig; arm angles are read relative to NEUTRAL (the drawing).
export const TracedHost: React.FC<{pose?: Partial<HostPose>; mouthScale?: number}> = ({pose: p, mouthScale}) => {
  const pose = {...NEUTRAL, ...p};
  const armR = <Arm name="armR" chain={ARM_R} au={-(pose.rUpper - NEUTRAL.rUpper)} af={-(pose.rFore - NEUTRAL.rFore)} ah={-(pose.rHand - NEUTRAL.rHand)} />;
  const armL = <Arm name="armL" chain={ARM_L} au={-(pose.lUpper - NEUTRAL.lUpper)} af={-(pose.lFore - NEUTRAL.lFore)} ah={-(pose.lHand - NEUTRAL.lHand)} />;
  const dx = pose.torso * 5, dy = pose.bodyDy, deg = pose.torso * 0.6;
  const upper = `translate(${dx} ${dy}) rotate(${deg} ${HIP[0]} ${HIP[1]})`;
  const look: P = [pose.look[0] + pose.turn * 6, pose.look[1]];
  return (
    <g>
      <g transform={upper}>
        {/* what the head hides: the neck */}
        <ellipse cx={340} cy={574} rx={168} ry={60} fill="#d06f5d" />
        {/* in the drawing the viewer-left sleeve sits behind the jacket front */}
        {!pose.armsFront && armL}
      </g>
      <Body dx={dx} dy={dy} deg={deg} />
      <g transform={upper}>
        {!pose.armsFront && armR}
        <g transform={`translate(${pose.headDx + pose.turn * 10} ${pose.headDy}) rotate(${pose.head} 340 600)`}>
          <Head look={look} />
          <FaceOverlay pose={pose} mouthScale={mouthScale} />
        </g>
        {pose.armsFront && armR}
        {pose.armsFront && armL}
      </g>
    </g>
  );
};
