import React from 'react';
import {INK, Inked, Soft, useUid} from './ink';

// Toon axolotl, three-quarter view facing right. Origin = centre of the head.
// gills: 0..1 (1 = full feathery gills, 0 = none, for the metamorphosis beat).

const BODY = '#f7b2c8';
const BODY_SH = '#e0849f';
const GILL = '#e0456f';
const GILL_SH = '#b72d55';

const Gill: React.FC<{x: number; y: number; angle: number; len: number}> = ({x, y, angle, len}) => {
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
        {fil.map((f, i) => <path key={`f${i}`} d={fp(f, 1)} stroke={i % 4 < 2 ? GILL : '#ec5f86'} strokeWidth={17 * f.r} />)}
      </g>
      <path d={`M 0 -9 Q ${len * 0.5} -4 ${len + 6} 0 Q ${len * 0.5} 4 0 9 Z`} fill={GILL_SH} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      <path d={`M 6 -3 Q ${len * 0.4} -2 ${len * 0.7} -1`} stroke="#ff9ab4" strokeWidth={3} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const ToonAxolotl: React.FC<{
  x: number;
  y: number;
  s?: number;
  gills?: number;
  expr?: 'happy' | 'shock' | 'sleepy';
  tailWag?: number; // degrees
  flip?: boolean;
  rim?: string;
}> = ({x, y, s = 1, gills = 1, expr = 'happy', tailWag = 0, flip = false, rim = '#bff4ff'}) => {
  const hg = useUid('axh');
  const L = 120 * gills;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <defs>
        <radialGradient id={hg} cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#ffd6e3" />
          <stop offset="1" stopColor={BODY} />
        </radialGradient>
      </defs>
      {/* far-side gills peek above the head */}
      <g opacity={0.95}>
        <Gill x={-40} y={-88} angle={-112} len={L * 0.85} />
        <Gill x={-5} y={-98} angle={-86} len={L * 0.72} />
      </g>
      {/* tail */}
      <g transform={`rotate(${tailWag} -230 40)`}>
        <Inked shape={(p) => <path d="M -230 0 C -330 -60 -470 -50 -560 10 C -470 40 -330 110 -230 80 Z" {...(p as any)} />} fill="#ffc9d8">
          <path d="M -560 10 C -470 40 -330 110 -230 80 L -230 40 C -340 60 -450 40 -560 10 Z" fill={BODY_SH} opacity={0.6} />
        </Inked>
      </g>
      {/* back legs */}
      <Inked shape={(p) => <path d="M -250 60 C -270 110 -280 130 -300 150 L -250 150 C -240 120 -220 100 -205 70 Z" {...(p as any)} />} fill={BODY_SH} />
      {/* body */}
      <Inked shape={(p) => <ellipse cx={-150} cy={40} rx={170} ry={78} {...(p as any)} />} fill={`url(#${hg})`}>
        <ellipse cx={-150} cy={110} rx={200} ry={60} fill={BODY_SH} />
        <path d="M -290 10 Q -200 -40 -60 -20" fill="none" stroke={rim} strokeWidth={10} opacity={0.6} />
      </Inked>
      {/* front legs */}
      <Inked shape={(p) => <path d="M -60 80 C -60 130 -70 150 -90 170 L -40 170 C -30 140 -20 110 -15 80 Z" {...(p as any)} />} fill={BODY} >
        <path d="M -40 80 L -15 80 L -30 170 L -40 170 Z" fill={BODY_SH} />
      </Inked>
      {/* head */}
      <Inked shape={(p) => <ellipse cx={20} cy={0} rx={140} ry={108} {...(p as any)} />} fill={`url(#${hg})`} lw={10}>
        <path d="M 160 -10 C 150 80 40 120 -110 80 L 200 140 Z" fill={BODY_SH} />
        <path d="M -90 -50 Q -40 -100 40 -104" fill="none" stroke={rim} strokeWidth={10} opacity={0.65} strokeLinecap="round" />
      </Inked>
      {/* near-side gills */}
      <Gill x={-92} y={-62} angle={-138} len={L} />
      <Gill x={-112} y={-8} angle={-172} len={L * 1.08} />
      <Gill x={-98} y={46} angle={156} len={L * 0.9} />
      {/* face */}
      <Soft cx={30} cy={44} rx={26} ry={14} fill="#ff6f93" opacity={0.6} blur={5} />
      <Soft cx={140} cy={40} rx={18} ry={11} fill="#ff6f93" opacity={0.5} blur={5} />
      {expr === 'sleepy' ? (
        <g fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round">
          <path d="M 40 -6 Q 62 6 84 -6" />
          <path d="M 120 -8 Q 136 2 152 -8" />
        </g>
      ) : (
        <g>
          <ellipse cx={60} cy={-10} rx={expr === 'shock' ? 24 : 20} ry={expr === 'shock' ? 30 : 26} fill={INK} />
          <circle cx={53} cy={-21} r={8} fill="#fff" />
          <circle cx={66} cy={0} r={4} fill="#fff" />
          <ellipse cx={136} cy={-12} rx={expr === 'shock' ? 18 : 15} ry={expr === 'shock' ? 24 : 21} fill={INK} />
          <circle cx={131} cy={-21} r={6} fill="#fff" />
        </g>
      )}
      {expr === 'shock' ? (
        <ellipse cx={104} cy={50} rx={14} ry={18} fill="#7a2233" stroke={INK} strokeWidth={6} />
      ) : (
        <path d="M 50 40 Q 100 76 156 36" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" />
      )}
    </g>
  );
};
