import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {AxolotlChibi, DumerilChibi} from './chibi';
import {HostSprite} from './HostSprite';

// Style check: code-drawn characters next to the host sprite.
export const ChibiSheet: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#101626'}}>
      <Img src={staticFile('assets/bg/lab.jpg')} style={{position: 'absolute', width: 1080, height: 1920, filter: 'brightness(0.55) blur(4px)'}} />
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 14px 18px rgba(0,0,0,0.45))'}}>
        <g transform="translate(110 150) scale(0.6)"><DumerilChibi arm={f === 1 ? 0 : 1} lid={f === 1 ? 0 : 0.22} /></g>
        <g transform="translate(40 1260) scale(0.62)"><AxolotlChibi sway={f === 1 ? 1 : 0} blink={f === 1} /></g>
        <g transform="translate(600 1420) scale(0.42)"><AxolotlChibi body="#e9a0b4" sway={-0.5} /></g>
      </svg>
      <HostSprite pose="stand" x={830} bottom={1180} h={1040} />
    </AbsoluteFill>
  );
};
