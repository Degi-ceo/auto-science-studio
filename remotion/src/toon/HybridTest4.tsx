import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {useFonts} from '../fonts';
import {INK, Vignette} from './ink';
import {HostSprite, Mouth} from './HostSprite';
import {Dumeril} from './Dumeril';
import {ToonAxolotl} from './ToonAxolotl';
import {LabLayers, StudyNight, Underwater} from './backgrounds';

// Hybrid motion test (pilot block 3): real sources for facts, animated scenes for the
// narrated actions, the host for asides to camera. Silent, timing estimated.
// Shot rule: SOURCE = who/what is real, STORY = "he did X", HOST = question/joke/opinion.

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.33, 0, 0.2, 1);
const POP_FONT = '"Inter Tight", Inter, sans-serif';

const usePop = (start: number, damping = 11) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: f - start, fps, config: {damping, stiffness: 180, mass: 0.7}});
};

const Pop: React.FC<{x: number; y: number; text: string; size: number; at: number; rot?: number; color?: string}> = ({
  x, y, text, size, at, rot = -5, color = '#ffd23a',
}) => {
  const p = usePop(at);
  if (useCurrentFrame() < at) return null;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${p})`} fontFamily={POP_FONT} fontWeight={900} fontSize={size} textAnchor="middle">
      <text stroke={INK} strokeWidth={size * 0.24} strokeLinejoin="round" fill={INK} dx={size * 0.05} dy={size * 0.07}>{text}</text>
      <text stroke={INK} strokeWidth={size * 0.16} strokeLinejoin="round" fill={color} paintOrder="stroke">{text}</text>
    </g>
  );
};

// Hand-drawn circle that draws itself on.
const DrawCircle: React.FC<{d: string; at: number; dur?: number}> = ({d, at, dur = 14}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [at, at + dur], [1, 0], {...clamp, easing: ease});
  return <path d={d} pathLength={1} strokeDasharray={1} strokeDashoffset={t} fill="none" stroke="#e8432e" strokeWidth={15} strokeLinecap="round" />;
};

const Caption: React.FC<{text: string}> = ({text}) => {
  const p = usePop(0, 13);
  return (
    <div style={{position: 'absolute', top: 1330, width: '100%', textAlign: 'center', transform: `scale(${0.85 + 0.15 * p})`}}>
      <span style={{fontFamily: POP_FONT, fontWeight: 900, fontSize: 84, color: '#fff', WebkitTextStroke: `14px ${INK}`, paintOrder: 'stroke', letterSpacing: -1}}>
        {text}
      </span>
    </div>
  );
};

const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute', inset: 0, ...style}}>{children}</svg>
);

// ---------- shots ----------

// SOURCE: the real man.
const S1Portrait: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, 60], [1.0, 1.22], {...clamp, easing: ease});
  return (
    <AbsoluteFill style={{background: '#1a1612'}}>
      <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: '56% 20%'}}>
        <Img src={staticFile('assets/b03.jpg')} style={{width: 1080, height: 1920, objectFit: 'cover', objectPosition: '50% 30%', filter: 'sepia(0.2) contrast(1.05)'}} />
        <Svg>
          <DrawCircle at={8} d="M 500 220 C 560 180 690 190 720 280 C 750 380 690 460 600 465 C 500 470 455 390 470 300 C 478 260 500 240 530 222" />
        </Svg>
      </AbsoluteFill>
      <Svg>
        <Pop x={540} y={1130} text="AUGUSTE DUMÉRIL" size={82} at={4} rot={-2} color="#fff" />
        <Pop x={540} y={1220} text="zoologist, Paris" size={50} at={10} rot={-2} />
      </Svg>
      <div style={{position: 'absolute', bottom: 40, left: 40, fontFamily: 'Inter', fontWeight: 500, fontSize: 24, color: '#fff', opacity: 0.8}}>
        Photo: Wikimedia Commons (full credit in description)
      </div>
    </AbsoluteFill>
  );
};

// STORY: he walks up to the tank and studies the animals (2.5D layers).
const S2Lab: React.FC = () => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, 54], [0, 1], {...clamp, easing: ease});
  const lean = interpolate(f, [14, 40], [0, -7], {...clamp, easing: ease});
  const hand: [number, number] = [interpolate(f, [12, 38], [-120, -250], {...clamp, easing: ease}), interpolate(f, [12, 38], [-500, -600], {...clamp, easing: ease})];
  const walk = interpolate(f, [0, 18], [180, 0], {...clamp, easing: ease});
  const bob = f < 18 ? Math.abs(Math.sin(f / 3)) * -10 : 0;
  const stride = f < 18 ? Math.sin(f / 3) : 0;
  const blinkD = f >= 44 && f <= 46;
  return (
    <AbsoluteFill style={{background: '#2a1f1a', overflow: 'hidden'}}>
      <Svg>
        <g transform={`translate(${-30 * t} 0) scale(${1.04 + 0.03 * t})`}><LabLayers layer="back" /></g>
        <g transform={`translate(${-60 * t} 0)`}>
          <LabLayers layer="mid">
            <g transform={`translate(${300 + Math.sin(f / 10) * 24} 1250) scale(0.42)`}><ToonAxolotl x={0} y={0} tailWag={Math.sin(f / 4) * 10} /></g>
            <g transform={`translate(${520 - Math.sin(f / 13) * 18} 1300) scale(0.34)`}><ToonAxolotl x={0} y={0} flip tailWag={Math.sin(f / 5) * 10} /></g>
          </LabLayers>
          <g transform={`translate(${830 + walk} ${1700 + bob}) rotate(${lean})`}>
            <Dumeril x={0} y={0} s={1.02} expr="focus" look={blinkD ? [-14, 16] : [-14, 10]} handTo={hand} stride={stride} />
          </g>
        </g>
        <g transform={`translate(${40 - 150 * t} 40)`}><LabLayers layer="front" /></g>
        <Vignette strength={0.65} />
      </Svg>
    </AbsoluteFill>
  );
};

// STORY close-up: through his magnifier.
const S3Lens: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, 42], [1.15, 1.0], {...clamp, easing: ease});
  const cx = 540 + Math.sin(f / 14) * 16;
  const cy = 960 + Math.cos(f / 17) * 12;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 50%, #3a2a20 0%, #120c09 80%)'}}>
      <Svg>
        <defs>
          <mask id="lensMask">
            <rect width={1080} height={1920} fill="#000" />
            <circle cx={cx} cy={cy} r={500} fill="#fff" />
          </mask>
        </defs>
        <g mask="url(#lensMask)">
          <g transform={`translate(540 960) scale(${z * 1.16}) translate(-540 -820)`}>
            <Underwater />
            <g transform={`rotate(${Math.sin(f / 9) * 3} 600 820)`}>
              <ToonAxolotl x={720} y={860} s={2.1} tailWag={Math.sin(f / 5) * 8} />
            </g>
          </g>
        </g>
        <circle cx={cx} cy={cy} r={510} fill="none" stroke="#c9a24a" strokeWidth={34} />
        <circle cx={cx} cy={cy} r={528} fill="none" stroke={INK} strokeWidth={8} />
        <circle cx={cx} cy={cy} r={492} fill="none" stroke={INK} strokeWidth={8} />
        <path d={`M ${cx - 300} ${cy - 320} Q ${cx - 200} ${cy - 410} ${cx - 50} ${cy - 440}`} stroke="#fff" strokeWidth={18} fill="none" strokeLinecap="round" opacity={0.55} />
        <Pop x={540} y={250} text="FEATHERY GILLS" size={92} at={6} rot={-3} />
      </Svg>
    </AbsoluteFill>
  );
};

// SOURCE: the textbook plate (Erpétologie générale).
const S4Plate: React.FC = () => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, 54], [-900, -1037], {...clamp, easing: ease});
  return (
    <AbsoluteFill style={{background: '#efe6d2'}}>
      <Img src={staticFile('assets/b03s3.jpg')} style={{position: 'absolute', left: x, top: 560, height: 700, width: 2160, mixBlendMode: 'multiply'}} />
      <Svg>
        <g transform={`translate(${x + 1037} 0)`}>
          <DrawCircle at={10} d="M 430 760 C 500 690 640 700 670 790 C 700 890 620 960 520 955 C 420 950 380 860 410 800" />
        </g>
        <Pop x={540} y={330} text="THE TEXTBOOK" size={96} at={4} rot={-3} color="#fff" />
        <Pop x={540} y={430} text="SAID: LARVA" size={70} at={14} rot={-3} />
      </Svg>
      <div style={{position: 'absolute', bottom: 40, left: 40, fontFamily: 'Inter', fontWeight: 500, fontSize: 24, color: INK, opacity: 0.7}}>
        Plate: Erpétologie générale (Wikimedia Commons)
      </div>
    </AbsoluteFill>
  );
};

// STORY: the verdict, stamped into the book.
const S5Stamp: React.FC = () => {
  const f = useCurrentFrame();
  const hit = 10;
  const p = usePop(hit, 9);
  const stampScale = f < hit ? 2.6 : 2.6 - 1.6 * p;
  const pop = usePop(hit + 6, 10);
  const shake = f >= hit && f < hit + 8 ? Math.sin(f * 3) * (hit + 8 - f) * 2.2 : 0;
  return (
    <AbsoluteFill style={{background: '#3a2a20'}}>
      <Svg>
        <g transform={`translate(${shake} ${-shake * 0.6})`}>
          {/* open book */}
          <path d="M 80 600 Q 300 540 540 610 Q 780 540 1000 600 L 1000 1360 Q 780 1300 540 1370 Q 300 1300 80 1360 Z" fill="#f2e8cf" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
          <path d="M 540 610 L 540 1370" stroke={INK} strokeWidth={8} />
          <path d="M 540 610 Q 600 990 540 1370" fill="none" stroke="#c9b48a" strokeWidth={24} opacity={0.5} />
          {[700, 760, 820, 880, 1180, 1240].map((ly) => (
            <path key={ly} d={`M 140 ${ly} Q 320 ${ly - 20} 480 ${ly}`} stroke="#9a8a6a" strokeWidth={6} fill="none" />
          ))}
          {/* tadpole sketch on the right page */}
          <g transform="translate(770 900)" stroke="#5a4a3a" strokeWidth={7} fill="none" strokeLinecap="round">
            <ellipse cx={0} cy={0} rx={70} ry={50} />
            <path d="M -70 0 Q -140 -40 -200 10 Q -250 50 -300 0" />
          </g>
          {f >= hit - 1 && (
            <g transform={`translate(540 1010) rotate(-10) scale(${stampScale})`} opacity={interpolate(f, [hit - 1, hit + 2], [0, 0.92], clamp)}>
              <rect x={-250} y={-90} width={500} height={180} rx={18} fill="none" stroke="#c8352a" strokeWidth={18} />
              <text textAnchor="middle" y={48} fontFamily={POP_FONT} fontWeight={900} fontSize={140} fill="#c8352a" letterSpacing={8}>LARVA</text>
            </g>
          )}
        </g>
        <Vignette strength={0.7} />
      </Svg>
      {f >= hit + 6 && <HostSprite pose="gasp" x={870} bottom={2700 - 700 * pop} h={680} rot={-7} breathe={Math.sin(f / 6)} />}
    </AbsoluteFill>
  );
};

// HOST: the aside to camera.
const Tadpole: React.FC<{x: number; y: number; s: number; ph: number}> = ({x, y, s, ph}) => {
  const f = useCurrentFrame();
  const w = Math.sin(f / 3 + ph) * 18;
  return (
    <g transform={`translate(${x} ${y + Math.sin(f / 8 + ph) * 14}) scale(${s})`}>
      <path d={`M -40 0 Q -90 ${w} -140 ${-w * 0.5}`} stroke={INK} strokeWidth={22} fill="none" strokeLinecap="round" />
      <path d={`M -40 0 Q -90 ${w} -140 ${-w * 0.5}`} stroke="#4a4a3a" strokeWidth={10} fill="none" strokeLinecap="round" />
      <ellipse cx={0} cy={0} rx={52} ry={40} fill="#4a4a3a" stroke={INK} strokeWidth={9} />
      <circle cx={22} cy={-10} r={9} fill="#fff" />
      <circle cx={24} cy={-10} r={4} fill={INK} />
    </g>
  );
};

const TALK: Mouth[] = [0, 2, 1, 3, 2, 0, 1, 2, 3, 1, 0, 2, 1, 0];
const S6Host: React.FC<{punch?: boolean}> = ({punch = false}) => {
  const f = useCurrentFrame();
  const enter = usePop(0, 12);
  const land = punch ? 1 : 1 - Math.max(0, Math.sin(Math.min(1, Math.max(0, f - 6) / 9) * Math.PI)) * 0.05;
  const z = punch ? interpolate(f, [0, 6], [1.0, 1.08], {...clamp, easing: ease}) : interpolate(f, [0, 60], [1.0, 1.05], clamp);
  const blink = f >= 34 && f <= 36;
  const mouth: Mouth = !punch && f > 8 && f < 50 ? TALK[Math.floor((f - 8) / 3) % TALK.length] : 0;
  const breathe = Math.sin(f / 8);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#0b0f19'}}>
      <AbsoluteFill style={{transform: `scale(${z * 1.06}) translateX(${punch ? 0 : -f * 0.25}px)`, transformOrigin: '50% 40%'}}>
        <Img src={staticFile('assets/bg/study.jpg')} style={{width: 1080, height: 1920, filter: `brightness(${punch ? 0.38 : 0.62}) saturate(1.05) blur(${punch ? 7 : 3}px)`}} />
      </AbsoluteFill>
      {!punch && (
        <Svg>
          <Tadpole x={170} y={470} s={1.0} ph={0} />
          <Tadpole x={930} y={440} s={0.9} ph={2} />
        </Svg>
      )}
      {punch ? (
        <HostSprite pose="smug" x={540} bottom={2420} h={1900} breathe={breathe} rot={interpolate(f, [0, 8], [-3, 0], {...clamp, easing: ease})} />
      ) : (
        <HostSprite pose="present" x={520} bottom={1960 + 1500 * (1 - enter)} h={1420} mouth={mouth} blink={blink} breathe={breathe} squash={land} />
      )}
      <Svg>
        {!punch && <Pop x={540} y={300} text="THINK TADPOLES" size={100} at={8} rot={-4} />}
        <Vignette strength={0.6} />
      </Svg>
      {punch && <Svg><Pop x={540} y={330} text="…RIGHT?" size={120} at={4} rot={-3} color="#fff" /></Svg>}
    </AbsoluteFill>
  );
};

// Quick white flash on hard cuts between modes.
const Flash: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#fff', opacity: interpolate(f, [0, 4], [0.7, 0], clamp)}} />;
};

const SHOTS: {from: number; dur: number; C: React.FC; cap: string; flash?: boolean}[] = [
  {from: 0, dur: 54, C: S1Portrait, cap: 'Six went to Auguste Duméril.'},
  {from: 54, dur: 54, C: S2Lab, cap: 'He looked at those', flash: true},
  {from: 108, dur: 42, C: S3Lens, cap: ''},
  {from: 150, dur: 54, C: S4Plate, cap: 'and agreed with the textbooks.', flash: true},
  {from: 204, dur: 42, C: S5Stamp, cap: 'Larvae.'},
  {from: 246, dur: 66, C: () => <S6Host />, cap: 'Think tadpoles.', flash: true},
  {from: 312, dur: 48, C: () => <S6Host punch />, cap: ''},
];

export const HYBRID3_FRAMES = 360;

export const HybridTest4: React.FC = () => {
  useFonts();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {SHOTS.map(({from, dur, C, cap, flash}, i) => (
        <Sequence key={i} from={from} durationInFrames={dur}>
          <C />
          {cap && <Caption text={cap} />}
          {flash && <Flash />}
        </Sequence>
      ))}
      <div style={{position: 'absolute', top: 70, left: 40, fontFamily: 'Inter', fontWeight: 800, fontSize: 26, color: '#fff', opacity: 0.6}}>DRAFT · silent · timing estimated</div>
    </AbsoluteFill>
  );
};
