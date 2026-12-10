import React from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {font, layout} from '../../theme';
import {Grain} from '../../components/Grain';

// Shared look for drawn scenes: a naturalist's plate. Ink lines with a slight wobble, watercolour
// washes with soft uneven edges, sepia hand-written labels with leader lines. It matches the
// 19th-century engravings the episodes use, so drawings and archive pictures read as one film.
export const PAPER = '#F3EDE0';
export const INK = '#2B2118';
export const SEPIA = '#6B4E2E';
export const RED = '#A8322A';
export const WATER = '#8FBCD0';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Put once inside each scene's <svg>.
export const PlateDefs: React.FC = () => (
  <defs>
    <filter id="wash" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves={3} seed={3} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={16} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="ink" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves={1} seed={7} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={2.5} xChannelSelector="R" yChannelSelector="G" />
    </filter>
  </defs>
);

// Paper, a double ruled border and the plate heading. Children are drawn on top.
export const Plate: React.FC<{title: string; footer: string; children: React.ReactNode}> = ({title, footer, children}) => (
  <AbsoluteFill style={{background: PAPER}}>
    <svg width={layout.width} height={layout.height} style={{position: 'absolute'}}>
      <rect x={36} y={36} width={layout.width - 72} height={layout.height - 72} fill="none" stroke={SEPIA} strokeWidth={3} opacity={0.55} />
      <rect x={48} y={48} width={layout.width - 96} height={layout.height - 96} fill="none" stroke={SEPIA} strokeWidth={1.2} opacity={0.45} />
    </svg>
    <div
      style={{
        position: 'absolute',
        top: layout.safeTop + 10,
        left: 0,
        right: 0,
        textAlign: 'center',
        fontFamily: font.serif,
        fontSize: 30,
        letterSpacing: 4,
        textTransform: 'uppercase',
        color: SEPIA,
      }}
    >
      {title}
    </div>
    {children}
    <div
      style={{
        position: 'absolute',
        top: 1440,
        left: layout.margin + 20,
        right: layout.margin + 20,
        textAlign: 'center',
        fontFamily: font.serif,
        fontStyle: 'italic',
        fontSize: 26,
        color: SEPIA,
        opacity: 0.8,
      }}
    >
      {footer}
    </div>
    <Grain amount={0.14} vignette={0.18} />
  </AbsoluteFill>
);

// Hand-written label with a leader line drawn from the text to the point it names.
export const Label: React.FC<{
  x: number;
  y: number;
  tx: number;
  ty: number;
  progress: number; // 0..1: line draws, then text fades in
  tint?: string;
  children: React.ReactNode;
}> = ({x, y, tx, ty, progress, tint = SEPIA, children}) => {
  if (progress <= 0) return null;
  const line = interpolate(progress, [0, 0.6], [0, 1], clamp);
  const text = interpolate(progress, [0.4, 1], [0, 1], clamp);
  const sx = x; // the line starts just above or below the text
  const sy = y + (ty > y ? 46 : -46);
  const mx = (sx + tx) / 2 + (ty - sy) * 0.2;
  const my = (sy + ty) / 2 - (tx - sx) * 0.2;
  return (
    <>
      <svg width={layout.width} height={layout.height} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <path
          d={`M ${sx} ${sy} Q ${mx} ${my} ${tx} ${ty}`}
          fill="none"
          stroke={tint}
          strokeWidth={3.5}
          strokeLinecap="round"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - line}
        />
        <circle cx={tx} cy={ty} r={7 * line} fill={tint} />
      </svg>
      <div
        style={{
          position: 'absolute',
          left: x,
          top: y,
          transform: 'translate(-50%, -50%) rotate(-2deg)',
          whiteSpace: 'nowrap',
          fontFamily: font.hand,
          fontWeight: 700,
          fontSize: 66,
          color: tint,
          opacity: text,
        }}
      >
        {children}
      </div>
    </>
  );
};

// Closed smooth outline through the points (Catmull-Rom turned into cubic Béziers).
export const smoothClosed = (pts: [number, number][]): string => {
  const n = pts.length;
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n];
    const p1 = pts[i];
    const p2 = pts[(i + 1) % n];
    const p3 = pts[(i + 2) % n];
    d +=
      ` C ${p1[0] + (p2[0] - p0[0]) / 6} ${p1[1] + (p2[1] - p0[1]) / 6}` +
      ` ${p2[0] - (p3[0] - p1[0]) / 6} ${p2[1] - (p3[1] - p1[1]) / 6} ${p2[0]} ${p2[1]}`;
  }
  return d + ' Z';
};
