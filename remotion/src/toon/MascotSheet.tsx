import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Mascot} from './Mascot';
import {MascotPro} from './MascotPro';
import {StudyNight} from './backgrounds';
import {Vignette} from './ink';

// Frame 0: original host next to the upgraded one. Frames 1-3: the upgraded host alone.
export const MascotSheet: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <StudyNight />
        {f === 0 && <><Mascot x={280} y={1700} s={1.0} expr="smug" arms="wave" /><MascotPro x={790} y={1700} s={1.0} expr="smug" arms="wave" /></>}
        {f === 1 && <MascotPro x={540} y={1700} s={1.35} expr="smug" arms="wave" look={[4, 2]} />}
        {f === 2 && <MascotPro x={500} y={1700} s={1.35} expr="happy" arms="point" />}
        {f === 3 && <MascotPro x={540} y={1700} s={1.35} expr="think" arms="chin" look={[8, -8]} />}
        <Vignette strength={0.5} />
      </svg>
    </AbsoluteFill>
  );
};
