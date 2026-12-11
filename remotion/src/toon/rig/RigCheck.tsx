import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {HostPose} from './HostRig';
import {TracedHost} from '../traced/TracedHost';

// Fidelity check. Frame 0: rig | reference. Frame 1: reference at 50% over the rig.
// Frames 2+: pose sheet, three poses per frame.
const POSES: Partial<HostPose>[] = [
  {lUpper: -40, lFore: -60, rUpper: 45, rFore: 60},
  {lUpper: -24, lFore: -128, lHand: 16, rUpper: 28, rFore: 132, rHand: -16, mouth: 'C'},
  {rUpper: 84, rFore: 166, armsFront: true, head: -6, mouth: 'E'},
  {lUpper: -112, lFore: -176, rUpper: 112, rFore: 176, armsFront: true, mouth: 'D'},
  {rUpper: 96, rFore: 214, armsFront: true, head: 5, blink: 0.5},
  {lUpper: -70, lFore: -70, rUpper: 22, rFore: 60, blink: 1, mouth: 'B', torso: 3},
  {lUpper: -40, lFore: -33}, {lUpper: -70, lFore: -63}, {lUpper: -100, lFore: -93},
];

export const RigCheck: React.FC = () => {
  const f = useCurrentFrame();
  if (f >= 2) {
    return (
      <AbsoluteFill style={{background: '#6f7480'}}>
        {[0, 1, 2].map((i) => (
          <svg key={i} viewBox={f === 4 ? "-500 400 900 900" : "-120 0 991 1700"} width={500} height={f === 4 ? 500 : 858} style={{position: 'absolute', left: i * 500, top: 420}}>
            <TracedHost pose={POSES[(f - 2) * 3 + i]} />
          </svg>
        ))}
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{background: '#6f7480'}}>
      <svg viewBox="0 0 751 1700" width={751} height={1700} style={{position: 'absolute', left: 0, top: 0}}><TracedHost /></svg>
      {f === 1 && <Img src={staticFile('assets/host/stand.png')} style={{position: 'absolute', left: 0, top: 0, width: 751, height: 1700, opacity: 0.5}} />}
      <Img src={staticFile('assets/host/stand.png')} style={{position: 'absolute', left: 751, top: 0, width: 751, height: 1700}} />
    </AbsoluteFill>
  );
};
