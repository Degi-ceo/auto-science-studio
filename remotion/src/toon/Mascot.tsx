import React from 'react';
import {INK, Inked, LW, Soft, useUid} from './ink';

// Original mascot: round marshmallow head, explorer's pith helmet, teal jumper.
// Origin = between the feet on the ground. Height about 560 units at s=1.

export type Expr = 'happy' | 'shock' | 'think' | 'laugh' | 'smug';
export type ArmPose = 'down' | 'hold' | 'wave' | 'point' | 'chin';

const SKIN = '#fbfaf7';
const SKIN_SH = '#d9d6e6';
const JUMPER = '#2e9aa8';
const JUMPER_SH = '#1f6f86';
const HAT = '#e2c48a';
const HAT_SH = '#b8955a';
const BAND = '#d4513f';

const Eye: React.FC<{x: number; y: number; lx: number; ly: number; closed?: boolean; big?: boolean}> = ({x, y, lx, ly, closed, big}) => {
  if (closed) {
    return <path d={`M ${x - 26} ${y + 4} Q ${x} ${y - 22} ${x + 26} ${y + 4}`} fill="none" stroke={INK} strokeWidth={11} strokeLinecap="round" />;
  }
  const rx = big ? 31 : 27;
  const ry = big ? 42 : 37;
  return (
    <g>
      <ellipse cx={x + lx} cy={y + ly} rx={rx} ry={ry} fill={INK} />
      <circle cx={x + lx - 9} cy={y + ly - 15} r={big ? 12 : 10.5} fill="#fff" />
      <circle cx={x + lx + 9} cy={y + ly + 14} r={5} fill="#fff" opacity={0.9} />
    </g>
  );
};

const Mouth: React.FC<{expr: Expr}> = ({expr}) => {
  const y = -196;
  switch (expr) {
    case 'shock':
      return (
        <g>
          <ellipse cx={0} cy={y + 8} rx={22} ry={30} fill="#7a2233" stroke={INK} strokeWidth={8} />
          <ellipse cx={0} cy={y + 24} rx={13} ry={9} fill="#ef7f8f" />
        </g>
      );
    case 'laugh':
      return (
        <g>
          <path d={`M -46 ${y - 8} Q 0 ${y - 2} 46 ${y - 8} Q 40 ${y + 48} 0 ${y + 50} Q -40 ${y + 48} -46 ${y - 8} Z`} fill="#7a2233" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
          <path d={`M -24 ${y + 34} Q 0 ${y + 20} 24 ${y + 34} Q 0 ${y + 50} -24 ${y + 34} Z`} fill="#ef7f8f" />
        </g>
      );
    case 'think':
      return <path d={`M -22 ${y + 6} Q 6 ${y} 28 ${y - 4}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />;
    case 'smug':
      return <path d={`M -26 ${y} Q 4 ${y + 22} 32 ${y - 10}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />;
    default:
      return (
        <g>
          <path d={`M -24 ${y - 4} Q 0 ${y + 28} 24 ${y - 4} Z`} fill="#7a2233" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        </g>
      );
  }
};

const Brows: React.FC<{expr: Expr}> = ({expr}) => {
  const p = {fill: 'none', stroke: INK, strokeWidth: 10, strokeLinecap: 'round' as const};
  if (expr === 'shock') return <g {...p}><path d="M -90 -342 Q -62 -362 -32 -348" /><path d="M 32 -348 Q 62 -362 90 -342" /></g>;
  if (expr === 'think') return <g {...p}><path d="M -88 -326 L -34 -332" /><path d="M 34 -344 Q 64 -360 92 -346" /></g>;
  if (expr === 'smug') return <g {...p}><path d="M -88 -322 L -36 -318" /><path d="M 36 -318 L 88 -322" /></g>;
  return null;
};

// Arm as an inked tube from the shoulder to the hand, with a round hand.
const Arm: React.FC<{from: [number, number]; to: [number, number]; bend: number}> = ({from, to, bend}) => {
  const mx = (from[0] + to[0]) / 2 + bend;
  const my = (from[1] + to[1]) / 2 + Math.abs(bend) * 0.3;
  const d = `M ${from[0]} ${from[1]} Q ${mx} ${my} ${to[0]} ${to[1]}`;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={46} strokeLinecap="round" />
      <path d={d} fill="none" stroke={JUMPER} strokeWidth={28} strokeLinecap="round" />
      <Inked shape={(p) => <circle cx={to[0]} cy={to[1]} r={25} {...(p as any)} />} fill={SKIN}>
        <circle cx={to[0] + 10} cy={to[1] + 10} r={22} fill={SKIN_SH} />
      </Inked>
    </g>
  );
};

