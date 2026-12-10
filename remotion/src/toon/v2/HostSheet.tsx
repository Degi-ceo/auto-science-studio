import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {INK, PAPER} from './style';
import {Face, FACES, Host, NEUTRAL, Pose, POSES, STAND} from './Host';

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
        {f === 0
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
