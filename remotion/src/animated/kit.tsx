import React from 'react';
import {AbsoluteFill, interpolate, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {font} from '../theme';
import {Grain} from '../components/Grain';

// Drawing kit for the 2D "story animation" style: flat colours, thick dark outlines, stick people,
// a cartoon axolotl, props, and effects (pops, shakes, speed lines, sparkles).
export const P = {
  line: '#1E1B2E',
  paper: '#FFF4E0',
  sky: '#9AD3F5',
  skyNight: '#2C3E66',
  sea: '#3F8FD2',
  water: '#7FD3E0',
  grass: '#8BCB6A',
  ground: '#E6C79C',
  pink: '#FF9EB5',
  gill: '#E8506E',
  yellow: '#FFC93C',
  red: '#E5484D',
  wood: '#B97A45',
  stone: '#C9C2B8',
  white: '#FFFFFF',
  sepia: '#D9B98C',
};
export const LW = 7; // outline width
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// 0..1 spring that starts at `at` (frame).
export const usePop = (at: number, damping = 11) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - at, fps, config: {damping, stiffness: 190}, durationInFrames: 16});
};

// Linear 0..1 between two frames.
export const useT = (from: number, to: number) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [from, Math.max(from + 1, to)], [0, 1], clamp);
};

// A shot: full-frame background colour, a slowly moving camera and optional shake hits.
export const Shot: React.FC<{
  bg: string;
  frames: number;
  zoom?: [number, number];
  pan?: [number, number];
  origin?: string;
  shakes?: number[];
  children: React.ReactNode;
}> = ({bg, frames, zoom = [1, 1.08], pan = [0, 0], origin = '50% 40%', shakes = [], children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = interpolate(frame, [0, Math.max(frames, 1)], [0, 1], clamp);
  // punch-in on the cut
  const settle = spring({frame, fps, config: {damping: 16, stiffness: 200}, durationInFrames: 10});
  const scale = (zoom[0] + (zoom[1] - zoom[0]) * p) * (1 + 0.07 * (1 - settle));
  let dx = pan[0] + (pan[1] - pan[0]) * p;
  let dy = 0;
  for (const s of shakes) {
    const k = frame - s;
    if (k >= 0 && k < 12) {
      const amp = 22 * (1 - k / 12);
      dx += (random(`sx${s}${k}`) - 0.5) * 2 * amp;
      dy += (random(`sy${s}${k}`) - 0.5) * 2 * amp;
    }
  }
  return (
    <AbsoluteFill style={{background: bg, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${dx}px, ${dy}px) scale(${scale})`, transformOrigin: origin}}>
        <svg width={1080} height={1920} style={{position: 'absolute'}}>
          {children}
        </svg>
      </AbsoluteFill>
      <Grain amount={0.09} vignette={0.25} />
    </AbsoluteFill>
  );
};

// Pick which sub-shot is on screen: cuts are frames where shot 1, 2, ... start.
export const shotIndex = (frame: number, cuts: number[]) => cuts.filter((c) => frame >= c).length;

// --- scenery -------------------------------------------------------------------------------

export const Ground: React.FC<{y: number; color?: string}> = ({y, color = P.ground}) => (
  <path d={`M -20 ${y} Q 270 ${y - 30} 540 ${y} T 1100 ${y} L 1100 1940 L -20 1940 Z`} fill={color} stroke={P.line} strokeWidth={LW} />
);

export const Waves: React.FC<{y: number; color?: string; t?: number}> = ({y, color = P.sea, t = 0}) => {
  const o = (t * 80) % 160;
  let d = `M ${-160 + o} ${y}`;
  for (let x = -160 + o; x < 1240; x += 80) d += ` q 40 -26 80 0`;
  return <path d={`${d} L 1240 1940 L -160 1940 Z`} fill={color} stroke={P.line} strokeWidth={LW} />;
};

export const Cloud: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -90 20 a 40 40 0 0 1 30 -55 a 55 55 0 0 1 100 -5 a 40 40 0 0 1 50 60 Z" fill={P.white} stroke={P.line} strokeWidth={LW} />
  </g>
);

export const Sun: React.FC<{x: number; y: number; r?: number; spin?: number}> = ({x, y, r = 70, spin = 0}) => (
  <g transform={`translate(${x} ${y}) rotate(${spin})`}>
    {Array.from({length: 10}, (_, i) => (
      <line key={i} x1={0} y1={-r - 18} x2={0} y2={-r - 48} stroke={P.line} strokeWidth={LW} strokeLinecap="round" transform={`rotate(${i * 36})`} />
    ))}
    <circle r={r} fill={P.yellow} stroke={P.line} strokeWidth={LW} />
  </g>
);

// Paris of the 1860s, simplified: rooftops, a domed building, the twin towers of Notre-Dame, the Seine.
export const Paris: React.FC<{y: number}> = ({y}) => (
  <g>
    <path d={`M 0 ${y} L 0 ${y - 140} L 90 ${y - 140} L 120 ${y - 190} L 150 ${y - 140} L 230 ${y - 140} L 230 ${y - 220} L 260 ${y - 240} L 290 ${y - 220} L 290 ${y} Z`} fill="#C8B6E2" stroke={P.line} strokeWidth={LW} />
    {/* Notre-Dame: two square towers */}
    <path d={`M 330 ${y} L 330 ${y - 330} L 430 ${y - 330} L 430 ${y - 250} L 520 ${y - 250} L 520 ${y - 330} L 620 ${y - 330} L 620 ${y} Z`} fill="#B6A2D6" stroke={P.line} strokeWidth={LW} />
    <circle cx={475} cy={y - 190} r={42} fill={P.yellow} stroke={P.line} strokeWidth={LW} />
    {[360, 400, 550, 590].map((x) => (
      <rect key={x} x={x - 12} y={y - 300} width={24} height={50} rx={12} fill={P.line} />
    ))}
    {/* dome */}
    <path d={`M 660 ${y} L 660 ${y - 160} L 700 ${y - 160} A 90 90 0 0 1 880 ${y - 160} L 920 ${y - 160} L 920 ${y} Z`} fill="#C8B6E2" stroke={P.line} strokeWidth={LW} />
    <path d={`M 940 ${y} L 940 ${y - 120} L 1000 ${y - 170} L 1080 ${y - 120} L 1080 ${y} Z`} fill="#B6A2D6" stroke={P.line} strokeWidth={LW} />
    <rect x={-10} y={y} width={1100} height={120} fill={P.sea} stroke={P.line} strokeWidth={LW} />
  </g>
);

// --- people ----------------------------------------------------------------------------------

export type Face = 'smile' | 'o' | 'worried' | 'flat' | 'grin';

// Stick person standing on (x, y). Angles in degrees: 0 = arm straight down, 90 = straight out.
export const Stick: React.FC<{
  x: number;
  y: number;
  s?: number;
  armL?: number;
  armR?: number;
  walk?: number; // phase in radians; legs and arms swing
  hat?: boolean;
  mustache?: boolean;
  face?: Face;
  tilt?: number;
  flip?: boolean;
}> = ({x, y, s = 1, armL = 20, armR = 20, walk, hat, mustache, face = 'smile', tilt = 0, flip}) => {
  const swing = walk !== undefined ? Math.sin(walk) * 28 : 0;
  const bob = walk !== undefined ? Math.abs(Math.cos(walk)) * 8 : 0;
  const hip = -120;
  const neck = -250;
  const leg = (a: number) => `M 0 ${hip} l ${Math.sin((a * Math.PI) / 180) * 120} ${Math.cos((a * Math.PI) / 180) * 120}`;
  const arm = (side: number, a: number) =>
    `M 0 ${neck + 20} l ${side * Math.sin((a * Math.PI) / 180) * 100} ${Math.cos((a * Math.PI) / 180) * 100}`;
  const st = {stroke: P.line, strokeWidth: LW + 3, strokeLinecap: 'round' as const, fill: 'none'};
  return (
    <g transform={`translate(${x} ${y - bob}) scale(${flip ? -s : s} ${s}) rotate(${tilt})`}>
      <path d={leg(14 + swing)} {...st} />
      <path d={leg(-14 - swing)} {...st} />
      <path d={`M 0 ${hip} L 0 ${neck}`} {...st} />
      <path d={arm(-1, armL - swing * 0.6)} {...st} />
      <path d={arm(1, armR + swing * 0.6)} {...st} />
      <circle cx={0} cy={neck - 48} r={48} fill={P.white} stroke={P.line} strokeWidth={LW} />
      <circle cx={-16} cy={neck - 54} r={6} fill={P.line} />
      <circle cx={16} cy={neck - 54} r={6} fill={P.line} />
      {face === 'smile' && <path d={`M -18 ${neck - 32} Q 0 ${neck - 18} 18 ${neck - 32}`} {...st} strokeWidth={5} />}
      {face === 'grin' && <path d={`M -22 ${neck - 34} Q 0 ${neck - 6} 22 ${neck - 34} Z`} fill={P.line} />}
      {face === 'o' && <circle cx={0} cy={neck - 28} r={10} fill={P.line} />}
      {face === 'worried' && <path d={`M -18 ${neck - 24} Q 0 ${neck - 38} 18 ${neck - 24}`} {...st} strokeWidth={5} />}
      {face === 'flat' && <path d={`M -16 ${neck - 28} L 16 ${neck - 28}`} {...st} strokeWidth={5} />}
      {mustache && <path d={`M -26 ${neck - 38} q 13 -12 26 0 q 13 -12 26 0`} {...st} strokeWidth={7} />}
      {hat && (
        <g>
          <rect x={-58} y={neck - 100} width={116} height={14} rx={6} fill={P.line} />
          <rect x={-36} y={neck - 178} width={72} height={82} rx={6} fill={P.line} />
          <rect x={-36} y={neck - 118} width={72} height={12} fill={P.red} />
        </g>
      )}
    </g>
  );
};

// --- animals ---------------------------------------------------------------------------------

// Cartoon axolotl from the side, facing right; (x, y) is the belly centre.
export const Axo: React.FC<{
  x: number;
  y: number;
  s?: number;
  flip?: boolean;
  gills?: number; // 0..1
  legs?: boolean;
  adult?: boolean; // metamorphosed: no gills, no fin, spots, darker
  blink?: boolean;
  wag?: number; // radians
  mouth?: 'smile' | 'o' | 'flat';
  color?: string;
  gillsOnly?: boolean; // draw just the gills (e.g. cut gills falling away)
}> = ({x, y, s = 1, flip, gills = 1, legs = true, adult, blink, wag = 0, mouth = 'smile', color, gillsOnly}) => {
  const body = color ?? (adult ? '#8C7A5B' : P.pink);
  const tail = Math.sin(wag) * 18;
  const st = {stroke: P.line, strokeWidth: LW};
  const gillEls = (
    <>
      {/* gills: three feathery stalks on each side of the head, sweeping back */}
      {gills > 0.02 &&
        [-155, -128, -100].map((a, i) => {
          const len = 95 * gills;
          const rad = (a * Math.PI) / 180;
          const bx = 78 + i * 6;
          const by = -46 + i * 16;
          const ex = bx + Math.cos(rad) * len;
          const ey = by + Math.sin(rad) * len;
          const nx = -Math.sin(rad);
          const ny = Math.cos(rad);
          return (
            <g key={i}>
              {Array.from({length: 6}, (_, k) => {
                const t = (k + 1.5) / 7;
                const px = bx + (ex - bx) * t;
                const py = by + (ey - by) * t;
                const l = 18 * gills * (1 - t * 0.3);
                return (
                  <path key={k} d={`M ${px} ${py} l ${nx * l - 6} ${ny * l} M ${px} ${py} l ${-nx * l - 6} ${-ny * l}`}
                    stroke={P.gill} strokeWidth={6} strokeLinecap="round" />
                );
              })}
              <path d={`M ${bx} ${by} L ${ex} ${ey}`} stroke={P.line} strokeWidth={18} strokeLinecap="round" />
              <path d={`M ${bx} ${by} L ${ex} ${ey}`} stroke={P.gill} strokeWidth={9} strokeLinecap="round" />
            </g>
          );
        })}
    </>
  );
  if (gillsOnly) return <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>{gillEls}</g>;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {/* tail with fin */}
      <path
        d={`M -60 -10 C -150 ${-30 + tail} -230 ${-10 + tail} -290 ${tail * 1.6} C -220 ${40 + tail} -140 50 -60 40 Z`}
        fill={body}
        {...st}
      />
      {!adult && (
        <path d={`M -80 -28 C -160 ${-70 + tail} -240 ${-40 + tail} -290 ${tail * 1.6} C -230 ${-20 + tail} -150 -10 -80 -10 Z`} fill={body} opacity={0.75} {...st} />
      )}
      {legs && (
        <g>
          <path d="M -40 30 l -18 52 l -16 6 M -58 82 l 4 10 M -58 82 l 14 6" fill="none" {...st} strokeLinecap="round" />
          <path d="M 50 34 l 10 50 l -14 8 M 60 84 l 6 10 M 60 84 l 16 4" fill="none" {...st} strokeLinecap="round" />
        </g>
      )}
      {/* body */}
      <ellipse cx={0} cy={0} rx={100} ry={52} fill={body} {...st} />
      {/* head */}
      <ellipse cx={110} cy={-18} rx={78} ry={62} fill={body} {...st} />
      {adult &&
        [[-40, -10], [10, 12], [60, -22], [-70, 14], [120, -50], [30, -30]].map(([sx, sy], i) => (
          <circle key={i} cx={sx} cy={sy} r={9} fill="#F2D36B" stroke={P.line} strokeWidth={3} />
        ))}
      {gillEls}
      {/* face */}
      {blink ? (
        <path d="M 128 -34 l 22 0" stroke={P.line} strokeWidth={6} strokeLinecap="round" />
      ) : (
        <g>
          <circle cx={140} cy={-34} r={13} fill={P.line} />
          <circle cx={145} cy={-39} r={4} fill={P.white} />
        </g>
      )}
      {mouth === 'smile' && <path d="M 140 4 Q 165 18 184 -4" fill="none" stroke={P.line} strokeWidth={6} strokeLinecap="round" />}
      {mouth === 'o' && <ellipse cx={170} cy={4} rx={10} ry={13} fill={P.line} />}
      {mouth === 'flat' && <path d="M 146 4 L 182 0" stroke={P.line} strokeWidth={6} strokeLinecap="round" />}
      <ellipse cx={120} cy={-2} rx={14} ry={8} fill={P.red} opacity={adult ? 0 : 0.35} />
    </g>
  );
};

// --- props -----------------------------------------------------------------------------------

export const Ship: React.FC<{x: number; y: number; s?: number; rock?: number}> = ({x, y, s = 1, rock = 0}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${rock})`}>
    <path d="M -220 0 L 220 0 L 170 90 L -180 90 Z" fill={P.wood} stroke={P.line} strokeWidth={LW} />
    <line x1={0} y1={0} x2={0} y2={-300} stroke={P.line} strokeWidth={LW + 3} />
    <path d="M 8 -290 L 150 -60 L 8 -60 Z" fill={P.white} stroke={P.line} strokeWidth={LW} />
    <path d="M -8 -260 L -140 -60 L -8 -60 Z" fill={P.white} stroke={P.line} strokeWidth={LW} />
    <path d="M 0 -300 l 60 15 l -60 15 Z" fill={P.red} stroke={P.line} strokeWidth={4} />
    {[-140, -60].map((cx) => (
      <Crate key={cx} x={cx} y={-50} s={0.6} />
    ))}
  </g>
);

export const Crate: React.FC<{x: number; y: number; s?: number; label?: string}> = ({x, y, s = 1, label}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-70} y={-70} width={140} height={140} fill={P.wood} stroke={P.line} strokeWidth={LW} />
    <path d="M -70 -70 L 70 70 M 70 -70 L -70 70" stroke={P.line} strokeWidth={5} />
    {label && (
      <text x={0} y={12} textAnchor="middle" fontFamily={font.display} fontWeight={900} fontSize={44} fill={P.white} stroke={P.line} strokeWidth={6} paintOrder="stroke">
        {label}
      </text>
    )}
  </g>
);

export const Tank: React.FC<{x: number; y: number; w: number; h: number; children?: React.ReactNode}> = ({x, y, w, h, children}) => (
  <g>
    <rect x={x} y={y + h * 0.18} width={w} height={h * 0.82} fill={P.water} opacity={0.85} />
    {children}
    <rect x={x} y={y} width={w} height={h} fill="none" stroke={P.line} strokeWidth={LW + 2} rx={10} />
    <line x1={x + 20} y1={y + h * 0.18} x2={x + w - 20} y2={y + h * 0.18} stroke={P.white} strokeWidth={5} opacity={0.8} />
    <rect x={x - 10} y={y + h - 4} width={w + 20} height={24} fill={P.wood} stroke={P.line} strokeWidth={LW} />
  </g>
);

export const Book: React.FC<{x: number; y: number; s?: number; title: string; open?: number}> = ({x, y, s = 1, title, open = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={`M 0 0 L ${-260 * open} -20 L ${-260 * open} 300 L 0 320 Z`} fill={P.white} stroke={P.line} strokeWidth={LW} />
    <path d="M 0 0 L 260 -20 L 260 300 L 0 320 Z" fill={P.white} stroke={P.line} strokeWidth={LW} />
    {[60, 100, 140, 180].map((ly) => (
      <line key={ly} x1={30} y1={ly} x2={230} y2={ly - 12} stroke="#B8B0A6" strokeWidth={6} />
    ))}
    <text x={-130 * open} y={150} textAnchor="middle" fontFamily={font.display} fontWeight={900} fontSize={58} fill={P.red} transform={`rotate(-6 ${-130 * open} 150)`}>
      {title}
    </text>
  </g>
);

export const Calendar: React.FC<{x: number; y: number; label: string; flip: number}> = ({x, y, label, flip}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-150} y={-170} width={300} height={340} rx={18} fill={P.white} stroke={P.line} strokeWidth={LW} />
    <rect x={-150} y={-170} width={300} height={90} rx={18} fill={P.red} stroke={P.line} strokeWidth={LW} />
    <text x={0} y={60} textAnchor="middle" fontFamily={font.display} fontWeight={900} fontSize={110} fill={P.line}>
      {label}
    </text>
    {/* the page flying off */}
    {flip > 0 && flip < 1 && (
      <rect x={-150} y={-80} width={300} height={250} fill={P.white} stroke={P.line} strokeWidth={LW}
        transform={`translate(${flip * 300} ${-flip * 500}) rotate(${flip * 70})`} />
    )}
  </g>
);

export const Bottle: React.FC<{x: number; y: number; s?: number; tilt?: number; label: string}> = ({x, y, s = 1, tilt = 0, label}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${tilt})`}>
    <rect x={-25} y={-210} width={50} height={60} fill={P.wood} stroke={P.line} strokeWidth={LW} />
    <path d="M -30 -150 L 30 -150 L 30 -110 L 80 -60 L 80 120 L -80 120 L -80 -60 L -30 -110 Z" fill="#B7E4C7" stroke={P.line} strokeWidth={LW} />
    <rect x={-60} y={-20} width={120} height={80} fill={P.white} stroke={P.line} strokeWidth={5} />
    <text x={0} y={36} textAnchor="middle" fontFamily={font.display} fontWeight={900} fontSize={48} fill={P.line}>
      {label}
    </text>
  </g>
);

export const Egg: React.FC<{x: number; y: number; r?: number; crack?: number}> = ({x, y, r = 40, crack = 0}) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#DFF3E4" stroke={P.line} strokeWidth={5} opacity={0.95} />
    <circle cx={-r * 0.15} cy={-r * 0.1} r={r * 0.45} fill={P.line} opacity={0.8} />
    {crack > 0 && <path d={`M ${-r} -4 l 14 -12 l 14 14 l 14 -14 l 14 12`} stroke={P.line} strokeWidth={4} fill="none" opacity={crack} />}
  </g>
);

export const Scissors: React.FC<{x: number; y: number; s?: number; open: number; rot?: number}> = ({x, y, s = 1, open, rot = 0}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${rot})`}>
    {[1, -1].map((side) => (
      <g key={side} transform={`rotate(${side * open * 18})`}>
        <path d={`M 0 0 L 200 ${side * 10} L 0 ${side * 26} Z`} fill={P.stone} stroke={P.line} strokeWidth={LW} />
        <circle cx={-60} cy={side * 34} r={34} fill="none" stroke={P.red} strokeWidth={16} />
      </g>
    ))}
    <circle r={10} fill={P.line} />
  </g>
);

