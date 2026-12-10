import React from 'react';
import {INK, Inked, useUid} from './ink';

// Toon axolotl, three-quarter view facing right. Origin = centre of the head.
// gills: 0..1 (1 = full feathery gills, 0 = none, for the metamorphosis beat).

// Wild type (dark olive, spotted) is what reached Paris in 1864; leucistic (pale) is the later lab strain.
const PAL = {
  wild: {body: '#6f6d49', hi: '#8f8c5f', sh: '#4b4a31', fin: '#807d56', gill: '#8c4258', gillB: '#a4566c', gillSh: '#5c2838', gillHi: '#c27a8e', spot: '#3c3b27'},
  leucistic: {body: '#f1c3cf', hi: '#fde0e7', sh: '#d495a6', fin: '#f6d3dc', gill: '#c9506f', gillB: '#d9688a', gillSh: '#97324e', gillHi: '#f09ab0', spot: ''},
};
type Pal = typeof PAL.wild;

const Gill: React.FC<{x: number; y: number; angle: number; len: number; c: Pal}> = ({x, y, angle, len, c}) => {
  if (len < 4) return null;
  // Feathery frond: a tapering stalk with filaments that shrink towards the tip.
  const n = Math.max(3, Math.round(len / 17));
  const fil: {t: number; side: number; r: number}[] = [];
  for (let i = 0; i < n; i++) {
    const t = 14 + (i / (n - 1)) * (len - 14);
    const r = 1 - 0.55 * (i / (n - 1));
    fil.push({t, side: -1, r}, {t, side: 1, r});
  }
  const fp = (f: {t: number; side: number; r: number}, k: number) =>
    `M ${f.t - 4} 0 Q ${f.t + 6 * f.r} ${f.side * 20 * f.r * k} ${f.t + 16 * f.r} ${f.side * 30 * f.r * k}`;
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle})`}>
      <g fill="none" strokeLinecap="round">
        {fil.map((f, i) => <path key={`o${i}`} d={fp(f, 1)} stroke={INK} strokeWidth={17 * f.r + 6} />)}
        {fil.map((f, i) => <path key={`f${i}`} d={fp(f, 1)} stroke={i % 4 < 2 ? c.gill : c.gillB} strokeWidth={17 * f.r} />)}
      </g>
      <path d={`M 0 -9 Q ${len * 0.5} -4 ${len + 6} 0 Q ${len * 0.5} 4 0 9 Z`} fill={c.gillSh} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      <path d={`M 6 -3 Q ${len * 0.4} -2 ${len * 0.7} -1`} stroke={c.gillHi} strokeWidth={3} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const ToonAxolotl: React.FC<{
  x: number;
  y: number;
  s?: number;
  gills?: number;
  expr?: 'happy' | 'shock' | 'sleepy';
  variant?: 'wild' | 'leucistic';
  tailWag?: number; // degrees
  flip?: boolean;
  rim?: string;
}> = ({x, y, s = 1, gills = 1, expr = 'happy', tailWag = 0, flip = false, rim = '#bff4ff', variant = 'wild'}) => {
  const c = PAL[variant];
  const hg = useUid('axh');
  const L = 120 * gills;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <defs>
        <radialGradient id={hg} cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor={c.hi} />
          <stop offset="1" stopColor={c.body} />
        </radialGradient>
      </defs>
      {/* far-side gills peek above the head */}
      <g opacity={0.95}>
        <Gill x={-40} y={-88} angle={-112} len={L * 0.85} c={c} />
        <Gill x={-5} y={-98} angle={-86} len={L * 0.72} c={c} />
      </g>
      {/* tail */}
      <g transform={`rotate(${tailWag} -230 40)`}>
        <Inked shape={(p) => <path d="M -230 0 C -330 -60 -470 -50 -560 10 C -470 40 -330 110 -230 80 Z" {...(p as any)} />} fill={c.fin}>
          <path d="M -560 10 C -470 40 -330 110 -230 80 L -230 40 C -340 60 -450 40 -560 10 Z" fill={c.sh} opacity={0.6} />
        </Inked>
      </g>
      {/* back legs */}
      <Inked shape={(p) => <path d="M -250 60 C -270 110 -280 130 -300 150 L -250 150 C -240 120 -220 100 -205 70 Z" {...(p as any)} />} fill={c.sh} />
      {/* body */}
      <Inked shape={(p) => <ellipse cx={-150} cy={40} rx={170} ry={78} {...(p as any)} />} fill={`url(#${hg})`}>
        <ellipse cx={-150} cy={110} rx={200} ry={60} fill={c.sh} />
        {c.spot && [[-250, 10, 16], [-190, -10, 12], [-120, 20, 18], [-210, 60, 10], [-70, 0, 11], [-300, 40, 9]].map(([sx, sy, r], i) => (
          <ellipse key={i} cx={sx} cy={sy} rx={r} ry={r * 0.8} fill={c.spot} opacity={0.75} />
        ))}
        <path d="M -290 10 Q -200 -40 -60 -20" fill="none" stroke={rim} strokeWidth={10} opacity={0.6} />
      </Inked>
      {/* front legs */}
      <Inked shape={(p) => <path d="M -60 80 C -60 130 -70 150 -90 170 L -40 170 C -30 140 -20 110 -15 80 Z" {...(p as any)} />} fill={c.body}>
        <path d="M -40 80 L -15 80 L -30 170 L -40 170 Z" fill={c.sh} />
      </Inked>
      {/* head */}
      <Inked shape={(p) => <ellipse cx={20} cy={0} rx={140} ry={108} {...(p as any)} />} fill={`url(#${hg})`} lw={10}>
        <path d="M 160 -10 C 150 80 40 120 -110 80 L 200 140 Z" fill={c.sh} />
        {c.spot && [[-40, -50, 12], [10, -70, 9], [60, -60, 8], [-20, 30, 10], [120, -40, 7]].map(([sx, sy, r], i) => (
          <ellipse key={i} cx={sx} cy={sy} rx={r} ry={r * 0.8} fill={c.spot} opacity={0.7} />
        ))}
        <path d="M -90 -50 Q -40 -100 40 -104" fill="none" stroke={rim} strokeWidth={10} opacity={0.65} strokeLinecap="round" />
      </Inked>
      {/* near-side gills */}
      <Gill x={-92} y={-62} angle={-138} len={L} c={c} />
      <Gill x={-112} y={-8} angle={-172} len={L * 1.08} c={c} />
      <Gill x={-98} y={46} angle={156} len={L * 0.9} c={c} />
      {/* face: small eyes, no blush */}
      {expr === 'sleepy' ? (
        <g fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round">
          <path d="M 48 -12 Q 64 -4 80 -12" />
          <path d="M 128 -14 Q 140 -8 152 -14" />
        </g>
      ) : (
        <g stroke={INK} strokeWidth={6}>
          <circle cx={64} cy={-14} r={expr === 'shock' ? 19 : 15} fill={variant === 'wild' ? '#c9a03a' : '#3a1f2a'} />
          <circle cx={66} cy={-14} r={expr === 'shock' ? 7 : 9} fill={INK} stroke="none" />
          <circle cx={140} cy={-16} r={expr === 'shock' ? 14 : 11} fill={variant === 'wild' ? '#c9a03a' : '#3a1f2a'} />
          <circle cx={141} cy={-16} r={expr === 'shock' ? 5 : 6} fill={INK} stroke="none" />
          <circle cx={58} cy={-21} r={4} fill="#fff" stroke="none" />
          <circle cx={136} cy={-21} r={3} fill="#fff" stroke="none" />
        </g>
      )}
      {expr === 'shock' ? (
        <ellipse cx={112} cy={46} rx={12} ry={15} fill="#4a1c24" stroke={INK} strokeWidth={6} />
      ) : (
        <path d="M 30 36 Q 100 58 166 28" fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" />
      )}
    </g>
  );
};
