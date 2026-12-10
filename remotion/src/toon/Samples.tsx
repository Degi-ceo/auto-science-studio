import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Glow, INK, Inked, Vignette} from './ink';
import {Mascot, Expr} from './Mascot';
import {ToonAxolotl} from './ToonAxolotl';
import {ParisDusk, StudyNight, Underwater} from './backgrounds';

// Style samples: one still per frame. Not wired into the build; render with
// npx remotion still src/index.ts ToonSamples out.png --frame=N

const Jar: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <Inked shape={(p) => <rect x={-150} y={-260} width={300} height={300} rx={50} {...(p as any)} />} fill="#7fd0e0" lw={10}>
      <rect x={-150} y={-260} width={300} height={70} fill="#bdf0f7" />
      <g transform="translate(10 -110) scale(0.36)">
        <ToonAxolotl x={0} y={0} />
      </g>
      <rect x={-118} y={-230} width={26} height={230} rx={13} fill="#fff" opacity={0.55} />
      <rect x={90} y={-230} width={30} height={260} fill="#2a8aa8" opacity={0.35} />
    </Inked>
    <Inked shape={(p) => <rect x={-120} y={-300} width={240} height={46} rx={12} {...(p as any)} />} fill="#b8b2c8" lw={10} />
  </g>
);

const Sample0 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <StudyNight />
    <Mascot x={500} y={1640} s={1.45} expr="shock" arms="hold" look={[10, 6]} rim="#ffc27a">
      <Jar x={0} y={10} s={0.5} />
    </Mascot>
    <Vignette strength={0.6} />
  </svg>
);

const Sample1 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <Underwater />
    <ToonAxolotl x={640} y={1000} s={1.35} tailWag={-6} />
    <Vignette strength={0.5} />
  </svg>
);

const Sample2 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <ParisDusk />
    <Mascot x={600} y={1700} s={1.3} expr="laugh" arms="wave" rim="#ffd27a" tilt={-3} />
    <Vignette strength={0.55} />
  </svg>
);

const Sample3 = () => {
  const ex: Expr[] = ['happy', 'shock', 'think', 'smug'];
  return (
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      <rect width={1080} height={1920} fill="#efe6d8" />
      <Glow cx={540} cy={900} r={900} color="#fff" opacity={0.6} />
      {ex.map((e, i) => (
        <Mascot key={e} x={290 + (i % 2) * 500} y={880 + Math.floor(i / 2) * 820} s={0.95} expr={e}
          arms={e === 'think' ? 'chin' : e === 'smug' ? 'point' : 'down'} look={e === 'think' ? [12, -10] : [0, 0]} />
      ))}
      <text x={540} y={140} textAnchor="middle" fontFamily="sans-serif" fontWeight={900} fontSize={64} fill={INK}>expression sheet</text>
    </svg>
  );
};

const SAMPLES = [Sample0, Sample1, Sample2, Sample3];

export const ToonSamples: React.FC = () => {
  const f = useCurrentFrame();
  const S = SAMPLES[Math.min(f, SAMPLES.length - 1)];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <S />
    </AbsoluteFill>
  );
};

export const TOON_SAMPLE_COUNT = SAMPLES.length;
