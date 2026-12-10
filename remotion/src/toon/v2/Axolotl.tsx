import React from 'react';
import {INK, LW} from './style';
import {Boil, ell, Piece, Pieces, seg, V} from './rig';

// Axolotl, side view facing right. Origin = centre of the head.
// The body is built along a spine that undulates with `phase`, so it can swim.
// gills 1→0 and fin 1→0 play the metamorphosis (gills and tail fin are resorbed).

export const AXO = {
  wild: {body: '#6f7a3c', belly: '#b9b77a', back: '#4d5a28', fin: '#93a05c', finSh: '#76844a', spot: '#333d1a', gill: '#b8405f', gillB: '#d25a7a', gillSh: '#7c2440', gillHi: '#f29ab2', iris: '#d2a53c'},
  leucistic: {body: '#f3c5d0', belly: '#fde6ec', back: '#dfa0b0', fin: '#f8d8e0', finSh: '#e8b4c2', spot: '', gill: '#cc5373', gillB: '#de6f8e', gillSh: '#983450', gillHi: '#f6aabc', iris: '#40222c'},
};
type Pal = typeof AXO.wild;

const WIDTH: [number, number][] = [[0, 60], [0.1, 74], [0.28, 78], [0.5, 56], [0.7, 32], [0.86, 17], [1, 5]];
const FIN_TOP: [number, number][] = [[0, 0], [0.2, 0], [0.34, 22], [0.7, 50], [0.92, 34], [1, 0]];
const FIN_BOT: [number, number][] = [[0, 0], [0.5, 0], [0.62, 18], [0.8, 36], [0.94, 22], [1, 0]];
const table = (t: [number, number][], s: number) => {
  for (let i = 1; i < t.length; i++) {
    if (s <= t[i][0]) {
      const u = (s - t[i - 1][0]) / (t[i][0] - t[i - 1][0]);
      return t[i - 1][1] + (t[i][1] - t[i - 1][1]) * u;
    }
  }
  return t[t.length - 1][1];
};

// Smooth closed path through points (quadratic curves through midpoints).
const smooth = (pts: V[]) => {
  const n = pts.length;
  const mid = (a: V, b: V): V => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const m0 = mid(pts[n - 1], pts[0]);
  let d = `M ${m0[0].toFixed(1)} ${m0[1].toFixed(1)}`;
  for (let i = 0; i < n; i++) {
    const m = mid(pts[i], pts[(i + 1) % n]);
    d += ` Q ${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)} ${m[0].toFixed(1)} ${m[1].toFixed(1)}`;
  }
  return d + ' Z';
};

