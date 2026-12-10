import React, {useId} from 'react';
import {spring} from 'remotion';
import {INK, LW} from './style';

// Small 2D rig toolkit: vectors, two-bone IK, seamless inked unions, keyed poses with springs.

export type V = [number, number];
export const add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1]];
export const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1]];
export const mul = (a: V, k: number): V => [a[0] * k, a[1] * k];
export const len = (a: V) => Math.hypot(a[0], a[1]);
export const rot = (v: V, deg: number): V => {
  const r = (deg * Math.PI) / 180;
  const c = Math.cos(r);
  const s = Math.sin(r);
  return [v[0] * c - v[1] * s, v[0] * s + v[1] * c];
};
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const ang = (v: V) => (Math.atan2(v[1], v[0]) * 180) / Math.PI;
export const useUid = (p = 'u') => p + useId().replace(/[^a-zA-Z0-9]/g, '');

// Two-bone IK. bend = +1 or -1 picks the side the joint folds to.
export const ik = (A: V, T: V, l1: number, l2: number, bend: number): {joint: V; end: V} => {
  const v = sub(T, A);
  const d0 = len(v) || 0.001;
  const d = Math.min(Math.max(d0, Math.abs(l1 - l2) + 1), l1 + l2 - 0.5);
  const dir: V = [v[0] / d0, v[1] / d0];
  const end = add(A, mul(dir, d));
  const a = Math.acos(Math.min(1, Math.max(-1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))));
  const base = Math.atan2(dir[1], dir[0]) + bend * a;
  return {joint: [A[0] + Math.cos(base) * l1, A[1] + Math.sin(base) * l1], end};
};

export const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} a ${rx} ${ry} 0 1 0 ${2 * rx} 0 a ${rx} ${ry} 0 1 0 ${-2 * rx} 0 Z`;
export const seg = (a: V, b: V) => `M ${a[0].toFixed(1)} ${a[1].toFixed(1)} L ${b[0].toFixed(1)} ${b[1].toFixed(1)}`;

// A piece is either a filled closed path, or (with w) a round-capped tube along the path.
// Pieces in one group are outlined as a single union: no ink lines where they overlap.
export type Piece = {
  d: string;
  fill: string;
  w?: number;
  t?: string;
  inner?: React.ReactNode; // drawn clipped inside a filled piece (shading, details)
  shade?: string; // for tubes: shadow colour on the lower right side
};

const BIG = {x: -4000, y: -4000, width: 8000, height: 8000};

export const Pieces: React.FC<{items: Piece[]; lw?: number}> = ({items, lw = LW.contour}) => {
  const id = useUid('pc');
  return (
    <g>
      {items.map((p, i) =>
        p.w ? (
          <path key={`o${i}`} d={p.d} transform={p.t} fill="none" stroke={INK} strokeWidth={p.w + 2 * lw} strokeLinecap="round" strokeLinejoin="round" />
        ) : (
          <path key={`o${i}`} d={p.d} transform={p.t} fill={INK} stroke={INK} strokeWidth={2 * lw} strokeLinejoin="round" />
        ),
      )}
      {items.map((p, i) => (
        <g key={`f${i}`} transform={p.t}>
          {p.w ? (
            <>
              <path d={p.d} fill="none" stroke={p.fill} strokeWidth={p.w} strokeLinecap="round" strokeLinejoin="round" />
              {p.shade && (
                <>
                  <mask id={`${id}m${i}`} maskUnits="userSpaceOnUse" {...BIG}>
                    <path d={p.d} fill="none" stroke="#fff" strokeWidth={p.w} strokeLinecap="round" strokeLinejoin="round" />
                  </mask>
                  <g mask={`url(#${id}m${i})`}>
                    <path d={p.d} fill="none" stroke={p.shade} strokeWidth={p.w} strokeLinecap="round" strokeLinejoin="round" transform={`translate(${p.w * 0.42} ${p.w * 0.2})`} />
                  </g>
                </>
              )}
            </>
          ) : (
            <>
              <path d={p.d} fill={p.fill} />
              {p.inner && (
                <>
                  <clipPath id={`${id}c${i}`}>
                    <path d={p.d} />
                  </clipPath>
                  <g clipPath={`url(#${id}c${i})`}>{p.inner}</g>
                </>
              )}
            </>
          )}
        </g>
      ))}
    </g>
  );
};

// ---- keyed animation: each key pulls the running value towards its target with a spring ----

export type Key<T> = {at: number; to: Partial<T>; damping?: number; stiffness?: number};

const mix = (a: any, b: any, t: number): any => {
  if (typeof a === 'number' && typeof b === 'number') return lerp(a, b, t);
  if (Array.isArray(a) && Array.isArray(b)) return a.map((x, i) => mix(x, b[i], t));
  return t > 0.5 ? b : a; // discrete values (hand shapes) switch halfway
};

export const evalKeys = <T extends Record<string, any>>(base: T, keys: Key<T>[], frame: number, fps: number): T => {
  let cur: any = {...base};
  for (const k of keys) {
    if (frame < k.at) break;
    const t = spring({frame: frame - k.at, fps, config: {damping: k.damping ?? 11, stiffness: k.stiffness ?? 170, mass: 0.8}});
    const next: any = {...cur};
    for (const name of Object.keys(k.to)) next[name] = mix(cur[name], (k.to as any)[name], t);
    cur = next;
  }
  return cur as T;
};

// Characters move on twos (15 poses per second) while the camera stays on ones.
export const onTwos = (frame: number) => Math.floor(frame / 2) * 2;

// Deterministic blink: a few 4-frame blinks at uneven intervals.
export const autoBlink = (frame: number, seed = 0) => {
  const period = 96;
  const f = (frame + seed * 37) % period;
  const second = ((frame + seed * 37) % (period * 3)) > period * 2 ? 22 : -100;
  return (f >= 60 && f < 64) || (f >= second && f < second + 4);
};

// Hand-drawn line wobble: displaces everything inside by a few pixels, new seed every 3 frames.
export const Boil: React.FC<{frame: number; amount?: number; children: React.ReactNode}> = ({frame, amount = 3.2, children}) => {
  const id = useUid('boil');
  const seed = 3 + (Math.floor(frame / 3) % 4);
  return (
    <g>
      <filter id={id} filterUnits="userSpaceOnUse" {...BIG}>
        <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves={2} seed={seed} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={amount} xChannelSelector="R" yChannelSelector="G" />
      </filter>
      <g filter={`url(#${id})`}>{children}</g>
    </g>
  );
};
