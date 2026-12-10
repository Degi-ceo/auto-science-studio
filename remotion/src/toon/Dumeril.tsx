import React from 'react';
import {INK, Inked, Soft, useUid} from './ink';

// A 19th-century zoologist in the same toon style (approach 2: real people, no mascot).
// Not a likeness of the real man: a period costume (frock coat, waistcoat, high collar,
// cravat) with grey side hair. Origin = between the shoes. About 1150 units tall at s=1.

const SKIN = '#efcdb0';
const SKIN_SH = '#cf9f84';
const HAIR = '#c9c3b8';
const HAIR_SH = '#9a948a';
const COAT = '#2c3040';
const COAT_SH = '#1c1f2b';
const VEST = '#7a2e33';
const TROUS = '#6a6a72';

const HY = -960;

export const Dumeril: React.FC<{
  x: number;
  y: number;
  s?: number;
  look?: [number, number];
  expr?: 'focus' | 'shock' | 'doubt';
  rim?: string;
  flip?: boolean;
  handTo?: [number, number]; // right hand target (holds a magnifier)
  stride?: number; // -1..1 walking pose
}> = ({x, y, s = 1, look = [0, 0], expr = 'focus', rim = '#ffe2a8', flip = false, handTo = [230, -640], stride = 0}) => {
  const sl = stride * 62;
  const liftL = Math.max(0, stride) * -22;
  const liftR = Math.max(0, -stride) * -22;
  const lg = useUid('lens');
  const eyeRy = expr === 'shock' ? 17 : 12;
  const brow = expr === 'shock' ? -16 : expr === 'doubt' ? -6 : 0;
  const sleeve = (from: [number, number], to: [number, number], bend: number) => {
    const d = `M ${from[0]} ${from[1]} Q ${(from[0] + to[0]) / 2 + bend} ${(from[1] + to[1]) / 2 + Math.abs(bend) * 0.3} ${to[0]} ${to[1]}`;
    return (
      <g>
        <path d={d} fill="none" stroke={INK} strokeWidth={64} strokeLinecap="round" />
        <path d={d} fill="none" stroke={COAT} strokeWidth={48} strokeLinecap="round" />
        <path d={d} fill="none" stroke={rim} strokeWidth={6} strokeLinecap="round" opacity={0.35} transform="translate(-14 -4)" />
      </g>
    );
  };
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <defs>
        <radialGradient id={lg} cx="0.35" cy="0.35" r="0.8">
          <stop offset="0" stopColor="#ffffff" stopOpacity={0.55} />
          <stop offset="1" stopColor="#cfe8ff" stopOpacity={0.15} />
        </radialGradient>
      </defs>
      <Soft cx={0} cy={4} rx={200} ry={26} fill="#000" opacity={0.45} blur={12} />
      {/* legs */}
      <Inked shape={(p) => <path d={`M -90 -470 L ${-96 + sl} ${-40 + liftL} L ${-16 + sl} ${-40 + liftL} L -6 -430 Z`} {...(p as any)} />} fill={TROUS} />
      <Inked shape={(p) => <path d={`M 6 -430 L ${16 - sl} ${-40 + liftR} L ${96 - sl} ${-40 + liftR} L 90 -470 Z`} {...(p as any)} />} fill={TROUS}>
        <path d={`M 56 -470 L ${64 - sl} ${-40 + liftR} L ${96 - sl} ${-40 + liftR} L 90 -470 Z`} fill="#55555c" />
      </Inked>
      <g transform={`translate(${sl} ${liftL})`}>
        <Inked shape={(p) => <path d="M -104 -46 L -10 -46 L -6 0 L -146 0 C -150 -24 -130 -42 -104 -46 Z" {...(p as any)} />} fill="#141218" />
      </g>
      <g transform={`translate(${-sl} ${liftR})`}>
        <Inked shape={(p) => <path d="M 10 -46 L 104 -46 C 130 -42 150 -24 146 0 L 6 0 Z" {...(p as any)} />} fill="#141218" />
      </g>
      {/* frock coat with tails */}
      <Inked shape={(p) => <path d="M -150 -820 C -180 -700 -170 -500 -150 -330 L -60 -340 L 0 -470 L 60 -340 L 150 -330 C 170 -500 180 -700 150 -820 C 80 -850 -80 -850 -150 -820 Z" {...(p as any)} />} fill={COAT}>
        <path d="M 70 -850 C 170 -760 180 -560 150 -330 L 90 -335 C 120 -520 120 -700 70 -850 Z" fill={COAT_SH} />
        <path d="M -162 -790 C -180 -650 -172 -480 -158 -360" fill="none" stroke={rim} strokeWidth={9} opacity={0.5} />
        {/* waistcoat and shirt front */}
        <path d="M -70 -836 L 0 -680 L 70 -836 L 60 -500 L 0 -470 L -60 -500 Z" fill={VEST} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d="M -40 -836 L 0 -730 L 40 -836 Z" fill="#f3efe6" stroke={INK} strokeWidth={5} />
        {[-640, -590, -540].map((by) => (
          <circle key={by} cx={0} cy={by} r={8} fill="#d8b45a" stroke={INK} strokeWidth={3} />
        ))}
        {/* lapels */}
        <path d="M -70 -836 L -110 -780 L -60 -720 L 0 -680 Z" fill={COAT_SH} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d="M 70 -836 L 110 -780 L 60 -720 L 0 -680 Z" fill={COAT_SH} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      </Inked>
      {/* high collar and cravat */}
      <path d="M -50 -846 L -36 -900 L 0 -862 L 36 -900 L 50 -846 Z" fill="#f6f2ea" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      <path d="M -40 -850 L 0 -836 L 40 -850 L 30 -818 L 0 -830 L -30 -818 Z" fill="#17141f" />
      {/* head */}
      <Inked shape={(p) => <ellipse cx={-94} cy={HY + 10} rx={18} ry={28} {...(p as any)} />} fill={SKIN_SH} />
      <Inked shape={(p) => <path d={`M -92 ${HY - 40} C -96 ${HY - 140} 96 ${HY - 140} 92 ${HY - 40} C 94 ${HY + 60} 56 ${HY + 112} 0 ${HY + 112} C -56 ${HY + 112} -94 ${HY + 60} -92 ${HY - 40} Z`} {...(p as any)} />} fill={SKIN} lw={10}>
        <path d={`M 92 ${HY - 70} C 92 ${HY + 50} 50 ${HY + 110} -30 ${HY + 118} L 130 ${HY + 130} L 130 ${HY - 70} Z`} fill={SKIN_SH} />
        <path d={`M -88 ${HY - 60} Q -98 ${HY + 10} -70 ${HY + 80}`} fill="none" stroke={rim} strokeWidth={9} opacity={0.6} />
        {/* bald crown shine */}
        <path d={`M -40 ${HY - 100} Q 0 ${HY - 118} 30 ${HY - 104}`} fill="none" stroke="#fff6ea" strokeWidth={10} strokeLinecap="round" opacity={0.8} />
      </Inked>
      {/* grey side hair + sideburns */}
      <Inked shape={(p) => <path d={`M -96 ${HY - 70} C -122 ${HY - 40} -116 ${HY + 20} -96 ${HY + 60} L -80 ${HY + 60} C -84 ${HY + 20} -80 ${HY - 20} -70 ${HY - 50} Z`} {...(p as any)} />} fill={HAIR}>
        <path d={`M -86 ${HY - 60} L -80 ${HY + 60} L -70 ${HY + 60} L -70 ${HY - 60} Z`} fill={HAIR_SH} />
      </Inked>
      <Inked shape={(p) => <path d={`M 96 ${HY - 70} C 122 ${HY - 40} 116 ${HY + 20} 96 ${HY + 60} L 80 ${HY + 60} C 84 ${HY + 20} 80 ${HY - 20} 70 ${HY - 50} Z`} {...(p as any)} />} fill={HAIR_SH} />
      {/* brows, eyes, nose, mouth */}
      <g fill="none" stroke={HAIR_SH} strokeWidth={14} strokeLinecap="round">
        <path d={`M -70 ${HY - 40 + brow} Q -46 ${HY - 52 + brow} -20 ${HY - 40 + (expr === 'doubt' ? 8 : brow)}`} />
        <path d={`M 20 ${HY - 40 + brow} Q 46 ${HY - 52 + brow - (expr === 'doubt' ? 10 : 0)} 70 ${HY - 40 + brow}`} />
      </g>
      <ellipse cx={-44 + look[0]} cy={HY - 6 + look[1]} rx={9} ry={eyeRy} fill={INK} />
      <ellipse cx={44 + look[0]} cy={HY - 6 + look[1]} rx={9} ry={eyeRy} fill={INK} />
      <circle cx={-47 + look[0]} cy={HY - 11 + look[1]} r={3.5} fill="#fff" />
      <circle cx={41 + look[0]} cy={HY - 11 + look[1]} r={3.5} fill="#fff" />
      {expr !== 'shock' && (
        <g fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round">
          <path d={`M -62 ${HY - 16} Q -44 ${HY - 24} -26 ${HY - 16}`} />
          <path d={`M 26 ${HY - 16} Q 44 ${HY - 24} 62 ${HY - 16}`} />
        </g>
      )}
      <Inked shape={(p) => <path d={`M 4 ${HY - 6} C 10 ${HY + 30} 30 ${HY + 40} 22 ${HY + 52} C 10 ${HY + 58} -6 ${HY + 54} -10 ${HY + 46}`} {...(p as any)} />} fill={SKIN} lw={7} />
      {expr === 'shock' ? (
        <ellipse cx={4} cy={HY + 80} rx={14} ry={16} fill="#4a1c24" stroke={INK} strokeWidth={6} />
      ) : (
        <path d={`M -28 ${HY + 82} Q 0 ${HY + 74} 30 ${HY + 84}`} fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" />
      )}
      {/* arms: left hand behind back, right hand holds a magnifier */}
      {sleeve([-130, -800], [-150, -520], -40)}
      {sleeve([130, -800], handTo, 80)}
      <g transform={`translate(${handTo[0]} ${handTo[1]}) rotate(-35)`}>
        <path d="M 0 0 L 0 -90" stroke={INK} strokeWidth={22} strokeLinecap="round" />
        <path d="M 0 0 L 0 -90" stroke="#6a4024" strokeWidth={12} strokeLinecap="round" />
        <circle cx={0} cy={-150} r={62} fill={`url(#${lg})`} stroke="#c9a24a" strokeWidth={14} />
        <circle cx={0} cy={-150} r={62} fill="none" stroke={INK} strokeWidth={5} />
        <circle cx={0} cy={-150} r={70} fill="none" stroke={INK} strokeWidth={5} />
        <path d="M -30 -178 Q -14 -194 8 -196" stroke="#fff" strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.85} />
      </g>
      <Inked shape={(p) => <ellipse cx={handTo[0]} cy={handTo[1]} rx={30} ry={28} {...(p as any)} />} fill={SKIN} />
    </g>
  );
};
