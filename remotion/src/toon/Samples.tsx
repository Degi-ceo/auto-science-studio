import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Img, staticFile} from 'remotion';
import {Glow, INK, Inked, Soft, Vignette} from './ink';
import {Dumeril} from './Dumeril';
import {Mascot, Expr} from './Mascot';
import {ToonAxolotl} from './ToonAxolotl';
import {LabLayers, ParisDusk, StudyNight, Underwater} from './backgrounds';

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
    <Mascot x={500} y={1640} s={1.45} expr="smug" arms="hold" look={[8, 4]} rim="#ffc27a">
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
    <Mascot x={560} y={1700} s={1.3} expr="think" arms="point" look={[14, -8]} rim="#ffd27a" tilt={-2} />
    <Vignette strength={0.55} />
  </svg>
);

const Sample3 = () => {
  const ex: Expr[] = ['happy', 'shock', 'think', 'smug'];
  return (
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      <rect width={1080} height={1920} fill="#2a2440" />
      <Glow cx={540} cy={900} r={900} color="#6a5a9a" opacity={0.6} />
      {ex.map((e, i) => (
        <Mascot key={e} x={290 + (i % 2) * 500} y={880 + Math.floor(i / 2) * 820} s={0.95} expr={e}
          arms={e === 'think' ? 'chin' : e === 'smug' ? 'point' : 'down'} look={e === 'think' ? [12, -10] : [0, 0]} />
      ))}
    </svg>
  );
};

// ---- Approach 1: mascot host lives the story (long legs, comic pop text) ----
const Pop: React.FC<{x: number; y: number; text: string; size: number; rot?: number; color?: string}> = ({x, y, text, size, rot = -6, color = '#ffd23a'}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`} fontFamily="Impact, 'Arial Black', sans-serif" fontWeight={900} fontSize={size} textAnchor="middle">
    <text stroke={INK} strokeWidth={size * 0.22} strokeLinejoin="round" fill={INK} dy={size * 0.06} dx={size * 0.05}>{text}</text>
    <text stroke={INK} strokeWidth={size * 0.16} strokeLinejoin="round" fill={color} paintOrder="stroke">{text}</text>
  </g>
);

const A1 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <ParisDusk />
    {[[700, 1520], [860, 1520], [780, 1380]].map(([cx, cy], i) => (
      <Inked key={i} shape={(p) => <rect x={cx - 76} y={cy - 130} width={152} height={130} rx={6} {...(p as any)} />} fill="#9a6a40">
        <rect x={cx - 76} y={cy - 130} width={152} height={130} fill="none" stroke="#6a4424" strokeWidth={10} />
        <path d={`M ${cx - 76} ${cy - 130} L ${cx + 76} ${cy}`} stroke="#6a4424" strokeWidth={10} />
        <text x={cx} y={cy - 50} textAnchor="middle" fontFamily="Impact, sans-serif" fontSize={34} fill="#2a1a10" opacity={0.8}>MEXICO</text>
      </Inked>
    ))}
    <Mascot x={360} y={1760} s={1.12} expr="shock" arms="hold" look={[6, 14]} rim="#ffd27a" stride={0.35} tilt={-3}>
      <Jar x={0} y={10} s={0.5} />
    </Mascot>
    <Pop x={540} y={360} text="34 AXOLOTLS" size={120} />
    <Pop x={560} y={470} text="PARIS, 1864" size={70} rot={-4} color="#fff" />
    <Vignette strength={0.55} />
  </svg>
);

const A1b = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <StudyNight />
    <Mascot x={540} y={1800} s={1.15} expr="think" arms="chin" look={[-10, -10]} rim="#ffc27a" legs={230} />
    <Vignette strength={0.6} />
  </svg>
);

// ---- Approach 2: real people as characters, layered 2.5D lab, no mascot ----
const A2 = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
    <g transform="translate(-40 0) scale(1.04)"><LabLayers layer="back" /></g>
    <LabLayers layer="mid">
      <g transform="translate(300 1250) scale(0.42)"><ToonAxolotl x={0} y={0} tailWag={-5} /></g>
      <g transform="translate(520 1300) scale(0.34)"><ToonAxolotl x={0} y={0} flip tailWag={6} /></g>
    </LabLayers>
    <Dumeril x={830} y={1700} s={1.02} expr="doubt" look={[-14, 8]} handTo={[-210, -560]} />
    <g transform="translate(40 40)"><LabLayers layer="front" /></g>
    <Pop x={540} y={300} text="LARVAE?" size={110} color="#fff" rot={-3} />
    <Vignette strength={0.65} />
  </svg>
);

// ---- Approach 3: real sources + mascot commenting on top ----
const A3 = () => (
  <AbsoluteFill>
    <Img src={staticFile('assets/b03.jpg')} style={{position: 'absolute', width: 1080, height: 1920, objectFit: 'cover', objectPosition: '50% 30%', filter: 'sepia(0.25) contrast(1.05)'}} />
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute'}}>
      <rect width={1080} height={1920} fill="#000" opacity={0.12} />
      <path d="M 500 260 C 560 220 690 230 720 320 C 750 420 690 500 600 505 C 500 510 455 430 470 340 C 478 300 500 280 530 262" fill="none" stroke="#e8432e" strokeWidth={16} strokeLinecap="round" />
      <Pop x={540} y={190} text="AUGUSTE DUMÉRIL" size={78} color="#fff" rot={-2} />
      <g transform="translate(820 2060) rotate(8) scale(-1 1)">
        <Mascot x={0} y={0} s={1.25} expr="smug" arms="point" look={[14, -14]} legs={230} />
      </g>
      <text x={40} y={1880} fontFamily="sans-serif" fontSize={26} fill="#fff" opacity={0.85}>Source: Wikimedia Commons (full credit in description)</text>
    </svg>
  </AbsoluteFill>
);

const A3b = () => (
  <AbsoluteFill style={{background: '#1a1714'}}>
    <Img src={staticFile('assets/b07.jpg')} style={{position: 'absolute', width: 1080, height: 1920, objectFit: 'cover', filter: 'blur(28px) brightness(0.45)'}} />
    <Img src={staticFile('assets/b07.jpg')} style={{position: 'absolute', left: -628, top: 300, width: 1728, height: 974, boxShadow: '0 20px 60px rgba(0,0,0,0.6)'}} />
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute'}}>
      <path d="M 616 884 m -110 0 a 110 95 0 1 0 220 0 a 110 95 0 1 0 -220 0" fill="none" stroke="#e8432e" strokeWidth={14} strokeLinecap="round" />
      <Pop x={400} y={560} text="GILLS!" size={110} rot={-8} />
      <g transform="translate(800 1900) scale(-1 1)"><Mascot x={0} y={0} s={1.05} expr="shock" arms="point" look={[16, -18]} legs={230} tilt={4} /></g>
    </svg>
  </AbsoluteFill>
);

const SAMPLES = [Sample0, Sample1, Sample2, Sample3, A1, A1b, A2, A3, A3b];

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
