import React from 'react';
import {INK, Inked, Soft, useUid} from './ink';

// Narrator character: an adult field naturalist (round glasses, messy hair, field jacket).
// Grown-up proportions, small eyes, expression carried by the brows and mouth.
// Origin = between the boots on the ground. About 930 units tall at s=1.

export type NExpr = 'neutral' | 'skeptic' | 'shock' | 'think' | 'grin';
export type NArms = 'down' | 'hold' | 'point' | 'chin' | 'shrug';

const SKIN = '#efcfb2';
const SKIN_SH = '#cf9f83';
const HAIR = '#33241d';
const JACKET = '#55704c';
const JACKET_SH = '#3a5236';
const SHIRT = '#e8dcc2';
const TROUSERS = '#5d4a3a';
const TROUSERS_SH = '#463628';
const BOOT = '#2a211d';

const HY = -800; // head centre

const Brows: React.FC<{e: NExpr}> = ({e}) => {
  const p = {fill: 'none', stroke: HAIR, strokeWidth: 13, strokeLinecap: 'round' as const};
  const L: Record<NExpr, string> = {
    neutral: `M -82 ${HY - 52} Q -54 ${HY - 60} -24 ${HY - 54}`,
    skeptic: `M -82 ${HY - 48} Q -54 ${HY - 50} -24 ${HY - 44}`,
    shock: `M -84 ${HY - 66} Q -56 ${HY - 84} -24 ${HY - 70}`,
    think: `M -82 ${HY - 46} Q -54 ${HY - 42} -26 ${HY - 40}`,
    grin: `M -82 ${HY - 56} Q -54 ${HY - 64} -24 ${HY - 58}`,
  };
  const R: Record<NExpr, string> = {
    neutral: `M 24 ${HY - 54} Q 54 ${HY - 60} 82 ${HY - 52}`,
    skeptic: `M 24 ${HY - 66} Q 56 ${HY - 88} 84 ${HY - 70}`,
    shock: `M 24 ${HY - 70} Q 56 ${HY - 84} 84 ${HY - 66}`,
    think: `M 26 ${HY - 62} Q 56 ${HY - 74} 84 ${HY - 64}`,
    grin: `M 24 ${HY - 58} Q 54 ${HY - 64} 82 ${HY - 56}`,
  };
  return <g {...p}><path d={L[e]} /><path d={R[e]} /></g>;
};

const Mouth: React.FC<{e: NExpr}> = ({e}) => {
  const y = HY + 70;
  const st = {fill: 'none', stroke: INK, strokeWidth: 8, strokeLinecap: 'round' as const};
  if (e === 'shock') return <ellipse cx={4} cy={y + 4} rx={16} ry={20} fill="#5a2026" stroke={INK} strokeWidth={7} />;
  if (e === 'skeptic') return <path d={`M -26 ${y + 4} Q 0 ${y} 30 ${y - 8}`} {...st} />;
  if (e === 'think') return <path d={`M -18 ${y + 4} L 22 ${y + 2}`} {...st} />;
  if (e === 'grin')
    return <path d={`M -36 ${y - 6} Q 0 ${y + 30} 38 ${y - 8} Q 0 ${y + 8} -36 ${y - 6} Z`} fill="#fff" stroke={INK} strokeWidth={7} strokeLinejoin="round" />;
  return <path d={`M -22 ${y + 2} Q 2 ${y + 10} 26 ${y}`} {...st} />;
};

const Sleeve: React.FC<{from: [number, number]; to: [number, number]; bend: number}> = ({from, to, bend}) => {
  const mx = (from[0] + to[0]) / 2 + bend;
  const my = (from[1] + to[1]) / 2 + Math.abs(bend) * 0.35;
  const d = `M ${from[0]} ${from[1]} Q ${mx} ${my} ${to[0]} ${to[1]}`;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={66} strokeLinecap="round" />
      <path d={d} fill="none" stroke={JACKET} strokeWidth={50} strokeLinecap="round" />
      <path d={d} fill="none" stroke={JACKET_SH} strokeWidth={16} strokeLinecap="round" transform="translate(10 6)" opacity={0.7} />
      <Inked shape={(p) => <ellipse cx={to[0]} cy={to[1] + 8} rx={28} ry={32} {...(p as any)} />} fill={SKIN}>
        <ellipse cx={to[0] + 12} cy={to[1] + 18} rx={26} ry={28} fill={SKIN_SH} />
      </Inked>
    </g>
  );
};

