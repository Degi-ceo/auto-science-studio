import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {HostRig} from './HostRig';

// B1 fidelity check: frame 0 = rig | reference side by side, frame 1 = rig with the reference at 50% on top.
export const RigCheck: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#6f7480'}}>
      <svg viewBox="0 0 751 1700" width={751} height={1700} style={{position: 'absolute', left: 0, top: 0}}><HostRig /></svg>
      {f === 1 && <Img src={staticFile('assets/host/stand.png')} style={{position: 'absolute', left: 0, top: 0, width: 751, height: 1700, opacity: 0.5}} />}
      <Img src={staticFile('assets/host/stand.png')} style={{position: 'absolute', left: 751, top: 0, width: 751, height: 1700}} />
    </AbsoluteFill>
  );
};
