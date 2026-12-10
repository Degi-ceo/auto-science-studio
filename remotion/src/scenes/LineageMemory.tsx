import React from 'react';
import {AbsoluteFill, interpolate, random, useCurrentFrame} from 'remotion';
import {color, font, layout, size} from '../theme';
import type {SceneProps} from './index';

// Amputated limb with the cells that gather at the stump.
// step 0: the old assumption, cells lose their identity (go grey)
// step 1: the 2009 experiment, one tissue's cells carry a glowing tag
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const TISSUE = {skin: '#E8B98A', muscle: '#E26D5C', bone: '#C9D6E8'};
const GFP = '#5CFF7A';
const CY = 720;
const CUT_X = 560;
const LIMB_H = 250;

type Origin = keyof typeof TISSUE;
const CELLS = Array.from({length: 46}, (_, i) => {
  const a = random(`a${i}`) * Math.PI - Math.PI / 2;
  const d = Math.sqrt(random(`d${i}`));
  const x = CUT_X + 26 + Math.cos(a) * d * 190;
  const y = CY + Math.sin(a) * d * (LIMB_H / 2 - 14);
  const dy = Math.abs(y - CY);
  const origin: Origin = dy < 30 ? 'bone' : dy < 88 ? 'muscle' : 'skin';
  return {x, y, origin, r: 13 + random(`r${i}`) * 5, phase: random(`p${i}`) * 6.28, delay: random(`t${i}`) * 14};
});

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

export const LineageMemory: React.FC<SceneProps> = ({frames, steps, caption}) => {
  const frame = useCurrentFrame();
  const wipeAt = steps[0] ?? Math.round(frames * 0.3);
  const tagAt = steps[1] ?? Math.round(frames * 0.7);
  const drawn = interpolate(frame, [0, 14], [0, 1], clamp);
  const wipe = interpolate(frame, [wipeAt, wipeAt + 18], [0, 1], clamp);
  const tag = interpolate(frame, [tagAt, tagAt + 10], [0, 1], clamp);
  const pulse = 0.75 + 0.25 * Math.sin((frame - tagAt) / 4);
  const left = 90;

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: 'translateY(110px) scale(1.28)', transformOrigin: `40px ${CY}px`}}>
      <svg width={layout.width} height={layout.height} style={{position: 'absolute'}}>
        <defs>
          <filter id="glow" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="9" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <clipPath id="limb">
            <rect x={left} y={CY - LIMB_H / 2} width={(CUT_X - left) * drawn} height={LIMB_H} />
          </clipPath>
        </defs>
        {/* limb in cross-section: skin, muscle, bone */}
        <g clipPath="url(#limb)">
          <rect x={left - 60} y={CY - LIMB_H / 2} width={CUT_X - left + 60} height={LIMB_H} rx={40} fill={TISSUE.skin} />
          <rect x={left - 60} y={CY - 96} width={CUT_X - left + 60} height={192} fill={TISSUE.muscle} />
          <rect x={left - 60} y={CY - 32} width={CUT_X - left + 60} height={64} fill={TISSUE.bone} />
        </g>
        {/* amputation line */}
        <path
          d={`M ${CUT_X} ${CY - LIMB_H / 2 - 50} L ${CUT_X} ${CY + LIMB_H / 2 + 50}`}
          stroke={color.text}
          strokeWidth={5}
          strokeDasharray="16 14"
          strokeLinecap="round"
          opacity={interpolate(frame, [10, 18], [0, 0.9], clamp)}
        />
        {/* cells at the stump */}
        {CELLS.map((c, i) => {
          const appear = interpolate(frame, [14 + c.delay, 24 + c.delay], [0, 1], clamp);
          const tagged = c.origin === 'muscle';
          const jx = Math.sin(frame / 9 + c.phase) * 3;
          const jy = Math.cos(frame / 11 + c.phase) * 3;
          const grey = '#8A95A3';
          const base = wipe > 0 ? grey : TISSUE[c.origin];
          const fill = tagged && tag > 0 ? GFP : base;
          return (
            <g key={i} opacity={appear} filter={tagged && tag > 0 ? 'url(#glow)' : undefined}>
              {wipe > 0 && wipe < 1 && <circle cx={c.x + jx} cy={c.y + jy} r={c.r} fill={TISSUE[c.origin]} opacity={1 - wipe} />}
              <circle
                cx={c.x + jx}
                cy={c.y + jy}
                r={c.r * (0.4 + 0.6 * appear)}
                fill={fill}
                opacity={tagged && tag > 0 ? pulse : wipe > 0 && wipe < 1 ? wipe : 1}
                stroke={color.bg}
                strokeWidth={3}
              />
            </g>
          );
        })}
      </svg>

      <Hand x={left + 190} y={CY - LIMB_H / 2 - 60} opacity={interpolate(frame, [12, 20], [0, 1], clamp) * (1 - tag)} tint={color.text}>
        amputated limb
      </Hand>
      <div style={{position: 'absolute', left: left + 14, top: CY - LIMB_H / 2 + 6, fontFamily: font.body, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: color.ink, opacity: drawn}}>SKIN</div>
      <div style={{position: 'absolute', left: left + 14, top: CY - 84, fontFamily: font.body, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: color.ink, opacity: drawn}}>MUSCLE</div>
      <div style={{position: 'absolute', left: left + 14, top: CY - 15, fontFamily: font.body, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: color.ink, opacity: drawn}}>BONE</div>

      <Hand x={CUT_X + 110} y={CY + LIMB_H / 2 + 66} opacity={wipe * (1 - tag)}>
        blank cells?
      </Hand>
      <Hand x={CUT_X + 110} y={CY + LIMB_H / 2 + 66} opacity={tag} tint={GFP}>
        glowing tag
      </Hand>
      </AbsoluteFill>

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