// --- effects ---------------------------------------------------------------------------------

export const Sparkles: React.FC<{x: number; y: number; t: number; n?: number; r?: number; color?: string}> = ({x, y, t, n = 8, r = 160, color = P.yellow}) => {
  if (t <= 0 || t >= 1) return null;
  return (
    <g transform={`translate(${x} ${y})`} opacity={1 - t}>
      {Array.from({length: n}, (_, i) => {
        const a = (i / n) * Math.PI * 2;
        const d = r * (0.4 + t);
        return (
          <path key={i} transform={`translate(${Math.cos(a) * d} ${Math.sin(a) * d}) scale(${1 - t * 0.5})`}
            d="M 0 -22 L 6 -6 L 22 0 L 6 6 L 0 22 L -6 6 L -22 0 L -6 -6 Z" fill={color} stroke={P.line} strokeWidth={3} />
        );
      })}
    </g>
  );
};

export const SpeedLines: React.FC<{t: number; color?: string}> = ({t, color = P.line}) => (
  <g opacity={0.35 * (1 - t)}>
    {Array.from({length: 14}, (_, i) => {
      const y = 200 + random(`sl${i}`) * 1100;
      const len = 200 + random(`sll${i}`) * 300;
      const x = 1200 - ((t * 2200 + random(`slx${i}`) * 900) % 2200);
      return <line key={i} x1={x} y1={y} x2={x + len} y2={y} stroke={color} strokeWidth={8} strokeLinecap="round" />;
    })}
  </g>
);