const ARMS: Record<NArms, {l: [number, number]; r: [number, number]; lb: number; rb: number}> = {
  down: {l: [-150, -330], r: [150, -330], lb: -30, rb: 30},
  hold: {l: [-80, -430], r: [80, -430], lb: -90, rb: 90},
  point: {l: [-150, -330], r: [340, -700], lb: -30, rb: -20},
  chin: {l: [-60, -440], r: [30, -700], lb: -80, rb: 110},
  shrug: {l: [-230, -520], r: [230, -520], lb: 40, rb: -40},
};

export const Naturalist: React.FC<{
  x: number;
  y: number;
  s?: number;
  expr?: NExpr;
  arms?: NArms;
  look?: [number, number];
  rim?: string;
  tilt?: number;
  headOnly?: boolean;
  children?: React.ReactNode;
}> = ({x, y, s = 1, expr = 'neutral', arms = 'down', look = [0, 0], rim = '#ffcf8a', tilt = 0, headOnly = false, children}) => {
  const a = ARMS[arms];
  const lens = useUid('lens');
  const eyeR = expr === 'shock' ? 12 : 9;
  return (
    <g transform={`translate(${x} ${y}) scale(${s}) rotate(${tilt})`}>
      <defs>
        <radialGradient id={lens} cx="0.3" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#ffffff" stopOpacity={0.35} />
          <stop offset="1" stopColor="#bfe0ff" stopOpacity={0.08} />
        </radialGradient>
      </defs>
      {!headOnly && (
        <g>
          <Soft cx={0} cy={4} rx={190} ry={24} fill="#000" opacity={0.4} blur={10} />
          {/* legs */}
          <Inked shape={(p) => <path d="M -96 -330 L -100 -40 L -20 -40 L -8 -300 Z" {...(p as any)} />} fill={TROUSERS}>
            <path d="M -40 -330 L -30 -40 L -20 -40 L -8 -300 Z" fill={TROUSERS_SH} />
          </Inked>
          <Inked shape={(p) => <path d="M 8 -300 L 20 -40 L 100 -40 L 96 -330 Z" {...(p as any)} />} fill={TROUSERS}>
            <path d="M 60 -330 L 70 -40 L 100 -40 L 96 -330 Z" fill={TROUSERS_SH} />
          </Inked>
          <Inked shape={(p) => <path d="M -112 -54 L -12 -54 L -6 -2 L -130 -2 C -140 -20 -130 -44 -112 -54 Z" {...(p as any)} />} fill={BOOT} />
          <Inked shape={(p) => <path d="M 12 -54 L 112 -54 C 130 -44 140 -20 130 -2 L 6 -2 Z" {...(p as any)} />} fill={BOOT} />
          {/* jacket */}
          <Inked shape={(p) => <path d="M -130 -650 C -160 -560 -150 -380 -130 -300 L 130 -300 C 150 -380 160 -560 130 -650 C 60 -676 -60 -676 -130 -650 Z" {...(p as any)} />} fill={JACKET}>
            <path d="M 60 -680 C 150 -600 160 -420 130 -300 L 70 -300 C 100 -420 100 -560 60 -680 Z" fill={JACKET_SH} />
            <path d="M -142 -620 C -158 -520 -150 -400 -136 -320" fill="none" stroke={rim} strokeWidth={10} opacity={0.55} />
            <path d="M -50 -672 L 0 -560 L 50 -672 Z" fill={SHIRT} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M 0 -560 L 0 -300" stroke={JACKET_SH} strokeWidth={8} />
            <rect x={-110} y={-470} width={70} height={56} rx={8} fill="none" stroke={JACKET_SH} strokeWidth={6} />
            <rect x={40} y={-470} width={70} height={56} rx={8} fill="none" stroke={INK} strokeWidth={5} opacity={0.4} />
            <path d="M -130 -330 L 130 -330" stroke={INK} strokeWidth={6} opacity={0.5} />
          </Inked>
          {/* satchel strap */}
          <path d="M -110 -650 L 110 -330" stroke={INK} strokeWidth={26} strokeLinecap="round" />
          <path d="M -110 -650 L 110 -330" stroke="#8a5a34" strokeWidth={14} strokeLinecap="round" />
        </g>
      )}
      {/* neck + head */}
      <Inked shape={(p) => <rect x={-34} y={HY + 90} width={68} height={70} {...(p as any)} />} fill={SKIN_SH} />
      <Inked shape={(p) => <ellipse cx={-104} cy={HY + 8} rx={20} ry={30} {...(p as any)} />} fill={SKIN} />
      <Inked shape={(p) => <ellipse cx={104} cy={HY + 8} rx={20} ry={30} {...(p as any)} />} fill={SKIN_SH} />
      <Inked shape={(p) => <path d={`M -104 ${HY - 30} C -110 ${HY - 130} 110 ${HY - 130} 104 ${HY - 30} C 104 ${HY + 70} 60 ${HY + 128} 0 ${HY + 128} C -60 ${HY + 128} -104 ${HY + 70} -104 ${HY - 30} Z`} {...(p as any)} />} fill={SKIN} lw={10}>
        <path d={`M 104 ${HY - 60} C 100 ${HY + 60} 60 ${HY + 120} -40 ${HY + 130} L 140 ${HY + 140} L 140 ${HY - 60} Z`} fill={SKIN_SH} />
        <path d={`M -100 ${HY - 40} Q -112 ${HY + 30} -80 ${HY + 90}`} fill="none" stroke={rim} strokeWidth={10} opacity={0.6} />
      </Inked>
      {/* hair */}
      <Inked shape={(p) => <path d={`M -112 ${HY - 10} C -130 ${HY - 110} -60 ${HY - 170} 10 ${HY - 160} C 60 ${HY - 186} 130 ${HY - 140} 116 ${HY - 40} C 100 ${HY - 80} 70 ${HY - 96} 40 ${HY - 92} C 20 ${HY - 120} -20 ${HY - 100} -40 ${HY - 90} C -70 ${HY - 100} -96 ${HY - 70} -112 ${HY - 10} Z`} {...(p as any)} />} fill={HAIR}>
        <path d={`M -80 ${HY - 130} Q -20 ${HY - 170} 40 ${HY - 160}`} fill="none" stroke="#6a4a3a" strokeWidth={10} strokeLinecap="round" />
      </Inked>
      <Brows e={expr} />
      {/* eyes behind glasses */}
      <ellipse cx={-50 + look[0]} cy={HY - 4 + look[1]} rx={eyeR} ry={eyeR * 1.25} fill={INK} />
      <ellipse cx={50 + look[0]} cy={HY - 4 + look[1]} rx={eyeR} ry={eyeR * 1.25} fill={INK} />
      {expr === 'skeptic' && <path d={`M -72 ${HY - 14} L -28 ${HY - 10}`} stroke={SKIN_SH} strokeWidth={12} strokeLinecap="round" />}
      <g fill={`url(#${lens})`} stroke={INK} strokeWidth={8}>
        <circle cx={-50} cy={HY - 2} r={38} />
        <circle cx={50} cy={HY - 2} r={38} />
      </g>
      <path d={`M -12 ${HY - 6} Q 0 ${HY - 16} 12 ${HY - 6}`} fill="none" stroke={INK} strokeWidth={7} />
      <path d={`M -64 ${HY - 22} L -48 ${HY - 32}`} stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.8} />
      <path d={`M 36 ${HY - 22} L 52 ${HY - 32}`} stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.8} />
      {/* nose */}
      <path d={`M 4 ${HY + 18} Q 18 ${HY + 40} 2 ${HY + 46}`} fill="none" stroke={SKIN_SH} strokeWidth={8} strokeLinecap="round" />
      <Mouth e={expr} />
      {!headOnly && (
        <g>
          {children}
          <Sleeve from={[-112, -620]} to={a.l} bend={a.lb} />
          <Sleeve from={[112, -620]} to={a.r} bend={a.rb} />
        </g>
      )}
    </g>
  );
};
