import React, {useMemo} from 'react';
import {HostPose, NEUTRAL, mouthPath} from '../rig/HostRig';
import data from './host_parts.json';

// Host built from the traced drawing (tools/trace_host.py). Limbs are not rotated as rigid shapes:
// every path point is moved as a weighted blend of bone transforms (linear blend skinning),
// so the sleeve stays attached at the shoulder and bends smoothly at the elbow.

type P = [number, number];
type TPath = {fill: string; ops: string; pts: number[]};
const PARTS = (data as unknown as {parts: Record<string, TPath[]>}).parts;

const SKIN = '#f7ac83';
const LINE = '#10162e';

// grow: how much of the sleeve width is hidden behind the jacket in the drawing (0 = none)
type Chain = {S: P; E: P; W: P; rs: number; re: number; grow: number; edge: number};
// joints measured on the drawing (image pixels)
const ARM_L: Chain = {S: [146, 690], E: [98, 862], W: [76, 1022], rs: 75, re: 46, grow: 0.5, edge: -92};
const ARM_R: Chain = {S: [604, 704], E: [646, 884], W: [664, 1052], rs: 80, re: 50, grow: 0, edge: 0};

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

const FaceOverlay: React.FC<{pose: HostPose}> = ({pose}) => {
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
            <g>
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

// Pose uses the same fields as the first rig; arm angles are read relative to NEUTRAL (the drawing).
export const TracedHost: React.FC<{pose?: Partial<HostPose>}> = ({pose: p}) => {
  const pose = {...NEUTRAL, ...p};
  const armR = <Arm name="armR" chain={ARM_R} au={-(pose.rUpper - NEUTRAL.rUpper)} af={-(pose.rFore - NEUTRAL.rFore)} ah={-(pose.rHand - NEUTRAL.rHand)} />;
  const armL = <Arm name="armL" chain={ARM_L} au={-(pose.lUpper - NEUTRAL.lUpper)} af={-(pose.lFore - NEUTRAL.lFore)} ah={-(pose.lHand - NEUTRAL.lHand)} />;
  return (
    <g transform={`translate(0 ${pose.bodyDy})`}>
      <g transform={`rotate(${pose.torso * 0.4} 340 1500)`}>
        {/* what the head hides: dark collar gap and the neck */}
        <path d="M 205 550 L 205 612 L 260 620 L 340 622 L 420 616 L 470 606 L 506 588 L 522 570 L 522 550 Z" fill={LINE} />
        <ellipse cx={338} cy={598} rx={96} ry={44} fill="#d06f5d" />
        {/* in the drawing the viewer-left sleeve sits behind the jacket front */}
        {!pose.armsFront && armL}
        <Flat name="body" />
        {!pose.armsFront && armR}
        <g transform={`translate(${pose.headDx} ${pose.headDy}) rotate(${pose.head} 340 600)`}>
          <Flat name="head" />
          <FaceOverlay pose={pose} />
        </g>
        {pose.armsFront && armR}
        {pose.armsFront && armL}
      </g>
    </g>
  );
};
