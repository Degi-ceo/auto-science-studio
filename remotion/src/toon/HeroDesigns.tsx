import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useFonts} from '../fonts';

// Design candidates for the channel's permanent host. Clean flat ink, two-tone cel shading,
// one rim light from the left. Origin = ground between the shoes, about 930 units tall.

const INK = '#17141f';
const W = 10;
const ink = {stroke: INK, strokeWidth: W, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};

type V = [number, number];
type Variant = 'explorer' | 'lab' | 'hoodie';

const PAL: Record<Variant, {top: string; topSh: string; leg: string; legSh: string; shoe: string; shoeSh: string; accent: string; iris: string}> = {
  explorer: {top: '#5f8a3c', topSh: '#476b2c', leg: '#8a6a48', legSh: '#6e5236', shoe: '#4a2f26', shoeSh: '#2e1c17', accent: '#e2543e', iris: '#3fa38a'},
  lab: {top: '#f4f1ea', topSh: '#cfd3dc', leg: '#2f3b55', legSh: '#222b40', shoe: '#e2543e', shoeSh: '#b23a2a', accent: '#19b3a6', iris: '#19b3a6'},
  hoodie: {top: '#ff8a2a', topSh: '#d96a14', leg: '#2b2f3a', legSh: '#1d2029', shoe: '#f4f1ea', shoeSh: '#c9cbd2', accent: '#4b3fd6', iris: '#7a5cff'},
};

const Tube: React.FC<{d: string; w: number; fill: string; sh?: string}> = ({d, w, fill, sh}) => (
  <g fill="none" strokeLinecap="round" strokeLinejoin="round">
    <path d={d} stroke={INK} strokeWidth={w + W * 2} />
    <path d={d} stroke={fill} strokeWidth={w} />
    {sh && <path d={d} stroke={sh} strokeWidth={w * 0.42} transform={`translate(${w * 0.26} 0)`} />}
  </g>
);

// Mitten hand with a thumb and finger lines. Drawn at the wrist, pointing along `a` degrees.
const Hand: React.FC<{p: V; a: number; flip?: boolean; shape?: 'open' | 'fist' | 'point'; glove?: string; gloveSh?: string}> = ({p, a, flip, shape = 'open', glove = '#ffffff', gloveSh = '#cdd6e6'}) => (
  <g transform={`translate(${p[0]} ${p[1]}) rotate(${a}) scale(1 ${flip ? -1 : 1})`}>
    {shape === 'point' && <path d="M 30 -16 L 92 -20 Q 106 -14 92 -4 L 34 2 Z" fill={glove} {...ink} />}
    <path d={shape === 'open'
      ? 'M -6 -30 C 26 -42 62 -36 72 -20 C 80 -6 80 12 70 24 C 56 38 22 40 -6 30 Z'
      : 'M -6 -30 C 22 -40 50 -34 56 -18 C 62 -4 60 14 52 24 C 40 36 18 38 -6 30 Z'} fill={glove} {...ink} />
    <path d="M 2 -34 C 4 -58 26 -66 38 -52 C 44 -42 36 -34 24 -30 Z" fill={glove} {...ink} />
    <path d={shape === 'open' ? 'M 46 22 C 58 26 68 16 70 6' : 'M 34 22 C 46 26 54 16 54 6'} fill="none" stroke={gloveSh} strokeWidth={9} strokeLinecap="round" />
    {shape === 'open'
      ? <path d="M 52 -14 L 74 -14 M 54 2 L 78 2" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
      : <path d="M 38 -14 L 56 -12 M 38 2 L 58 4 M 36 16 L 52 18" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />}
    <rect x={-22} y={-34} width={22} height={68} rx={8} fill={gloveSh} {...ink} />
  </g>
);

