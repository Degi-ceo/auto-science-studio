import React from 'react';
import {INK, Inked, LW, Soft, useUid} from './ink';

// Original mascot: round marshmallow head, explorer's pith helmet, teal jumper.
// Origin = between the feet on the ground. Height about 560 units at s=1.

export type Expr = 'happy' | 'shock' | 'think' | 'laugh' | 'smug';
export type ArmPose = 'down' | 'hold' | 'wave' | 'point' | 'chin';

const SKIN = '#fbfaf7';
const SKIN_SH = '#d9d6e6';
const JUMPER = '#6f7f3c';
const JUMPER_SH = '#4c5a27';
const HAT = '#e2c48a';
const HAT_SH = '#b8955a';
const BAND = '#d4513f';

const Eye: React.FC<{x: number; y: number; lx: number; ly: number; closed?: boolean; big?: boolean; lid: number; side: number}> = ({x, y, lx, ly, closed, big, lid, side}) => {
  if (closed) {
    return <path d={`M ${x - 26} ${y + 4} Q ${x} ${y - 22} ${x + 26} ${y + 4}`} fill="none" stroke={INK} strokeWidth={11} strokeLinecap="round" />;
  }
  const rx = big ? 29 : 24;
  const ry = big ? 39 : 32;
  // upper lid covers the top `lid` fraction of the eye, slanted towards the outer corner
  const top = y - ry - 8;
  const ly0 = y - ry + 2 * ry * lid;
  const tiltIn = side * 6;
  const id = useUid('lid');
  const below = `M ${x - rx - 20} ${ly0 - tiltIn} Q ${x} ${ly0 - 6} ${x + rx + 20} ${ly0 + tiltIn} L ${x + rx + 20} ${y + ry + 30} L ${x - rx - 20} ${y + ry + 30} Z`;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <path d={lid > 0 ? below : `M ${x - 200} ${top - 50} h 400 v 400 h -400 Z`} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <ellipse cx={x + lx} cy={y + ly} rx={rx} ry={ry} fill={INK} />
        <circle cx={x + lx - 8} cy={y + ly - 10 + ry * lid * 0.8} r={big ? 11 : 9} fill="#fff" />
        <circle cx={x + lx + 8} cy={y + ly + 14} r={4.5} fill="#fff" opacity={0.9} />
      </g>
      {lid > 0 && (
        <path d={`M ${x - rx - 4} ${ly0 - tiltIn} Q ${x} ${ly0 - 6} ${x + rx + 4} ${ly0 + tiltIn}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />
      )}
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
  const p = {fill: 'none', stroke: INK, strokeWidth: 15, strokeLinecap: 'round' as const};
  if (expr === 'shock') return <g {...p}><path d="M -98 -346 Q -66 -372 -30 -352" /><path d="M 30 -352 Q 66 -372 98 -346" /></g>;
  if (expr === 'think') return <g {...p}><path d="M -96 -318 L -32 -326" /><path d="M 30 -340 Q 66 -366 98 -344" /></g>;
  if (expr === 'smug') return <g {...p}><path d="M -96 -330 Q -62 -334 -30 -318" /><path d="M 30 -346 Q 66 -364 98 -340" /></g>;
  if (expr === 'laugh') return <g {...p}><path d="M -94 -336 Q -62 -350 -32 -338" /><path d="M 32 -338 Q 62 -350 94 -336" /></g>;
  return <g {...p}><path d="M -96 -322 Q -62 -336 -30 -326" /><path d="M 30 -326 Q 62 -336 96 -322" /></g>;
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
  legs?: number; // leg length; 0 = original stubby proportions
  stride?: number; // -1..1 walking pose
  blink?: boolean;
}> = ({x, y, s = 1, expr = 'smug', arms = 'down', look = [0, 0], rim = '#ffd59a', tilt = 0, squash = 1, children, legs = 230, stride = 0, blink = false}) => {
  const hg = useUid('head');
  const a = ARMS[arms];
  const closed = expr === 'laugh' || blink;
  const lid = expr === 'shock' ? 0 : expr === 'smug' ? 0.42 : expr === 'think' ? 0.32 : 0.22;
  return (
    <g transform={`translate(${x} ${y}) scale(${s / Math.sqrt(squash)} ${s * squash}) rotate(${tilt})`}>
      <defs>
        <radialGradient id={hg} cx="0.38" cy="0.32" r="0.8">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor={SKIN} />
        </radialGradient>
      </defs>
      <Soft cx={0} cy={6} rx={150} ry={22} fill="#000" opacity={0.35} blur={10} />
      {/* legs: trousers + boots; upper body sits on top of them */}
      {[-1, 1].map((side) => {
        const hx = side * 44;
        const fx = side * 52 + stride * side * 70;
        const kx = (hx + fx) / 2 + stride * 18;
        const d = `M ${hx} ${-legs - 20} Q ${kx} ${-legs / 2} ${fx} -30`;
        return (
          <g key={side}>
            <path d={d} fill="none" stroke={INK} strokeWidth={62} strokeLinecap="round" />
            <path d={d} fill="none" stroke={side < 0 ? '#8a6a48' : '#6e5236'} strokeWidth={44} strokeLinecap="round" />
            <Inked shape={(p) => <path d={`M ${fx - 34} -40 L ${fx + 24} -40 C ${fx + 58} -34 ${fx + 70} -14 ${fx + 62} 0 L ${fx - 38} 0 C ${fx - 44} -16 ${fx - 42} -30 ${fx - 34} -40 Z`} {...(p as any)} />} fill="#3b2a26">
              <path d={`M ${fx - 40} -8 L ${fx + 66} -8 L ${fx + 66} 4 L ${fx - 40} 4 Z`} fill="#1f1614" />
            </Inked>
          </g>
        );
      })}
      <g transform={`translate(0 ${-legs})`}>
      {/* body */}
      <Inked shape={(p) => <path d="M -92 -140 C -112 -70 -112 -20 -84 -14 L 84 -14 C 112 -20 112 -70 92 -140 Z" {...(p as any)} />} fill={JUMPER}>
        <ellipse cx={90} cy={-50} rx={70} ry={120} fill={JUMPER_SH} />
        <path d="M -98 -120 Q -108 -60 -90 -24" fill="none" stroke={rim} strokeWidth={10} opacity={0.7} />
        <path d="M -30 -140 L 0 -100 L 30 -140" fill="#d9c08a" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d="M 0 -100 L 0 -14" stroke={JUMPER_SH} strokeWidth={6} />
        <rect x={-74} y={-96} width={46} height={40} rx={6} fill="none" stroke={JUMPER_SH} strokeWidth={6} />
        <rect x={28} y={-96} width={46} height={40} rx={6} fill="none" stroke={INK} strokeWidth={5} opacity={0.45} />
        <path d="M -96 -136 L 96 -30" stroke={INK} strokeWidth={24} strokeLinecap="round" />
        <path d="M -96 -136 L 96 -30" stroke="#8a5530" strokeWidth={12} strokeLinecap="round" />
      </Inked>
      {/* head */}
      <Inked shape={(p) => <ellipse cx={0} cy={-280} rx={178} ry={158} {...(p as any)} />} fill={`url(#${hg})`} lw={LW + 1}>
        <ellipse cx={70} cy={-220} rx={190} ry={150} fill={SKIN_SH} opacity={0.0} />
        <path d="M 178 -330 C 160 -170 60 -120 -120 -140 L 200 -100 Z" fill={SKIN_SH} />
        <path d="M -150 -380 Q -186 -300 -150 -200" fill="none" stroke={rim} strokeWidth={14} opacity={0.75} strokeLinecap="round" />
      </Inked>
      <Brows expr={expr} />
      <Eye x={-62} y={-278} lx={look[0]} ly={look[1]} closed={closed} big={expr === 'shock'} lid={lid} side={1} />
      <Eye x={62} y={-278} lx={look[0]} ly={look[1]} closed={closed} big={expr === 'shock'} lid={lid} side={-1} />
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
    </g>
  );
};
