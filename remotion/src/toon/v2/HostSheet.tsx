import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {INK, PAPER} from './style';
import {Face, FACES, Host, NEUTRAL, Pose, POSES, STAND} from './Host';
import {SCHOLAR} from './looks';
import {Axolotl} from './Axolotl';

// Model sheets for the host. Frame 0 = poses, frame 1 = expressions. Review at full size.

const P = (name?: string): Pose => ({...STAND, ...(name ? POSES[name] : {})});
const F = (name?: string): Face => ({...NEUTRAL, ...(name ? FACES[name] : {})});

const POSE_SHEET: [string | undefined, string | undefined][] = [
  [undefined, 'wry'], ['wave', 'happy'], ['point', 'set'],
  ['chin', 'think'], ['shrug', 'doubt'], ['shock', 'shock'],
  ['hips', 'wry'], ['pointUp', 'happy'], ['hold', undefined],
];
const FACE_SHEET = [undefined, 'wry', 'happy', 'shock', 'think', 'doubt', 'laugh', 'set', 'sad'];

export const HostSheet: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: PAPER}}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        {f === 3 ? (
          <g>
            <rect width={1080} height={1920} fill="#2f7f95" />
            <Axolotl x={700} y={420} s={1.25} phase={0.1} />
            <Axolotl x={700} y={880} s={1.0} phase={0.45} swim={1} expr="alert" />
            <Axolotl x={420} y={1300} s={0.9} phase={0.7} variant="leucistic" flip />
            <Axolotl x={420} y={1680} s={0.8} phase={0.2} gills={0.3} fin={0.3} />
            <Axolotl x={900} y={1680} s={0.8} phase={0.2} gills={0} fin={0} swim={0.1} />
          </g>
        ) : f === 2 ? (
          <g>
            <Host x={300} y={1350} s={1.0} pose={P('hips')} face={F('wry')} blink={false} />
            <Host x={770} y={1350} s={1.12} pose={P('chin')} face={F('think')} blink={false} look={SCHOLAR} />
            <Host x={300} y={1820} s={0.5} pose={P('point')} face={F('set')} blink={false} look={SCHOLAR} />
            <Host x={560} y={1820} s={0.5} pose={P('shock')} face={F('shock')} blink={false} look={SCHOLAR} />
            <Host x={820} y={1820} s={0.5} pose={P('shrug')} face={F('doubt')} blink={false} look={SCHOLAR} />
          </g>
        ) : f === 0
          ? POSE_SHEET.map(([pose, face], i) => (
              <g key={i}>
                <Host x={190 + (i % 3) * 350} y={620 + Math.floor(i / 3) * 620} s={0.56} pose={P(pose)} face={F(face)} blink={false} />
                <text x={190 + (i % 3) * 350} y={680 + Math.floor(i / 3) * 620} textAnchor="middle" fontFamily="sans-serif" fontSize={26} fill={INK} opacity={0.6}>{pose ?? 'stand'}</text>
              </g>
            ))
          : FACE_SHEET.map((face, i) => (
              <g key={i}>
                <svg x={20 + (i % 3) * 350} y={70 + Math.floor(i / 3) * 600} width={340} height={520} viewBox="-270 -800 540 560">
                  <Host x={0} y={0} s={1} face={F(face)} blink={false} shadow={false} />
                </svg>
                <text x={190 + (i % 3) * 350} y={640 + Math.floor(i / 3) * 600} textAnchor="middle" fontFamily="sans-serif" fontSize={26} fill={INK} opacity={0.6}>{face ?? 'neutral'}</text>
              </g>
            ))}
      </svg>
    </AbsoluteFill>
  );
};