const Gill: React.FC<{x: number; y: number; angle: number; len: number; c: Pal}> = ({x, y, angle, len, c}) => {
  if (len < 6) return null;
  const n = Math.max(3, Math.round(len / 16));
  const fil: {t: number; side: number; r: number}[] = [];
  for (let i = 0; i < n; i++) {
    const t = 14 + (i / (n - 1)) * (len - 14);
    const r = 1 - 0.55 * (i / (n - 1));
    fil.push({t, side: -1, r}, {t, side: 1, r});
  }
  const fp = (f: {t: number; side: number; r: number}) => `M ${f.t - 4} 0 Q ${f.t + 6 * f.r} ${f.side * 20 * f.r} ${f.t + 17 * f.r} ${f.side * 31 * f.r}`;
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle})`}>
      <g fill="none" strokeLinecap="round">
        {fil.map((f, i) => <path key={`o${i}`} d={fp(f)} stroke={INK} strokeWidth={17 * f.r + 7} />)}
        {fil.map((f, i) => <path key={`f${i}`} d={fp(f)} stroke={i % 4 < 2 ? c.gill : c.gillB} strokeWidth={17 * f.r} />)}
      </g>
      <path d={`M 0 -10 Q ${len * 0.5} -4 ${len + 6} 0 Q ${len * 0.5} 4 0 10 Z`} fill={c.gillSh} stroke={INK} strokeWidth={LW.inner} strokeLinejoin="round" />
      <path d={`M 6 -3 Q ${len * 0.4} -2 ${len * 0.7} -1`} stroke={c.gillHi} strokeWidth={3} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const Axolotl: React.FC<{
  x: number;
  y: number;
  s?: number;
  phase?: number; // swim cycle 0..1
  swim?: number; // 0 = resting, 1 = full undulation
  gills?: number;
  fin?: number;
  variant?: keyof typeof AXO;
  expr?: 'calm' | 'alert' | 'sleepy';
  flip?: boolean;
  frame?: number;
  boil?: boolean;
}> = ({x, y, s = 1, phase = 0, swim = 0.6, gills = 1, fin = 1, variant = 'wild', expr = 'calm', flip = false, frame = 0, boil = true}) => {
  const c = AXO[variant];
  const L = 560;
  const N = 22;
  const w2 = phase * Math.PI * 2;
  const spine: V[] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    spine.push([-40 - t * L, 26 + swim * 46 * Math.pow(t, 1.4) * Math.sin(t * 7.2 - w2)]);
  }
  const top: V[] = spine.map((p, i) => [p[0], p[1] - table(WIDTH, i / N)]);
  const bot: V[] = spine.map((p, i) => [p[0], p[1] + table(WIDTH, i / N) * 0.92]);
  const finT: V[] = spine.map((p, i) => [p[0], p[1] - table(WIDTH, i / N) - table(FIN_TOP, i / N) * fin]);
  const finB: V[] = spine.map((p, i) => [p[0], p[1] + table(WIDTH, i / N) * 0.92 + table(FIN_BOT, i / N) * fin]);
  const bodyD = smooth([...top, ...bot.slice().reverse()]);
  const finD = smooth([...finT, ...finB.slice().reverse()]);
  const bellyD = smooth([...spine.map((p, i): V => [p[0], p[1] + table(WIDTH, i / N) * 0.3]), ...bot.slice().reverse().map((p): V => [p[0], p[1] + 30])]);
  const backD = smooth([...top.map((p): V => [p[0], p[1] - 30]), ...spine.map((p, i): V => [p[0], p[1] - table(WIDTH, i / N) * 0.62]).reverse()]);

  const at = (t: number): V => spine[Math.round(t * N)];
  const leg = (t: number, ph: number, far: boolean): Piece[] => {
    const r = at(t);
    const root: V = [r[0], r[1] + table(WIDTH, t) * 0.6];
    const sw = Math.sin(w2 + ph) * 16 * (0.3 + swim);
    const knee: V = [root[0] - 22 + sw * 0.4, root[1] + 46];
    const foot: V = [knee[0] + 26 + sw, knee[1] + 40];
    const fill = far ? c.back : c.body;
    return [
      ...[-34, 0, 34].map((a): Piece => ({
        d: seg(foot, [foot[0] + Math.cos(((a + 20) * Math.PI) / 180) * 26, foot[1] + Math.sin(((a + 20) * Math.PI) / 180) * 26]),
        w: 11, fill,
      })),
      {d: `${seg(root, knee)} L ${foot[0].toFixed(1)} ${foot[1].toFixed(1)}`, w: 26, fill, shade: far ? undefined : c.back},
    ];
  };

  const G = 124 * gills;
  const sway = (d: number) => Math.sin(w2 - d) * 7 * (0.4 + swim);
  const headD = 'M -96 -8 C -98 -66 -40 -96 30 -94 C 104 -92 160 -54 164 4 C 166 52 116 86 36 88 C -40 90 -94 52 -96 -8 Z';
  const spots: V[] = [[0.12, -0.5], [0.2, -0.2], [0.27, -0.6], [0.36, -0.3], [0.45, -0.55], [0.55, -0.2], [0.63, -0.5], [0.74, -0.2]];

  const art = (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {/* far-side gills and legs */}
      <Gill x={-20} y={-84} angle={-112 + sway(0.6)} len={G * 0.85} c={c} />
      <Gill x={14} y={-90} angle={-86 + sway(0.9)} len={G * 0.7} c={c} />
      <Pieces lw={LW.inner} items={[...leg(0.2, 2.2, true), ...leg(0.5, 5.2, true)]} />
      {/* tail fin, body, head as one silhouette */}
      <Pieces items={[
        {d: finD, fill: c.fin, inner: <path d={bodyD} fill={c.finSh} transform="translate(0 26)" opacity={0.6} />},
        {
          d: bodyD,
          fill: c.body,
          inner: (
            <>
              <path d={bellyD} fill={c.belly} />
              <path d={backD} fill={c.back} opacity={0.75} />
              {c.spot && spots.map(([t, o], i) => {
                const p = at(t);
                const r = 8 + (i % 3) * 4;
                return <ellipse key={i} cx={p[0]} cy={p[1] + table(WIDTH, t) * o} rx={r * 1.2} ry={r} fill={c.spot} opacity={0.75} />;
              })}
              {[0.3, 0.36, 0.42, 0.48, 0.54].map((t) => {
                const p = at(t);
                const w = table(WIDTH, t);
                return <path key={t} d={`M ${p[0]} ${p[1] - w * 0.45} Q ${p[0] - 8} ${p[1] + w * 0.1} ${p[0]} ${p[1] + w * 0.55}`} fill="none" stroke={c.back} strokeWidth={LW.detail} opacity={0.55} />;
              })}
            </>
          ),
        },
        {
          d: headD,
          fill: c.body,
          inner: (
            <>
              <path d="M -110 30 C -40 60 80 60 180 10 L 180 110 L -110 110 Z" fill={c.belly} />
              <path d="M -110 -110 L 180 -110 L 180 -50 C 100 -84 -20 -86 -110 -40 Z" fill={c.back} opacity={0.75} />
              {c.spot && [[-50, -44, 11], [0, -62, 8], [54, -58, 9], [104, -40, 7], [-66, -4, 8]].map(([sx, sy, r], i) => (
                <ellipse key={i} cx={sx} cy={sy} rx={r * 1.2} ry={r} fill={c.spot} opacity={0.75} />
              ))}
            </>
          ),
        },
      ]} />
      {/* near-side legs */}
      <Pieces lw={LW.inner} items={[...leg(0.16, 0, false), ...leg(0.46, 3.1, false)]} />
      {/* near-side gills */}
      <Gill x={-70} y={-58} angle={-140 + sway(0)} len={G} c={c} />
      <Gill x={-90} y={-8} angle={-176 + sway(0.4)} len={G * 1.08} c={c} />
      <Gill x={-74} y={42} angle={152 + sway(0.8)} len={G * 0.9} c={c} />
      {/* face */}
      <path d="M 10 34 C 60 56 120 50 160 20" fill="none" stroke={INK} strokeWidth={LW.inner + 1} strokeLinecap="round" />
      <path d="M 10 34 q -8 -4 -10 -12" fill="none" stroke={INK} strokeWidth={LW.inner} strokeLinecap="round" />
      <circle cx={150} cy={-14} r={3.5} fill={INK} />
      {expr === 'sleepy' ? (
        <path d="M 62 -20 Q 80 -10 98 -20" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" />
      ) : (
        <g>
          <circle cx={80} cy={-22} r={expr === 'alert' ? 22 : 19} fill={c.iris} stroke={INK} strokeWidth={LW.inner} />
          <circle cx={83} cy={-22} r={expr === 'alert' ? 8 : 11} fill={INK} />
          <circle cx={74} cy={-30} r={5.5} fill="#fff" />
        </g>
      )}
    </g>
  );
  return boil ? <Boil frame={frame}>{art}</Boil> : art;
};