const Eye: React.FC<{x: number; y: number; iris: string; look: V; lid: number; side: number}> = ({x, y, iris, look, lid, side}) => {
  const id = `eye${x}${Math.round(y)}${iris.slice(1)}`;
  return (
    <g>
      <clipPath id={id}><ellipse cx={x} cy={y} rx={34} ry={44} /></clipPath>
      <ellipse cx={x} cy={y} rx={34} ry={44} fill={INK} />
      <g clipPath={`url(#${id})`}>
        <ellipse cx={x + look[0]} cy={y + 8 + look[1]} rx={26} ry={32} fill={iris} />
        <ellipse cx={x + look[0]} cy={y + 20 + look[1]} rx={22} ry={18} fill="#fff" opacity={0.28} />
        <ellipse cx={x + look[0]} cy={y + 4 + look[1]} rx={14} ry={19} fill={INK} />
        <circle cx={x - 12 + look[0]} cy={y - 16 + look[1]} r={11} fill="#fff" />
        <circle cx={x + 12 + look[0]} cy={y + 20 + look[1]} r={5} fill="#fff" opacity={0.9} />
        <rect x={x - 40} y={y - 50} width={80} height={6 + lid * 60} fill={INK} transform={`rotate(${side * 7} ${x} ${y - 44})`} />
      </g>
    </g>
  );
};

type Pose = {handL: V; handR: V; elbL: V; elbR: V; aL: number; aR: number; shapeL?: 'open' | 'fist' | 'point'; shapeR?: 'open' | 'fist' | 'point'; tilt?: number};
type Mood = 'grin' | 'smirk' | 'wow';

