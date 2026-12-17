import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {World} from '../types';

// The world's texture over the whole scene: a fine film grain (the set's `grain`) and a coarse paper fibre
// (texture.opacity), in plain SVG/CSS (no WebGL: @remotion/effects renders blank here, PLAN.md section 10).
// Both change texture.step_fps times a second; the seed comes from the frame number alone, so every render
// of a frame is the same.
export const Texture: React.FC<{grain: number; texture: World['texture']}> = ({grain, texture}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const step = Math.floor((frame * texture.step_fps) / fps);
  const grainSeed = step % 97;
  const fibreSeed = (step * 7 + 3) % 89;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0, opacity: grain, mixBlendMode: 'overlay'}}>
        <filter id={`grain${grainSeed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={grainSeed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#grain${grainSeed})`} />
      </svg>
      {texture.opacity > 0 && (
        <svg width="100%" height="100%" style={{position: 'absolute', inset: 0, opacity: texture.opacity, mixBlendMode: texture.blend}}>
          <filter id={`fibre${fibreSeed}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.011 0.045" numOctaves={3} seed={fibreSeed} stitchTiles="stitch" />
            <feColorMatrix type="saturate" values="0" />
            <feComponentTransfer>
              <feFuncA type="linear" slope={1} />
            </feComponentTransfer>
          </filter>
          <rect width="100%" height="100%" filter={`url(#fibre${fibreSeed})`} />
        </svg>
      )}
      <AbsoluteFill style={{background: `radial-gradient(ellipse 75% 60% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${texture.vignette}) 100%)`}} />
    </AbsoluteFill>
  );
};