export const Burst: React.FC<{x: number; y: number; r: number; color?: string; spikes?: number}> = ({x, y, r, color = P.yellow, spikes = 14}) => {
  let d = '';
  for (let i = 0; i < spikes * 2; i++) {
    const a = (i / (spikes * 2)) * Math.PI * 2;
    const rr = i % 2 ? r * 0.72 : r;
    d += `${i ? 'L' : 'M'} ${x + Math.cos(a) * rr} ${y + Math.sin(a) * rr} `;
  }
  return <path d={d + 'Z'} fill={color} stroke={P.line} strokeWidth={LW} />;
};

// Big comic text that pops in at `at`.
export const Pop: React.FC<{x: number; y: number; at: number; size?: number; color?: string; rot?: number; children: React.ReactNode}> = ({
  x, y, at, size = 120, color = P.yellow, rot = -4, children,
}) => {
  const p = usePop(at, 9);
  if (p <= 0.001) return null;
  return (
    <text x={x} y={y} textAnchor="middle" fontFamily={font.display} fontWeight={900} fontSize={size} fill={color}
      stroke={P.line} strokeWidth={14} paintOrder="stroke" strokeLinejoin="round"
      transform={`translate(${x} ${y}) scale(${p}) rotate(${rot}) translate(${-x} ${-y})`}>
      {children}
    </text>
  );
};