export const Hero: React.FC<{x: number; y: number; s?: number; v: Variant; pose: Pose; mood?: Mood; look?: V; prop?: React.ReactNode}> = ({x, y, s = 1, v, pose, mood = 'grin', look = [0, 0], prop}) => {
  const c = PAL[v];
  const HY = -650;
  const head = `hd${v}`;
  const body = `bd${v}`;
  const torso = 'M -104 -500 C -128 -430 -124 -330 -100 -280 L 100 -280 C 124 -330 128 -430 104 -500 C 60 -524 -60 -524 -104 -500 Z';
  const lid = mood === 'smirk' ? 0.36 : mood === 'wow' ? 0 : 0.14;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={6} rx={190} ry={24} fill="#000" opacity={0.22} />
      {/* lab coat tails behind the legs */}
      {v === 'lab' && <path d="M -118 -330 L -138 -120 L -30 -132 L 0 -250 L 30 -132 L 138 -120 L 118 -330 Z" fill={c.topSh} {...ink} />}
      {/* legs + shoes */}
      <Tube d="M -50 -300 L -58 -70" w={62} fill={c.leg} />
      <Tube d="M 50 -300 L 58 -70" w={62} fill={c.leg} sh={c.legSh} />
      {v === 'explorer' && <g fill="none" stroke="#d9c08a" strokeWidth={30} strokeLinecap="butt"><path d="M -86 -150 L -30 -150" /><path d="M 30 -150 L 86 -150" /></g>}
      {[-1, 1].map((sd) => (
        <g key={sd} transform={`translate(${sd * 58} 0) scale(${sd} 1)`}>
          <path d="M -44 -86 L 40 -86 C 78 -78 104 -52 100 -14 L 96 0 L -50 0 C -56 -30 -54 -66 -44 -86 Z" fill={c.shoe} {...ink} />
          <path d="M -52 -18 L 100 -18 L 96 0 L -50 0 Z" fill={v === 'hoodie' ? c.accent : c.shoeSh} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M -10 -62 L 30 -58 M -8 -44 L 36 -40" stroke={v === 'explorer' ? '#d9c08a' : '#ffffff'} strokeWidth={7} strokeLinecap="round" />
          {v !== 'explorer' && <path d="M 62 -52 C 82 -46 90 -34 90 -22" fill="none" stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.7} />}
        </g>
      ))}
      {/* torso */}
      <clipPath id={body}><path d={torso} /></clipPath>
      <path d={torso} fill={c.top} {...ink} />
      <g clipPath={`url(#${body})`}>
        <path d="M 40 -530 C 110 -460 110 -340 70 -270 L 160 -270 L 160 -530 Z" fill={c.topSh} />
        <path d="M -112 -480 C -128 -420 -124 -350 -108 -300" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" opacity={0.45} />
        {v === 'explorer' && (
          <>
            <path d="M -40 -520 L 0 -440 L 40 -520" fill="#e9d8a6" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M 0 -440 L 0 -280" stroke={c.topSh} strokeWidth={7} />
            <rect x={-88} y={-440} width={60} height={56} rx={8} fill={c.top} stroke={INK} strokeWidth={6} />
            <path d="M -88 -422 L -28 -422" stroke={INK} strokeWidth={6} />
            <circle cx={-58} cy={-414} r={6} fill="#e9d8a6" stroke={INK} strokeWidth={3} />
            <rect x={-110} y={-312} width={220} height={34} fill="#5a3b26" stroke={INK} strokeWidth={6} />
            <rect x={-22} y={-318} width={44} height={46} rx={6} fill="#e2b93e" stroke={INK} strokeWidth={6} />
            <path d="M -110 -500 L 104 -300" stroke={INK} strokeWidth={34} strokeLinecap="round" />
            <path d="M -110 -500 L 104 -300" stroke="#8a5530" strokeWidth={18} strokeLinecap="round" />
          </>
        )}
        {v === 'lab' && (
          <>
            <path d="M -44 -530 L 0 -300 L 44 -530 Z" fill={c.accent} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M -44 -530 L -70 -440 L -14 -380 Z M 44 -530 L 70 -440 L 14 -380 Z" fill="#ffffff" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M 0 -380 L 0 -280" stroke={INK} strokeWidth={6} />
            {[-350, -310].map((by) => <circle key={by} cx={16} cy={by} r={7} fill={c.topSh} stroke={INK} strokeWidth={3} />)}
            <rect x={-92} y={-430} width={52} height={50} rx={6} fill="#ffffff" stroke={INK} strokeWidth={6} />
            <path d="M -80 -446 L -80 -412 M -64 -446 L -64 -416" stroke="#e2543e" strokeWidth={9} strokeLinecap="round" />
            <path d="M -80 -446 L -80 -412 M -64 -446 L -64 -416" stroke={INK} strokeWidth={3} strokeLinecap="round" opacity={0.5} />
          </>
        )}
        {v === 'hoodie' && (
          <>
            <path d="M -70 -360 L 70 -360 L 84 -290 L -84 -290 Z" fill={c.topSh} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M -20 -500 L -24 -410 M 20 -500 L 24 -410" stroke="#fff" strokeWidth={9} strokeLinecap="round" />
            <circle cx={-24} cy={-404} r={8} fill="#fff" stroke={INK} strokeWidth={4} />
            <circle cx={24} cy={-404} r={8} fill="#fff" stroke={INK} strokeWidth={4} />
            <g transform="translate(-62 -440)"><circle r={24} fill={c.accent} stroke={INK} strokeWidth={5} /><path d="M -10 6 L 0 -12 L 10 6 Z" fill="#fff" /></g>
          </>
        )}
      </g>
      <path d={torso} fill="none" {...ink} />
      {v === 'hoodie' && <path d="M -120 -500 C -90 -560 90 -560 120 -500 C 80 -470 -80 -470 -120 -500 Z" fill={c.topSh} {...ink} />}
      {v === 'explorer' && <path d="M -90 -520 C -40 -490 40 -490 90 -520 L 70 -470 L 0 -430 L -70 -470 Z" fill={c.accent} {...ink} />}
      {/* far arm, prop, head, near arm */}
      <Tube d={`M -104 -480 Q ${pose.elbL[0]} ${pose.elbL[1]} ${pose.handL[0]} ${pose.handL[1]}`} w={54} fill={c.top} />
      <Hand p={pose.handL} a={pose.aL} flip shape={pose.shapeL} />
      {prop}
      <g transform={`rotate(${pose.tilt ?? 0} 0 -520)`}>
        <clipPath id={head}><ellipse cx={0} cy={HY} rx={196} ry={176} /></clipPath>
        <ellipse cx={0} cy={HY} rx={196} ry={176} fill="#ffffff" {...ink} strokeWidth={W + 1} />
        <g clipPath={`url(#${head})`}>
          <path d={`M 196 ${HY - 80} C 176 ${HY + 110} 60 ${HY + 170} -150 ${HY + 150} L 220 ${HY + 220} Z`} fill="#d5dcec" />
          <path d={`M -170 ${HY - 70} Q -196 ${HY} -160 ${HY + 80}`} fill="none" stroke="#ffd9a0" strokeWidth={16} strokeLinecap="round" opacity={0.9} />
          <ellipse cx={-116} cy={HY + 66} rx={30} ry={16} fill="#ff9c9c" opacity={0.55} />
          <ellipse cx={116} cy={HY + 66} rx={30} ry={16} fill="#ff9c9c" opacity={0.45} />
        </g>
        <Eye x={-70} y={HY + 4} iris={c.iris} look={look} lid={lid} side={1} />
        <Eye x={70} y={HY + 4} iris={c.iris} look={look} lid={mood === 'smirk' ? lid * 0.5 : lid} side={-1} />
        <g fill="none" stroke={INK} strokeWidth={15} strokeLinecap="round">
          <path d={mood === 'wow' ? `M -108 ${HY - 78} Q -72 ${HY - 100} -36 ${HY - 80}` : `M -108 ${HY - 56} Q -72 ${HY - 74} -34 ${HY - 50}`} />
          <path d={mood === 'smirk' ? `M 34 ${HY - 78} Q 72 ${HY - 100} 108 ${HY - 74}` : mood === 'wow' ? `M 36 ${HY - 80} Q 72 ${HY - 100} 108 ${HY - 78}` : `M 34 ${HY - 50} Q 72 ${HY - 74} 108 ${HY - 56}`} />
        </g>
        {mood === 'grin' && (
          <g>
            <path d={`M -58 ${HY + 80} Q 0 ${HY + 96} 58 ${HY + 80} C 54 ${HY + 136} -54 ${HY + 136} -58 ${HY + 80} Z`} fill="#5a1f2a" {...ink} strokeWidth={7} />
            <path d={`M -48 ${HY + 84} Q 0 ${HY + 98} 48 ${HY + 84} L 44 ${HY + 96} Q 0 ${HY + 106} -44 ${HY + 96} Z`} fill="#fff" />
            <path d={`M -26 ${HY + 122} Q 0 ${HY + 104} 26 ${HY + 122} Q 0 ${HY + 134} -26 ${HY + 122} Z`} fill="#ff7b8a" />
          </g>
        )}
        {mood === 'smirk' && <path d={`M -44 ${HY + 92} Q 6 ${HY + 122} 62 ${HY + 86}`} fill="none" stroke={INK} strokeWidth={11} strokeLinecap="round" />}
        {mood === 'wow' && <ellipse cx={0} cy={HY + 104} rx={26} ry={32} fill="#5a1f2a" {...ink} strokeWidth={7} />}
        {/* headgear */}
        {v === 'explorer' && (
          <g>
            <ellipse cx={0} cy={HY - 118} rx={246} ry={46} fill="#d9b56a" {...ink} />
            <path d={`M -150 ${HY - 110} Q 0 ${HY - 84} 150 ${HY - 110} L 150 ${HY - 100} Q 0 ${HY - 72} -150 ${HY - 100} Z`} fill="#b08a44" />
            <path d={`M -164 ${HY - 124} C -164 ${HY - 258} -80 ${HY - 306} 0 ${HY - 306} C 80 ${HY - 306} 164 ${HY - 258} 164 ${HY - 124} Z`} fill="#e3c27a" {...ink} />
            <path d={`M 60 ${HY - 302} C 150 ${HY - 270} 172 ${HY - 190} 164 ${HY - 124} L 96 ${HY - 124} C 112 ${HY - 200} 100 ${HY - 262} 60 ${HY - 302} Z`} fill="#b99a52" />
            <path d={`M -172 ${HY - 168} L 172 ${HY - 168} L 168 ${HY - 126} L -168 ${HY - 126} Z`} fill="#e2543e" stroke={INK} strokeWidth={6} />
            <path d={`M 96 ${HY - 168} L 172 ${HY - 168} L 168 ${HY - 126} L 96 ${HY - 126} Z`} fill="#b23a2a" />
            <path d={`M -120 ${HY - 230} Q -84 ${HY - 280} -36 ${HY - 292}`} fill="none" stroke="#fff6dc" strokeWidth={13} strokeLinecap="round" />
            {/* goggles on the band */}
            <rect x={-78} y={HY - 186} width={156} height={56} rx={26} fill="#3a2a22" {...ink} strokeWidth={7} />
            <rect x={-66} y={HY - 176} width={58} height={36} rx={16} fill="#7fd6e6" stroke={INK} strokeWidth={5} />
            <rect x={8} y={HY - 176} width={58} height={36} rx={16} fill="#7fd6e6" stroke={INK} strokeWidth={5} />
            <path d={`M -56 ${HY - 168} L -40 ${HY - 168} M 18 ${HY - 168} L 34 ${HY - 168}`} stroke="#fff" strokeWidth={6} strokeLinecap="round" />
            <circle cx={0} cy={HY - 312} r={15} fill="#b99a52" {...ink} strokeWidth={7} />
          </g>
        )}
        {v === 'lab' && (
          <g>
            <path d={`M -150 ${HY - 110} C -190 ${HY - 220} -60 ${HY - 260} -30 ${HY - 200} C -10 ${HY - 290} 110 ${HY - 280} 100 ${HY - 196} C 170 ${HY - 230} 210 ${HY - 150} 160 ${HY - 100} C 60 ${HY - 150} -60 ${HY - 150} -150 ${HY - 110} Z`} fill={c.accent} {...ink} />
            <path d={`M 100 ${HY - 196} C 170 ${HY - 230} 210 ${HY - 150} 160 ${HY - 100} C 120 ${HY - 122} 90 ${HY - 132} 60 ${HY - 138} Z`} fill="#0f8f85" />
            <path d={`M -110 ${HY - 190} Q -80 ${HY - 222} -46 ${HY - 208}`} fill="none" stroke="#8ff0e6" strokeWidth={12} strokeLinecap="round" />
            <path d={`M -186 ${HY - 100} Q 0 ${HY - 168} 186 ${HY - 100}`} fill="none" stroke={INK} strokeWidth={34} strokeLinecap="round" />
            <path d={`M -186 ${HY - 100} Q 0 ${HY - 168} 186 ${HY - 100}`} fill="none" stroke="#3a3f52" strokeWidth={18} strokeLinecap="round" />
            {[-62, 62].map((gx) => (
              <g key={gx}>
                <circle cx={gx} cy={HY - 132} r={48} fill="#f2b632" {...ink} strokeWidth={8} />
                <circle cx={gx} cy={HY - 132} r={32} fill="#bfefff" stroke={INK} strokeWidth={6} />
                <path d={`M ${gx - 18} ${HY - 142} L ${gx - 4} ${HY - 152}`} stroke="#fff" strokeWidth={8} strokeLinecap="round" />
              </g>
            ))}
            <rect x={-16} y={HY - 142} width={32} height={18} fill="#f2b632" stroke={INK} strokeWidth={6} />
          </g>
        )}
        {v === 'hoodie' && (
          <g>
            <path d={`M -186 ${HY - 60} C -200 ${HY - 230} -90 ${HY - 262} 0 ${HY - 262} C 90 ${HY - 262} 200 ${HY - 230} 186 ${HY - 60} C 120 ${HY - 120} -120 ${HY - 120} -186 ${HY - 60} Z`} fill={c.accent} {...ink} />
            <path d={`M 70 ${HY - 256} C 170 ${HY - 230} 198 ${HY - 150} 186 ${HY - 60} C 160 ${HY - 86} 130 ${HY - 100} 96 ${HY - 108} C 116 ${HY - 170} 104 ${HY - 220} 70 ${HY - 256} Z`} fill="#3529a8" />
            <path d={`M -190 ${HY - 70} C -120 ${HY - 126} 120 ${HY - 126} 190 ${HY - 70} L 186 ${HY - 34} C 120 ${HY - 90} -120 ${HY - 90} -186 ${HY - 34} Z`} fill="#ff8a2a" {...ink} strokeWidth={7} />
            <path d={`M -130 ${HY - 196} Q -90 ${HY - 240} -40 ${HY - 248}`} fill="none" stroke="#9f93ff" strokeWidth={13} strokeLinecap="round" />
            <circle cx={0} cy={HY - 276} r={30} fill="#ff8a2a" {...ink} strokeWidth={8} />
            {/* headphones */}
            <path d={`M -206 ${HY + 10} C -230 ${HY - 250} 230 ${HY - 250} 206 ${HY + 10}`} fill="none" stroke={INK} strokeWidth={30} strokeLinecap="round" />
            <path d={`M -206 ${HY + 10} C -230 ${HY - 250} 230 ${HY - 250} 206 ${HY + 10}`} fill="none" stroke="#f4f1ea" strokeWidth={14} strokeLinecap="round" />
            <rect x={-236} y={HY - 40} width={56} height={110} rx={22} fill="#f4f1ea" {...ink} />
            <rect x={180} y={HY - 40} width={56} height={110} rx={22} fill="#c9cbd2" {...ink} />
          </g>
        )}
      </g>
      <Tube d={`M 104 -480 Q ${pose.elbR[0]} ${pose.elbR[1]} ${pose.handR[0]} ${pose.handR[1]}`} w={54} fill={c.top} sh={c.topSh} />
      <Hand p={pose.handR} a={pose.aR} shape={pose.shapeR} />
    </g>
  );
};

