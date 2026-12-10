import React from 'react';
import {interpolate, Sequence, useCurrentFrame} from 'remotion';
import type {AnimatedSceneProps} from './EpisodeAnimated';
import {
  Axo, Book, Bottle, Bubble, Burst, Calendar, Cloud, Egg, Ground, Label, P, Paris, Pop, Scissors, Ship, Shot,
  Sparkles, SpeedLines, Stick, Sun, Tank, Waves, clamp, usePop,
} from './kit';

// "The baby that had babies" as a 2D story animation. Every cut sits on a word of the narration.
type A = (phrase: string, frac?: number) => number;

// Shots one after another; cuts are block-relative frames where each shot starts (first is 0).
const Cuts: React.FC<{frames: number; cuts: number[]; shots: ((n: number, a: A) => React.ReactNode)[]; at: A}> = ({frames, cuts, shots, at}) => {
  const fixed: number[] = [];
  cuts.forEach((c, i) => fixed.push(i === 0 ? 0 : Math.max(c, fixed[i - 1] + 8)));
  return (
    <>
      {shots.map((render, i) => {
        const from = fixed[i];
        const to = Math.min(fixed[i + 1] ?? frames, frames);
        if (to <= from) return null;
        const a: A = (p, frac) => at(p, frac) - from;
        return (
          <Sequence key={i} from={from} durationInFrames={to - from}>
            {render(to - from, a)}
          </Sequence>
        );
      })}
    </>
  );
};

const useF = () => useCurrentFrame();

