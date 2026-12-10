import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';

// Warm light washing over a chapter change, in CSS gradients (no WebGL, PLAN.md section 10).
// Lies on top of the cut; it does not move any timing.
export const LightLeak: React.FC<{frames: number; seed: number}> = ({frames, seed}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, frames - 1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const strength = Math.sin(p * Math.PI); // in, peak on the cut, out
  const fromLeft = seed % 2 === 0;
  const x = fromLeft ? -20 + 90 * p : 120 - 90 * p;
  const y = 20 + ((seed * 37) % 50);
  return (
    <AbsoluteFill
      style={{
        pointerEvents: 'none',
        mixBlendMode: 'screen',
        opacity: 0.85 * strength,
        background:
          `radial-gradient(ellipse 70% 45% at ${x}% ${y}%, rgba(255,170,60,0.95) 0%, rgba(255,110,40,0.55) 35%, rgba(255,80,30,0) 70%),` +
          `radial-gradient(ellipse 50% 35% at ${100 - x}% ${100 - y}%, rgba(255,220,150,0.6) 0%, rgba(255,200,120,0) 70%)`,
      }}
    />
  );
};