const Flask: React.FC<{x: number; y: number; c: string}> = ({x, y, c}) => (
  <g transform={`translate(${x} ${y}) rotate(8)`}>
    <path d="M -20 -150 L 20 -150 L 20 -80 L 66 10 C 74 30 60 44 40 44 L -40 44 C -60 44 -74 30 -66 10 L -20 -80 Z" fill="#e8f7ff" {...ink} strokeWidth={8} />
    <path d="M -44 -20 L 44 -20 L 62 14 C 68 28 58 36 42 36 L -42 36 C -58 36 -68 28 -62 14 Z" fill={c} />
    <circle cx={-10} cy={4} r={9} fill="#fff" opacity={0.7} /><circle cx={20} cy={14} r={6} fill="#fff" opacity={0.7} />
    <rect x={-28} y={-162} width={56} height={18} rx={8} fill="#e8f7ff" {...ink} strokeWidth={7} />
    <path d="M -12 -130 L -12 -86" stroke="#fff" strokeWidth={8} strokeLinecap="round" />
  </g>
);

const POSES: Record<string, Pose> = {
  point: {handL: [-150, -300], elbL: [-190, -400], aL: 100, shapeL: 'fist', handR: [290, -470], elbR: [230, -360], aR: -38, shapeR: 'open', tilt: -3},
  present: {handL: [-150, -300], elbL: [-190, -400], aL: 100, shapeL: 'fist', handR: [250, -420], elbR: [200, -380], aR: -20, shapeR: 'fist', tilt: 3},
  wave: {handL: [-150, -300], elbL: [-190, -400], aL: 100, shapeL: 'fist', handR: [330, -600], elbR: [300, -400], aR: -72, shapeR: 'open', tilt: 4},
};