// ---------------------------------------------------------------- 1: Can a baby have babies?
const B1a: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const kids = usePop(a('babies', 0.5));
  return (
    <Shot bg={P.sky} frames={n} zoom={[1.05, 1.15]} shakes={[a('babies', 0.5)]}>
      <Cloud x={220} y={330} />
      <Cloud x={860} y={250} s={0.8} />
      <Waves y={1040} color={P.water} t={f / 40} />
      <Axo x={540} y={820 + Math.sin(f / 8) * 10} s={2.1} wag={f / 5} blink={f % 70 < 4} mouth={kids > 0.5 ? 'o' : 'smile'} />
      {[[260, 1080], [540, 1130], [820, 1080]].map(([x, y], i) => (
        <g key={i} transform={`translate(${x} ${y}) scale(${kids}) translate(${-x} ${-y})`}>
          <Axo x={x} y={y} s={0.55} wag={f / 3 + i} flip={i === 0} />
        </g>
      ))}
      <Pop x={540} y={430} at={a('babies', 0.5)} size={170} color={P.red}>?!</Pop>
    </Shot>
  );
};
const B1b: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  return (
    <Shot bg="#FFD7A8" frames={n} zoom={[1.0, 1.1]} pan={[30, -30]}>
      <Sun x={820} y={420} r={90} spin={f} />
      <Cloud x={250} y={360} />
      <Paris y={1110} />
      <Waves y={1180} color={P.sea} t={f / 50} />
      <Pop x={540} y={720} at={a('1865', 0.4)} size={150} color={P.white} rot={-6}>PARIS 1865</Pop>
    </Shot>
  );
};
const S1: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('Paris', 0.45)]} shots={[(n, a) => <B1a n={n} a={a} />, (n, a) => <B1b n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 2: 34 axolotls, Mexico to Paris, the zoo
const B2a: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const flip = interpolate(f, [4, Math.min(n, 22)], [0, 1], clamp);
  return (
    <Shot bg={P.paper} frames={n} zoom={[1.1, 1.0]}>
      <Calendar x={540} y={760} label={flip < 0.5 ? '1865' : '1864'} flip={flip} />
      <Label x={540} y={1060} size={70}>a year earlier…</Label>
    </Shot>
  );
};
const B2b: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg={P.sky} frames={n} zoom={[1.0, 1.06]}>
      <Cloud x={200} y={300} />
      <Ship x={interpolate(f, [0, n], [380, 700])} y={950} s={1.2} rock={Math.sin(f / 6) * 4} />
      <Waves y={1040} t={f / 25} />
      <SpeedLines t={(f % 30) / 30} color={P.white} />
      <Pop x={540} y={520} at={0} size={260} color={P.yellow}>34</Pop>
      <Label x={540} y={640} size={64}>live axolotls</Label>
    </Shot>
  );
};
const B2c: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const t = interpolate(f, [0, n], [0, 1], clamp);
  const pt = (u: number) => ({x: 200 + 680 * u, y: 900 - Math.sin(u * Math.PI) * 380});
  const s = pt(t);
  return (
    <Shot bg="#CFE8F7" frames={n} zoom={[1.0, 1.05]}>
      <path d="M 200 900 Q 540 140 880 900" fill="none" stroke={P.line} strokeWidth={8} strokeDasharray="22 18" />
      <circle cx={200} cy={900} r={26} fill={P.red} stroke={P.line} strokeWidth={6} />
      <circle cx={880} cy={900} r={26} fill={P.red} stroke={P.line} strokeWidth={6} />
      <Label x={200} y={990} size={58}>Mexico City</Label>
      <Label x={880} y={990} size={58}>Paris</Label>
      <g transform={`translate(${s.x} ${s.y}) scale(0.35) translate(0 60)`}>
        <Ship x={0} y={0} rock={Math.sin(f / 5) * 6} />
      </g>
    </Shot>
  );
};
const B2d: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  return (
    <Shot bg={P.sky} frames={n} zoom={[1.08, 1.0]}>
      <Ground y={1000} color={P.grass} />
      <rect x={140} y={360} width={800} height={110} rx={20} fill={P.red} stroke={P.line} strokeWidth={7} />
      <text x={540} y={440} textAnchor="middle" fontFamily="Inter Tight" fontWeight={900} fontSize={70} fill={P.white}>MÉNAGERIE</text>
      <rect x={160} y={470} width={30} height={540} fill={P.wood} stroke={P.line} strokeWidth={7} />
      <rect x={890} y={470} width={30} height={540} fill={P.wood} stroke={P.line} strokeWidth={7} />
      <Tank x={360} y={700} w={360} h={260}>
        <Axo x={540} y={870} s={0.6} wag={f / 5} />
      </Tank>
      <Stick x={260} y={1180} s={0.9} armR={70} face="grin" />
      <Stick x={830} y={1180} s={0.9} armL={60} face="o" flip />
      <Pop x={540} y={620} at={a('zoo', 0.3)} size={90} color={P.yellow}>FOR THE ZOO</Pop>
    </Shot>
  );
};
const B2e: React.FC<{n: number; a: A}> = ({n, a}) => (
  <Shot bg={P.paper} frames={n} zoom={[1.0, 1.08]}>
    <Stick x={540} y={1150} s={1.3} armL={120} armR={120} face="flat" />
    <g transform="translate(540 560)">
      <circle r={130} fill={P.white} stroke={P.line} strokeWidth={7} />
      <text y={45} textAnchor="middle" fontSize={130}>🔬</text>
      <line x1={-110} y1={-110} x2={110} y2={110} stroke={P.red} strokeWidth={22} strokeLinecap="round" />
    </g>
    <Pop x={540} y={360} at={a('science', 0.5)} size={84} color={P.white}>NO SCIENCE PLANNED</Pop>
  </Shot>
);
const S2: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at}
    cuts={[0, at('34', 0.2), at('Mexico', 0.45), at('zoo', 0.6), at('Nobody', 0.75)]}
    shots={[(n, a) => <B2a n={n} a={a} />, (n, a) => <B2b n={n} a={a} />, (n, a) => <B2c n={n} a={a} />, (n, a) => <B2d n={n} a={a} />, (n, a) => <B2e n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 3: Duméril, feathery gills, larvae
const B3a: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const walkIn = interpolate(f, [0, 24], [-200, 330], clamp);
  return (
    <Shot bg="#E9DCC6" frames={n} zoom={[1.0, 1.06]}>
      <Ground y={1120} color="#CBB08A" />
      <Tank x={560} y={700} w={420} h={300}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <Axo key={i} x={620 + (i % 3) * 120} y={840 + Math.floor(i / 3) * 90 + Math.sin(f / 7 + i) * 6} s={0.32} wag={f / 4 + i} flip={i % 2 === 0} />
        ))}
      </Tank>
      <Stick x={walkIn} y={1160} s={1.25} hat mustache walk={f < 24 ? f / 3 : undefined} armR={f > 24 ? 80 : 20} />
      <Pop x={540} y={430} at={a('Duméril', 0.2)} size={96} color={P.white}>AUGUSTE DUMÉRIL</Pop>
      <Label x={770} y={660} size={60}>six of them</Label>
    </Shot>
  );
};
const B3b: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg={P.water} frames={n} zoom={[1.0, 1.18]} origin="40% 45%">
      <Axo x={420} y={860} s={3.4} wag={f / 6} blink={f % 60 < 4} />
      <g transform="translate(560 560)">
        <circle r={190} fill="rgba(255,255,255,0.25)" stroke={P.line} strokeWidth={16} />
        <line x1={130} y1={140} x2={300} y2={320} stroke={P.wood} strokeWidth={40} strokeLinecap="round" />
      </g>
      <Sparkles x={560} y={560} t={interpolate(f, [4, 30], [0, 1], clamp)} />
      <Label x={540} y={300} size={80} color={P.gill}>feathery gills</Label>
    </Shot>
  );
};
const B3c: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const open = interpolate(f, [0, 10], [0.2, 1], clamp);
  return (
    <Shot bg={P.paper} frames={n} zoom={[1.0, 1.1]} shakes={[a('Larvae', 0.5)]}>
      <Book x={540} y={620} s={1.4} title="LARVA" open={open} />
      <Stick x={880} y={1220} s={0.9} hat mustache armL={100} face="smile" flip />
      <Pop x={540} y={460} at={a('Larvae', 0.5)} size={140} color={P.red} rot={-8}>LARVAE.</Pop>
    </Shot>
  );
};
const B3d: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg={P.water} frames={n} zoom={[1.06, 1.0]}>
      {[0, 1, 2, 3].map((i) => {
        const x = ((f * (6 + i) + i * 270) % 1300) - 120;
        const y = 620 + i * 140;
        const w = Math.sin(f / 2 + i) * 24;
        return (
          <g key={i} transform={`translate(${x} ${y})`}>
            <path d={`M -40 0 C -110 ${w} -160 ${-w} -210 ${w}`} stroke={P.line} strokeWidth={16} fill="none" strokeLinecap="round" />
            <ellipse rx={56} ry={44} fill="#5B4A3A" stroke={P.line} strokeWidth={6} />
            <circle cx={26} cy={-12} r={8} fill={P.white} />
          </g>
        );
      })}
      <Label x={540} y={420} size={90}>think: tadpoles</Label>
    </Shot>
  );
};
const S3: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('feathery', 0.35), at('textbooks', 0.6), at('tadpoles', 0.85) - 4]}
    shots={[(n, a) => <B3a n={n} a={a} />, (n, a) => <B3b n={n} a={a} />, (n, a) => <B3c n={n} a={a} />, (n, a) => <B3d n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 4: six months later they breed
const B4a: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN'];
  const i = Math.min(months.length - 1, Math.floor(f / 4));
  return (
    <Shot bg={P.paper} frames={n} zoom={[1.0, 1.05]}>
      <Calendar x={540} y={740} label={months[i]} flip={(f % 4) / 4} />
      <Pop x={540} y={420} at={0} size={100} color={P.yellow}>6 MONTHS LATER</Pop>
    </Shot>
  );
};
const B4b: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const hatch = interpolate(f, [4, 20], [0, 1], clamp);
  return (
    <Shot bg={P.water} frames={n} zoom={[1.1, 1.0]} shakes={[2]}>
      <Burst x={540} y={760} r={420 * hatch} color="#FFF3B0" spikes={18} />
      {[[300, 680], [540, 620], [780, 680], [380, 900], [700, 900], [540, 1040]].map(([x, y], i) => (
        <g key={i}>
          <Egg x={x} y={y} r={56} crack={hatch} />
          {hatch > 0.6 && <Axo x={x + 20} y={y - 40 * hatch} s={0.4 * hatch} wag={f / 3 + i} flip={i % 2 === 1} />}
        </g>
      ))}
      <Pop x={540} y={380} at={2} size={130} color={P.pink}>BABIES!</Pop>
    </Shot>
  );
};
const B4c: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg="#FFE0E0" frames={n} zoom={[1.2, 1.35]} origin="50% 35%">
      <Stick x={540} y={1400} s={2.6} hat mustache face="o" armL={150} armR={150} />
      <path d={`M 700 ${520 + (f % 30)} q 16 26 0 40 q -16 -14 0 -40`} fill={P.sky} stroke={P.line} strokeWidth={5} />
      <Bubble x={780} y={360} at={2} w={240} size={110}>!?</Bubble>
    </Shot>
  );
};
const B4d: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const right = usePop(a('adults', 0.6));
  return (
    <Shot bg={P.paper} frames={n} zoom={[1.0, 1.04]}>
      <line x1={540} y1={300} x2={540} y2={1180} stroke={P.line} strokeWidth={8} strokeDasharray="20 16" />
      <g transform="translate(270 740)">
        <ellipse rx={90} ry={70} fill="#5B4A3A" stroke={P.line} strokeWidth={7} />
        <path d={`M -80 0 C -170 ${Math.sin(f / 2) * 30} -210 0 -260 ${Math.sin(f / 2) * 30}`} stroke={P.line} strokeWidth={22} fill="none" strokeLinecap="round" />
        <path d="M -120 -120 L 120 120 M 120 -120 L -120 120" stroke={P.red} strokeWidth={26} strokeLinecap="round" />
      </g>
      <Label x={270} y={980} size={64}>larva: no eggs</Label>
      <g transform={`translate(810 760) scale(${right})`}>
        <ellipse rx={130} ry={90} fill={P.grass} stroke={P.line} strokeWidth={7} />
        <circle cx={-60} cy={-80} r={34} fill={P.grass} stroke={P.line} strokeWidth={7} />
        <circle cx={60} cy={-80} r={34} fill={P.grass} stroke={P.line} strokeWidth={7} />
        <circle cx={-60} cy={-84} r={12} fill={P.line} />
        <circle cx={60} cy={-84} r={12} fill={P.line} />
        {[-80, -30, 20, 70].map((x) => (
          <Egg key={x} x={x} y={150} r={22} />
        ))}
      </g>
      <Label x={810} y={1000} size={64}>adult: eggs ✓</Label>
    </Shot>
  );
};
const S4: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('babies', 0.3) - 6, at('You see', 0.5), at('Larvae', 0.7)]}
    shots={[(n, a) => <B4a n={n} a={a} />, (n, a) => <B4b n={n} a={a} />, (n, a) => <B4c n={n} a={a} />, (n, a) => <B4d n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 5: some of them metamorphose
const B5a: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg={P.skyNight} frames={n} zoom={[1.0, 1.1]}>
      <Tank x={120} y={560} w={840} h={560}>
        {[0, 1, 2, 3].map((i) => (
          <Axo key={i} x={260 + i * 190} y={860 + (i % 2) * 120} s={0.6} wag={f / 4 + i} flip={i % 2 === 1} color={i === 2 ? P.pink : '#D8A1B0'} />
        ))}
      </Tank>
      <path d="M 640 0 L 520 1000 L 880 1000 Z" fill={P.yellow} opacity={0.22} />
      <Label x={540} y={430} size={80} color={P.yellow}>then some of them…</Label>
    </Shot>
  );
};
const B5b: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const g = interpolate(f, [a('shrink', 0.6), n], [1, 0], clamp);
  return (
    <Shot bg={P.water} frames={n} zoom={[1.15, 1.3]} origin="55% 45%">
      <Axo x={460} y={900} s={3} gills={g} wag={f / 6} mouth={g < 0.5 ? 'o' : 'smile'} />
      <path d="M 860 420 Q 760 470 700 560" fill="none" stroke={P.red} strokeWidth={14} strokeLinecap="round" />
      <path d="M 690 520 L 700 565 L 740 545" fill="none" stroke={P.red} strokeWidth={14} strokeLinecap="round" />
      <Label x={830} y={380} size={70} color={P.red}>{g < 0.6 ? 'shrinking!' : 'gills'}</Label>
    </Shot>
  );
};
const B5c: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const x = interpolate(f, [0, n], [260, 700], clamp);
  const up = interpolate(x, [380, 560], [0, 1], clamp);
  return (
    <Shot bg={P.sky} frames={n} zoom={[1.0, 1.08]}>
      <Sun x={880} y={330} spin={f} />
      <path d="M 520 1100 Q 700 820 1100 840 L 1100 1940 L 520 1940 Z" fill={P.grass} stroke={P.line} strokeWidth={7} />
      <Waves y={1080} color={P.water} t={f / 30} />
      <Axo x={x} y={1060 - up * 220} s={1.3} gills={0} adult={up > 0.5} wag={f / 3} mouth="smile" />
      <Pop x={540} y={560} at={8} size={120} color={P.white}>ONTO LAND</Pop>
    </Shot>
  );
};
const S5: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('Watch', 0.35), at('walks', 0.75)]}
    shots={[(n, a) => <B5a n={n} a={a} />, (n, a) => <B5b n={n} a={a} />, (n, a) => <B5c n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 6: cut the gills, they grow back
const B6a: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  return (
    <Shot bg="#E9DCC6" frames={n} zoom={[1.05, 1.15]}>
      <Stick x={540} y={1250} s={1.5} hat mustache armR={150} face="flat" tilt={Math.sin(f / 10) * 3} />
      <Bubble x={680} y={440} at={a('guess', 0.4)} w={420} size={70}>no gills…</Bubble>
      <Pop x={300} y={420} at={2} size={140} color={P.yellow}>?</Pop>
      <Pop x={620} y={300} at={a('choice', 0.6)} size={80} color={P.red}>…no choice!</Pop>
    </Shot>
  );
};
const B6b: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const snip = interpolate(f, [0, 8], [1, 0], clamp);
  const fall = interpolate(f, [6, 26], [0, 1], clamp);
  return (
    <Shot bg={P.water} frames={n} zoom={[1.1, 1.0]} shakes={[7]}>
      <SpeedLines t={(f % 20) / 20} />
      <Axo x={430} y={920} s={2.6} gills={0} mouth="o" wag={f / 4} />
      {fall < 1 && (
        <g transform={`translate(${fall * 60} ${fall * 700}) rotate(${fall * 80} 640 700)`} opacity={1 - fall}>
          <Axo x={430} y={920} s={2.6} gills={1} gillsOnly />
        </g>
      )}
      <Scissors x={760} y={640} s={1.6} open={snip} rot={160} />
      <Pop x={540} y={380} at={6} size={150} color={P.red}>SNIP!</Pop>
    </Shot>
  );
};
const B6c: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg={P.water} frames={n} zoom={[1.0, 1.06]}>
      <Waves y={560} color={P.water} t={f / 40} />
      <Axo x={540} y={920} s={2.2} gills={0} wag={f / 5} mouth="flat" />
      <Pop x={540} y={430} at={2} size={140} color={P.white}>NOPE.</Pop>
      <Label x={540} y={1180} size={64}>still in the water</Label>
    </Shot>
  );
};
const B6d: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  const g = interpolate(f, [0, Math.max(10, n - 6)], [0, 1], clamp);
  return (
    <Shot bg={P.water} frames={n} zoom={[1.0, 1.12]}>
      <Axo x={500} y={900} s={2.6} gills={g} wag={f / 5} mouth="smile" />
      <Sparkles x={640} y={700} t={interpolate(f, [n * 0.4, n], [0, 1], clamp)} r={200} />
      <Pop x={540} y={400} at={4} size={120} color={P.gill}>GROWING BACK</Pop>
    </Shot>
  );
};
const S6: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('cut', 0.4), at("didn't", 0.65), at('grew', 0.85)]}
    shots={[(n, a) => <B6a n={n} a={a} />, (n, a) => <B6b n={n} a={a} />, (n, a) => <B6c n={n} a={a} />, (n, a) => <B6d n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 7: the first paper; famous today
const B7a: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const lines = interpolate(f, [0, n], [0, 6], clamp);
  return (
    <Shot bg="#E9DCC6" frames={n} zoom={[1.0, 1.08]} shakes={[a('first', 0.3)]}>
      <rect x={250} y={420} width={580} height={760} fill={P.white} stroke={P.line} strokeWidth={7} transform="rotate(-3 540 800)" />
      {Array.from({length: Math.floor(lines)}, (_, i) => (
        <line key={i} x1={300} y1={560 + i * 80} x2={760} y2={540 + i * 80} stroke="#9A8F84" strokeWidth={10} strokeLinecap="round" />
      ))}
      <Axo x={540} y={520} s={0.5} />
      <Pop x={540} y={360} at={a('first', 0.3)} size={110} color={P.red} rot={-10}>FIRST PAPER</Pop>
    </Shot>
  );
};
const B7b: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg={P.paper} frames={n} zoom={[1.05, 1.0]}>
      <g transform={`rotate(${f * 4} 540 780)`}>
        <path d="M 540 430 A 350 350 0 1 1 190 780" fill="none" stroke={P.grass} strokeWidth={26} strokeLinecap="round" />
        <path d="M 150 740 L 190 800 L 240 750" fill="none" stroke={P.grass} strokeWidth={26} strokeLinecap="round" />
      </g>
      <Axo x={520} y={800} s={1.6} gills={0.5 + 0.5 * Math.abs(Math.sin(f / 10))} wag={f / 5} />
      <Label x={540} y={330} size={84}>regeneration</Label>
    </Shot>
  );
};
const B7c: React.FC<{n: number; a: A}> = ({n}) => {
  const f = useF();
  return (
    <Shot bg="#2B2140" frames={n} zoom={[1.0, 1.1]}>
      <path d="M 540 0 L 300 1100 L 780 1100 Z" fill={P.yellow} opacity={0.25} />
      <rect x={0} y={1100} width={1080} height={900} fill="#5A3E7A" stroke={P.line} strokeWidth={7} />
      <Axo x={540} y={1020} s={1.8} wag={f / 4} blink={f % 40 < 4} />
      {[[180, 500], [900, 420], [260, 900], [860, 860]].map(([x, y], i) => (
        <Sparkles key={i} x={x} y={y} t={((f + i * 9) % 30) / 30} r={70} n={6} color={P.white} />
      ))}
      <Pop x={540} y={480} at={2} size={130} color={P.yellow}>★ FAMOUS ★</Pop>
    </Shot>
  );
};
const S7: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('regeneration', 0.5), at('Today', 0.7)]}
    shots={[(n, a) => <B7a n={n} a={a} />, (n, a) => <B7b n={n} a={a} />, (n, a) => <B7c n={n} a={a} />]} />
);

