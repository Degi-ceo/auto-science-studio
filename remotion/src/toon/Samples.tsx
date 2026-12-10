import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Graded, INK, Inked, Vignette} from './ink';
import {Naturalist, NExpr} from './Naturalist';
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
    <Graded>
      <StudyNight />
      <Naturalist x={500} y={1760} s={1.12} expr="skeptic" arms="hold" look={[6, 4]} rim="#ffc27a">
        <Jar x={0} y={-370} s={0.62} />
      </Naturalist>
      <Vignette strength={0.65} />
    </Graded>
  </svg>
);

const Sample1 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <Graded saturation={0.8}>
      <Underwater />
      <ToonAxolotl x={640} y={1000} s={1.35} tailWag={-6} />
      <Vignette strength={0.55} />
    </Graded>
  </svg>
);

const Sample2 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <Graded>
      <ParisDusk />
      <Naturalist x={430} y={1820} s={1.08} expr="grin" arms="point" look={[10, -6]} rim="#ffd27a" />
      <Vignette strength={0.6} />
    </Graded>
  </svg>
);

const Sample3 = () => {
  const ex: NExpr[] = ['neutral', 'skeptic', 'shock', 'think'];
  return (
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      <Graded>
        <rect width={1080} height={1920} fill="#e6dccb" />
        {ex.map((e, i) => (
          <Naturalist key={e} x={290 + (i % 2) * 500} y={1560 + Math.floor(i / 2) * 640} s={1.25} expr={e} headOnly
            look={e === 'think' ? [10, -8] : e === 'skeptic' ? [-6, 0] : [0, 0]} />
        ))}
        <text x={540} y={150} textAnchor="middle" fontFamily="sans-serif" fontWeight={900} fontSize={60} fill={INK}>expressions</text>
        <ToonAxolotl x={700} y={1720} s={0.55} variant="leucistic" />
        <text x={200} y={1730} textAnchor="middle" fontFamily="sans-serif" fontWeight={700} fontSize={36} fill={INK}>leucistic variant →</text>
      </Graded>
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