const Card: React.FC<{y: number; bg: string; label: string; children: React.ReactNode}> = ({y, bg, label, children}) => (
  <g>
    <rect x={0} y={y} width={1080} height={640} fill={bg} />
    <circle cx={540} cy={y + 330} r={250} fill="#fff" opacity={0.16} />
    {children}
    <text x={54} y={y + 84} fontFamily="Inter Tight" fontWeight={900} fontSize={64} fill="#fff" stroke={INK} strokeWidth={14} paintOrder="stroke" strokeLinejoin="round">{label}</text>
  </g>
);

export const HeroDesigns: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  if (f === 1) {
    return (
      <AbsoluteFill style={{background: '#2a2140'}}>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <circle cx={540} cy={900} r={520} fill="#fff" opacity={0.1} />
          <Hero x={470} y={1640} s={1.5} v="explorer" pose={POSES.point} mood="smirk" look={[6, -2]} />
        </svg>
      </AbsoluteFill>
    );
  }
  if (f === 2) {
    return (
      <AbsoluteFill style={{background: '#12343b'}}>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <circle cx={540} cy={900} r={520} fill="#fff" opacity={0.1} />
          <Hero x={520} y={1640} s={1.5} v="lab" pose={POSES.present} mood="grin" prop={<Flask x={262} y={-470} c="#ff5fa2" />} />
        </svg>
      </AbsoluteFill>
    );
  }
  if (f === 3) {
    return (
      <AbsoluteFill style={{background: '#1d1b3a'}}>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <circle cx={540} cy={900} r={520} fill="#fff" opacity={0.1} />
          <Hero x={440} y={1640} s={1.5} v="hoodie" pose={POSES.wave} mood="wow" />
        </svg>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <Card y={0} bg="#3d2f5c" label="A · ODKRYWCA"><Hero x={600} y={610} s={0.62} v="explorer" pose={POSES.point} mood="smirk" look={[6, -2]} /></Card>
        <Card y={640} bg="#1c5560" label="B · LABORANT"><Hero x={580} y={1250} s={0.62} v="lab" pose={POSES.present} mood="grin" prop={<Flask x={262} y={-470} c="#ff5fa2" />} /></Card>
        <Card y={1280} bg="#2c2a66" label="C · NOCNY NERD"><Hero x={580} y={1890} s={0.62} v="hoodie" pose={POSES.wave} mood="wow" /></Card>
      </svg>
    </AbsoluteFill>
  );
};