// ---------------------------------------------------------------- 8: thyroid hormone; this one can
const B8a: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const pourAt = a('thyroid', 0.4);
  const tilt = interpolate(f, [pourAt - 6, pourAt + 6], [0, -110], clamp);
  const change = interpolate(f, [pourAt + 10, pourAt + 30], [0, 1], clamp);
  return (
    <Shot bg={P.paper} frames={n} zoom={[1.0, 1.08]} shakes={[pourAt + 10]}>
      <Tank x={140} y={760} w={800} h={440}>
        <Axo x={540} y={1020} s={1.2} gills={1 - change} adult={change > 0.5} wag={f / 5} />
      </Tank>
      <Bottle x={820} y={520} s={1.1} tilt={tilt} label="T4" />
      {tilt < -60 && [0, 1, 2].map((i) => (
        <circle key={i} cx={660 - i * 20} cy={640 + ((f * 12 + i * 40) % 160)} r={14} fill="#B7E4C7" stroke={P.line} strokeWidth={4} />
      ))}
      <Sparkles x={540} y={980} t={change} r={260} />
      <Pop x={540} y={380} at={pourAt} size={100} color={P.grass}>THYROID HORMONE</Pop>
    </Shot>
  );
};
const B8b: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  return (
    <Shot bg="#E9DCC6" frames={n} zoom={[1.1, 1.0]}>
      <Stick x={540} y={1250} s={1.6} armL={130} armR={130} face="flat" tilt={Math.sin(f / 6) * 4} />
      <Pop x={300} y={500} at={2} size={130} color={P.yellow} rot={-12}>?</Pop>
      <Pop x={780} y={430} at={a('know', 0.6)} size={150} color={P.yellow} rot={10}>?</Pop>
      <Label x={540} y={330} size={70}>on their own?</Label>
    </Shot>
  );
};
const B8c: React.FC<{n: number; a: A}> = ({n, a}) => {
  const f = useF();
  const kids = usePop(a('one can', 0.8));
  return (
    <Shot bg={P.pink} frames={n} zoom={[1.0, 1.12]}>
      <Burst x={540} y={820} r={520} color="#FFC2D1" spikes={20} />
      <Axo x={540} y={860} s={2} wag={f / 4} blink={f > n - 14 && f < n - 8} />
      {[[250, 1120], [540, 1170], [830, 1120]].map(([x, y], i) => (
        <g key={i} transform={`translate(${x} ${y}) scale(${kids}) translate(${-x} ${-y})`}>
          <Axo x={x} y={y} s={0.55} wag={f / 3 + i} flip={i === 0} />
        </g>
      ))}
      <Pop x={540} y={420} at={a('This one', 0.7)} size={118} color={P.white}>THIS ONE CAN.</Pop>
    </Shot>
  );
};
const S8: React.FC<AnimatedSceneProps> = ({frames, at}) => (
  <Cuts frames={frames} at={at} cuts={[0, at('Why', 0.35), at('So', 0.7)]}
    shots={[(n, a) => <B8a n={n} a={a} />, (n, a) => <B8b n={n} a={a} />, (n, a) => <B8c n={n} a={a} />]} />
);

export const axolotlScenes: Record<number, React.FC<AnimatedSceneProps>> = {1: S1, 2: S2, 3: S3, 4: S4, 5: S5, 6: S6, 7: S7, 8: S8};

