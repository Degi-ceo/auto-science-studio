import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

// Film grain and a soft vignette in plain SVG/CSS (no WebGL: @remotion/effects renders blank here,
// PLAN.md section 10). The noise seed changes every 2 frames so the grain moves like film.
export const Grain: React.FC<{amount?: number; vignette?: number}> = ({amount = 0.11, vignette = 0.45}) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / 2) % 97;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0, opacity: amount, mixBlendMode: 'overlay'}}>
        <filter id={`grain${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
      </svg>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 75% 60% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${vignette}) 100%)`}} />
    </AbsoluteFill>
  );
};
