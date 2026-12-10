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

// Sleeve with shading and a cuff, and a gloved hand with a thumb and fingers.
const Arm: React.FC<{from: [number, number]; to: [number, number]; bend: number; open?: boolean}> = ({from, to, bend, open}) => {
  const mx = (from[0] + to[0]) / 2 + bend;
  const my = (from[1] + to[1]) / 2 + Math.abs(bend) * 0.3;
  const d = `M ${from[0]} ${from[1]} Q ${mx} ${my} ${to[0]} ${to[1]}`;
  const a = (Math.atan2(to[1] - my, to[0] - mx) * 180) / Math.PI;
  const up = Math.cos((a * Math.PI) / 180) >= 0 ? 1 : -1;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={58} strokeLinecap="round" />
      <path d={d} fill="none" stroke={JUMPER} strokeWidth={40} strokeLinecap="round" />
      <path d={d} fill="none" stroke={JUMPER_SH} strokeWidth={14} strokeLinecap="round" transform="translate(9 7)" />
      <g transform={`translate(${to[0]} ${to[1]}) rotate(${a}) scale(1 ${up})`}>
        <Inked shape={(p) => <rect x={-22} y={-27} width={26} height={54} rx={9} {...(p as any)} />} fill="#d9c08a">
          <rect x={-22} y={8} width={26} height={22} fill="#b8955a" />
        </Inked>
        <Inked shape={(p) => <path d="M 2 -26 C 0 -50 22 -58 32 -44 C 37 -35 30 -28 20 -24 Z" {...(p as any)} />} fill={SKIN} lw={8} />
        <Inked shape={(p) => <path d={open ? 'M 0 -26 C 26 -36 58 -32 68 -18 C 76 -6 76 10 66 22 C 54 34 22 34 0 26 Z' : 'M 0 -26 C 22 -34 46 -30 52 -16 C 58 -4 56 12 48 22 C 38 32 18 32 0 26 Z'} {...(p as any)} />} fill={SKIN} lw={8}>
          <path d="M -6 12 C 20 22 50 22 80 4 L 80 44 L -6 44 Z" fill={SKIN_SH} />
        </Inked>
        <path d={open ? 'M 46 -12 L 68 -12 M 48 4 L 72 4' : 'M 34 -12 L 52 -10 M 34 3 L 54 5'} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
      </g>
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

export const MascotPro: React.FC<{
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
}> = ({x, y, s = 1, expr = 'smug', arms = 'down', look = [0, 0], rim = '#ffd59a', tilt = 0, squash = 1, children, legs = 320, stride = 0, blink = false}) => {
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
        const hx = side * 50;
        const fx = side * 62 + stride * side * 70;
        const kx = (hx + fx) / 2 + stride * 18;
        const d = `M ${hx} ${-legs - 20} Q ${kx} ${-legs / 2} ${fx} -30`;
        return (
          <g key={side}>
            <path d={d} fill="none" stroke={INK} strokeWidth={78} strokeLinecap="round" />
            <path d={d} fill="none" stroke={side < 0 ? '#8a6a48' : '#7a5c3e'} strokeWidth={60} strokeLinecap="round" />
            <path d={d} fill="none" stroke="#5e4630" strokeWidth={16} strokeLinecap="round" transform="translate(16 0)" />
            <Inked shape={(p) => <path d={`M ${fx - 42} -104 L ${fx + 40} -104 L ${fx + 38} -44 C ${fx + 76} -40 ${fx + 96} -20 ${fx + 88} 0 L ${fx - 48} 0 C ${fx - 52} -40 ${fx - 48} -80 ${fx - 42} -104 Z`} {...(p as any)} />} fill="#4a2f26">
              <path d={`M ${fx + 10} -106 L ${fx + 44} -106 L ${fx + 40} -40 L ${fx + 96} -30 L ${fx + 96} 4 L ${fx + 20} 4 Z`} fill="#33201a" />
              <rect x={fx - 60} y={-16} width={170} height={22} fill="#1f1614" />
              <rect x={fx - 60} y={-110} width={120} height={20} fill="#6b4636" />
              <path d={`M ${fx - 14} -76 L ${fx + 18} -72 M ${fx - 12} -56 L ${fx + 22} -52`} stroke="#d9c08a" strokeWidth={6} strokeLinecap="round" />
              <path d={`M ${fx - 38} -86 Q ${fx - 44} -60 ${fx - 40} -24`} fill="none" stroke="#8a5f4c" strokeWidth={8} strokeLinecap="round" />
            </Inked>
          </g>
        );
      })}
      <g transform={`translate(0 ${-legs})`}>
      {/* body: field jacket */}
      <Inked shape={(p) => <path d="M -112 -146 C -136 -76 -134 -16 -104 4 L 104 4 C 134 -16 136 -76 112 -146 C 70 -166 -70 -166 -112 -146 Z" {...(p as any)} />} fill={JUMPER}>
        <path d="M 40 -170 C 110 -110 116 -30 80 10 L 160 10 L 160 -170 Z" fill={JUMPER_SH} />
        <path d="M -120 -128 Q -134 -66 -112 -18" fill="none" stroke={rim} strokeWidth={11} opacity={0.75} strokeLinecap="round" />
        <path d="M 0 -104 L 0 4" stroke={JUMPER_SH} strokeWidth={7} />
        {[-80, -52, -24].map((by) => <circle key={by} cx={0} cy={by} r={7} fill="#d9c08a" stroke={INK} strokeWidth={3} />)}
        {[-1, 1].map((sd) => (
          <g key={sd} transform={`translate(${sd * 60} -74)`}>
            <rect x={-28} y={-12} width={56} height={50} rx={7} fill={sd > 0 ? JUMPER_SH : JUMPER} stroke={INK} strokeWidth={6} />
            <path d="M -30 -14 L 30 -14 L 30 6 L 0 16 L -30 6 Z" fill={sd > 0 ? '#3f4b20' : '#5c6a31'} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <circle cx={0} cy={4} r={5} fill="#d9c08a" stroke={INK} strokeWidth={3} />
          </g>
        ))}
        <rect x={-140} y={-22} width={280} height={30} fill="#5a3b26" stroke={INK} strokeWidth={6} />
        <rect x={-20} y={-28} width={40} height={42} rx={6} fill="#e2b93e" stroke={INK} strokeWidth={6} />
        <rect x={-8} y={-16} width={16} height={18} rx={3} fill="#5a3b26" />
        <path d="M -112 -150 L 100 -14" stroke={INK} strokeWidth={30} strokeLinecap="round" />
        <path d="M -112 -150 L 100 -14" stroke="#8a5530" strokeWidth={16} strokeLinecap="round" />
        <path d="M -104 -150 L 100 -20" stroke="#b07a4a" strokeWidth={4} strokeLinecap="round" strokeDasharray="10 12" />
      </Inked>
      {/* satchel on the hip */}
      <Inked shape={(p) => <path d="M 70 -34 L 142 -34 C 150 -34 154 -28 154 -20 L 150 38 C 149 48 142 52 134 52 L 78 52 C 70 52 64 48 64 38 L 62 -22 C 62 -30 64 -34 70 -34 Z" {...(p as any)} />} fill="#8a5530">
        <path d="M 60 -36 L 156 -36 L 154 4 Q 108 26 62 4 Z" fill="#a8703f" stroke={INK} strokeWidth={6} />
        <rect x={98} y={2} width={20} height={22} rx={4} fill="#e2b93e" stroke={INK} strokeWidth={5} />
        <path d="M 120 30 L 156 30 L 156 60 L 120 60 Z" fill="#6b3f22" opacity={0.6} />
      </Inked>
      {/* neckerchief */}
      <Inked shape={(p) => <path d="M -84 -160 C -40 -132 40 -132 84 -160 L 62 -122 L 0 -84 L -62 -122 Z" {...(p as any)} />} fill={BAND}>
        <path d="M 10 -150 L 90 -170 L 70 -110 L 0 -80 Z" fill="#a63a2d" />
      </Inked>
      <Inked shape={(p) => <path d="M -14 -112 L 14 -112 L 22 -86 L 0 -70 L -22 -86 Z" {...(p as any)} />} fill="#a63a2d" lw={7} />
      {/* head */}
      <Inked shape={(p) => <ellipse cx={0} cy={-280} rx={178} ry={158} {...(p as any)} />} fill={`url(#${hg})`} lw={LW + 1}>
        <ellipse cx={70} cy={-220} rx={190} ry={150} fill={SKIN_SH} opacity={0.0} />
        <path d="M 178 -330 C 160 -170 60 -120 -120 -140 L 200 -100 Z" fill={SKIN_SH} />
        <path d="M -150 -380 Q -186 -300 -150 -200" fill="none" stroke={rim} strokeWidth={14} opacity={0.75} strokeLinecap="round" />
        <path d="M -200 -420 L 200 -420 L 200 -372 Q 0 -338 -200 -372 Z" fill="#b9b6cc" opacity={0.75} />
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
        <path d="M 0 -566 L 0 -444 M -76 -548 Q -96 -500 -98 -444 M 76 -548 Q 96 -500 98 -444" fill="none" stroke={HAT_SH} strokeWidth={5} opacity={0.8} />
        <circle cx={-40} cy={-490} r={5} fill={INK} opacity={0.55} /><circle cx={40} cy={-490} r={5} fill={INK} opacity={0.55} />
      </Inked>
      {/* goggles pushed up on the band */}
      <Inked shape={(p) => <rect x={-92} y={-462} width={184} height={62} rx={30} {...(p as any)} />} fill="#3a2a22" lw={8}>
        <rect x={-92} y={-430} width={184} height={34} fill="#241915" />
      </Inked>
      {[-46, 46].map((gx) => (
        <g key={gx}>
          <rect x={gx - 34} y={-452} width={68} height={42} rx={19} fill="#7fd0e0" stroke={INK} strokeWidth={6} />
          <path d={`M ${gx - 34} -424 L ${gx + 34} -438 L ${gx + 34} -410 L ${gx - 34} -410 Z`} fill="#4fa6bb" opacity={0.7} />
          <path d={`M ${gx - 20} -442 L ${gx - 4} -442`} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
        </g>
      ))}
      <circle cx={0} cy={-570} r={13} fill={HAT_SH} stroke={INK} strokeWidth={7} />
      {/* held prop sits in front of the body, arms on top */}
      {children}
      <Arm from={[-96, -128]} to={a.l} bend={a.lb} />
      <Arm from={[96, -128]} to={a.r} bend={a.rb} open={arms === 'wave'} />
      </g>
    </g>
  );
};