const ARMS: Record<ArmPose, {l: [number, number]; r: [number, number]; lb: number; rb: number}> = {
  down: {l: [-118, -20], r: [118, -20], lb: -30, rb: 30},
  hold: {l: [-70, -70], r: [70, -70], lb: -60, rb: 60},
  wave: {l: [-118, -20], r: [190, -330], lb: -30, rb: 70},
  point: {l: [-118, -20], r: [250, -200], lb: -30, rb: 10},
  chin: {l: [-118, -20], r: [40, -160], lb: -30, rb: 90},
};

export const Mascot: React.FC<{
  x: number;
  y: number;
  s?: number;
  expr?: Expr;
  arms?: ArmPose;
  look?: [number, number];
  rim?: string; // rim light colour, light from the left
  tilt?: number;
  squash?: number; // 1 = none, <1 squash, >1 stretch
  children?: React.ReactNode; // held prop, drawn between body and arms
}> = ({x, y, s = 1, expr = 'happy', arms = 'down', look = [0, 0], rim = '#ffd59a', tilt = 0, squash = 1, children}) => {
  const hg = useUid('head');
  const a = ARMS[arms];
  const closed = expr === 'laugh';
  return (
    <g transform={`translate(${x} ${y}) scale(${s / Math.sqrt(squash)} ${s * squash}) rotate(${tilt})`}>
      <defs>
        <radialGradient id={hg} cx="0.38" cy="0.32" r="0.8">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor={SKIN} />
        </radialGradient>
      </defs>
      <Soft cx={0} cy={6} rx={150} ry={22} fill="#000" opacity={0.35} blur={10} />
      {/* feet */}
      <Inked shape={(p) => <ellipse cx={-48} cy={-6} rx={40} ry={22} {...(p as any)} />} fill="#3b2a3e" />
      <Inked shape={(p) => <ellipse cx={48} cy={-6} rx={40} ry={22} {...(p as any)} />} fill="#3b2a3e" />
      {/* body */}
      <Inked shape={(p) => <path d="M -92 -140 C -112 -70 -112 -20 -84 -14 L 84 -14 C 112 -20 112 -70 92 -140 Z" {...(p as any)} />} fill={JUMPER}>
        <ellipse cx={90} cy={-50} rx={70} ry={120} fill={JUMPER_SH} />
        <path d="M -98 -120 Q -108 -60 -90 -24" fill="none" stroke={rim} strokeWidth={10} opacity={0.7} />
        <path d="M -60 -40 L 60 -40" stroke={JUMPER_SH} strokeWidth={6} opacity={0.6} />
      </Inked>
      {/* head */}
      <Inked shape={(p) => <ellipse cx={0} cy={-280} rx={178} ry={158} {...(p as any)} />} fill={`url(#${hg})`} lw={LW + 1}>
        <ellipse cx={70} cy={-220} rx={190} ry={150} fill={SKIN_SH} opacity={0.0} />
        <path d="M 178 -330 C 160 -170 60 -120 -120 -140 L 200 -100 Z" fill={SKIN_SH} />
        <path d="M -150 -380 Q -186 -300 -150 -200" fill="none" stroke={rim} strokeWidth={14} opacity={0.75} strokeLinecap="round" />
      </Inked>
      <Soft cx={-112} cy={-222} rx={34} ry={18} fill="#ff8fa6" opacity={0.75} blur={6} />
      <Soft cx={112} cy={-222} rx={34} ry={18} fill="#ff8fa6" opacity={0.75} blur={6} />
      <Brows expr={expr} />
      <Eye x={-62} y={-278} lx={look[0]} ly={look[1]} closed={closed} big={expr === 'shock'} />
      <Eye x={62} y={-278} lx={look[0]} ly={look[1]} closed={closed} big={expr === 'shock'} />
      <Mouth expr={expr} />
      {/* pith helmet */}
      <Inked shape={(p) => <ellipse cx={0} cy={-398} rx={214} ry={40} {...(p as any)} />} fill={HAT}>
        <ellipse cx={30} cy={-380} rx={220} ry={30} fill={HAT_SH} />
      </Inked>
      <Inked shape={(p) => <path d="M -150 -404 C -150 -520 -70 -566 0 -566 C 70 -566 150 -520 150 -404 Z" {...(p as any)} />} fill={HAT}>
        <path d="M 60 -566 C 140 -540 160 -470 150 -404 L 80 -404 C 100 -470 90 -530 60 -566 Z" fill={HAT_SH} />
        <rect x={-160} y={-440} width={320} height={30} fill={BAND} />
        <rect x={80} y={-440} width={80} height={30} fill="#a63a2d" />
        <path d="M -110 -500 Q -80 -540 -40 -552" fill="none" stroke="#fff3d6" strokeWidth={12} strokeLinecap="round" opacity={0.8} />
      </Inked>
      <circle cx={0} cy={-570} r={13} fill={HAT_SH} stroke={INK} strokeWidth={7} />
      {/* held prop sits in front of the body, arms on top */}
      {children}
      <Arm from={[-80, -120]} to={a.l} bend={a.lb} />
      <Arm from={[80, -120]} to={a.r} bend={a.rb} />
    </g>
  );
};