// Speech or thought bubble with short text, popping in at `at`.
export const Bubble: React.FC<{x: number; y: number; at: number; w?: number; tailX?: number; tailY?: number; children: React.ReactNode; size?: number}> = ({
  x, y, at, w = 260, tailX, tailY, children, size = 80,
}) => {
  const p = usePop(at);
  if (p <= 0.001) return null;
  const h = size * 1.6;
  return (
    <g transform={`translate(${x} ${y}) scale(${p}) translate(${-x} ${-y})`}>
      {tailX !== undefined && tailY !== undefined && (
        <path d={`M ${x - 30} ${y + h / 2 - 10} L ${tailX} ${tailY} L ${x + 30} ${y + h / 2 - 10} Z`} fill={P.white} stroke={P.line} strokeWidth={LW} />
      )}
      <rect x={x - w / 2} y={y - h / 2} width={w} height={h} rx={h / 2} fill={P.white} stroke={P.line} strokeWidth={LW} />
      <rect x={x - 30} y={y + h / 2 - 16} width={60} height={14} fill={P.white} />
      <text x={x} y={y + size * 0.35} textAnchor="middle" fontFamily={font.display} fontWeight={900} fontSize={size} fill={P.line}>
        {children}
      </text>
    </g>
  );
};

export const Label: React.FC<{x: number; y: number; children: React.ReactNode; size?: number; color?: string}> = ({x, y, children, size = 56, color = P.line}) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={font.hand} fontWeight={700} fontSize={size} fill={color} stroke={P.paper} strokeWidth={10} paintOrder="stroke">
    {children}
  </text>
);
