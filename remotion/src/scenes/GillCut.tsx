import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {color, font, layout, size} from '../theme';
import type {SceneProps} from './index';

// Axolotl seen from the front, three gill stalks on each side.
// step 0: the gills are cut off
// step 1: the animal stays in the water (the experiment failed)
// step 2: the gills grow back
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const BODY = '#F2B8C6';
const GILL = '#E2566F';
const CX = layout.width / 2;
const CY = 700;
const STALKS = [-58, -22, 14].map((deg, i) => ({deg, len: 250 - i * 18}));

const Stalk: React.FC<{side: 1 | -1; deg: number; len: number; grow: number; drop: number}> = ({side, deg, len, grow, drop}) => {
  const baseX = CX + side * 205;
  const l = len * grow;
  const fronds = Array.from({length: 7}, (_, i) => 40 + i * ((len - 50) / 7)).filter((d) => d < l);
  return (
    <g
      transform={`translate(${baseX + side * drop * 60} ${CY - 40 + drop * 520}) rotate(${side * (90 + deg) - 90 + side * drop * 40}) scale(1 ${side})`}
      opacity={1 - drop}
    >
      <path d={`M 0 0 L ${l} 0`} stroke={GILL} strokeWidth={26} strokeLinecap="round" />
      {fronds.map((d) => (
        <path key={d} d={`M ${d} 0 l 16 -46 M ${d} 0 l 16 46`} stroke={GILL} strokeWidth={9} strokeLinecap="round" />
      ))}
    </g>
  );
};

const Hand: React.FC<{x: number; y: number; opacity: number; children: React.ReactNode; tint?: string}> = ({x, y, opacity, children, tint}) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      transform: 'translate(-50%, -50%) rotate(-3deg)',
      whiteSpace: 'nowrap',
      fontFamily: font.hand,
      fontWeight: 700,
      fontSize: size.hand,
      color: tint ?? color.accent,
      opacity,
    }}
  >
    {children}
  </div>
);

export const GillCut: React.FC<SceneProps> = ({frames, steps, caption}) => {
  const frame = useCurrentFrame();
  const cutAt = steps[0] ?? Math.round(frames * 0.3);
  const failAt = steps[1] ?? Math.round(frames * 0.55);
  const growAt = steps[2] ?? Math.round(frames * 0.78);
  const appear = interpolate(frame, [0, 12], [0, 1], clamp);
  const cut = interpolate(frame, [cutAt, cutAt + 6], [0, 1], clamp);
  const drop = interpolate(frame, [cutAt + 4, cutAt + 22], [0, 1], clamp);
  const fail = interpolate(frame, [failAt, failAt + 8], [0, 1], clamp);
  const grow = interpolate(frame, [growAt, growAt + Math.max(30, frames - growAt - 20)], [0, 1], clamp);
  const bob = Math.sin(frame / 14) * 8;
  const blink = frame % 95 < 4 ? 0.15 : 1;

  return (
    <AbsoluteFill style={{opacity: appear}}>
      <svg width={layout.width} height={layout.height} style={{position: 'absolute'}}>
        {/* water line and bubbles: the animal never leaves the water */}
        <path d={`M 0 330 Q ${CX / 2} ${318 + bob / 2} ${CX} 330 T ${layout.width} 330`} stroke="#6FB7E8" strokeWidth={6} fill="none" opacity={0.7} />
        {[0, 1, 2].map((i) => {
          const t = ((frame + i * 37) % 110) / 110;
          return <circle key={i} cx={CX - 300 + i * 290} cy={1050 - t * 700} r={10 + i * 4} stroke="#6FB7E8" strokeWidth={4} fill="none" opacity={0.5 * (1 - t)} />;
        })}
        <g transform={`translate(0 ${bob})`}>
          {/* cut gills falling away */}
          {drop < 1 &&
            ([1, -1] as const).map((side) => STALKS.map((s) => <Stalk key={`${side}${s.deg}`} side={side} deg={s.deg} len={s.len} grow={1} drop={drop} />))}
          {/* regrowing gills */}
          {grow > 0 &&
            ([1, -1] as const).map((side) => STALKS.map((s) => <Stalk key={`g${side}${s.deg}`} side={side} deg={s.deg} len={s.len} grow={grow} drop={0} />))}
          {/* head */}
          <ellipse cx={CX} cy={CY} rx={250} ry={190} fill={BODY} />
          <circle cx={CX - 120} cy={CY - 40} r={20} fill={color.ink} opacity={blink} />
          <circle cx={CX + 120} cy={CY - 40} r={20} fill={color.ink} opacity={blink} />
          <path d={`M ${CX - 110} ${CY + 60} Q ${CX} ${CY + 120} ${CX + 110} ${CY + 60}`} stroke={color.ink} strokeWidth={8} fill="none" strokeLinecap="round" />
          {/* cut marks */}
          {([1, -1] as const).map((side) => (
            <path
              key={side}
              d={`M ${CX + side * 215} ${CY - 240} L ${CX + side * 215} ${CY + 130}`}
              stroke={color.text}
              strokeWidth={6}
              strokeDasharray="16 14"
              strokeLinecap="round"
              opacity={cut * (1 - grow)}
            />
          ))}
        </g>
      </svg>
      <Hand x={CX} y={CY - 330} opacity={cut * (1 - Math.min(1, fail * 2))} tint={color.text}>
        gills cut off
      </Hand>
      <Hand x={CX} y={CY - 330} opacity={Math.max(0, fail * 2 - 1) * (1 - Math.min(1, grow * 2))}>
        still in the water
      </Hand>
      <Hand x={CX} y={CY - 330} opacity={Math.max(0, grow * 2 - 1)} tint={GILL}>
        growing back
      </Hand>
      <div
        style={{
          position: 'absolute',
          left: layout.margin,
          right: layout.margin,
          top: 1180,
          fontFamily: font.body,
          fontWeight: 500,
          fontSize: 24,
          lineHeight: 1.3,
          color: color.text,
          opacity: 0.5,
        }}
      >
        Schematic, not to scale · {caption}
      </div>
    </AbsoluteFill>
  );
};
