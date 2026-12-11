import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {HostSprite, Mouth} from './HostSprite';

// Check sheet: frame 0..3 = mouth shapes, 4 = blink, on the study background.
export const HostSheet2: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#101626'}}>
      <Img src={staticFile('assets/bg/study.jpg')} style={{position: 'absolute', width: 1080, height: 1920, filter: 'brightness(0.6) blur(3px)'}} />
      <HostSprite pose="present" x={560} bottom={1980} h={1500} mouth={(f < 4 ? f : 0) as Mouth} blink={f === 4} />
    </AbsoluteFill>
  );
};
