// Figures drawn in code, in the ink-and-wash manner of a 19th-century plate. Each draws inside a
// viewBox of 1000 wide and (aspect * 1000) high; studio/storyboard.py FIGURES holds the same list.
import React from 'react';

export interface Ink {
  ink: string;
  soft: string;
  wash: string; // body wash
  gill: string; // gill wash
}

const Defs: React.FC = () => (
  <defs>
    <filter id="fwash" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.025" numOctaves={3} seed={5} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={14} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="fink" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={1} seed={11} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={2.2} xChannelSelector="R" yChannelSelector="G" />
    </filter>
  </defs>
);

// --- axolotl, side view, head to the right (drawn head-left, mirrored), like the textbook plate -------------------------------------------------------

type Look = {gill: number; fin: number; land: number; stumps: number};
const LOOKS: Record<string, Look> = {
  gilled: {gill: 1, fin: 1, land: 0, stumps: 0},
  small_gills: {gill: 0.45, fin: 0.65, land: 0.35, stumps: 0},
  land: {gill: 0, fin: 0.12, land: 1, stumps: 0},
  cut: {gill: 0, fin: 1, land: 0, stumps: 1},
};

const mix = (a: Look, b: Look, p: number): Look => ({
  gill: a.gill + (b.gill - a.gill) * p,
  fin: a.fin + (b.fin - a.fin) * p,
  land: a.land + (b.land - a.land) * p,
  stumps: a.stumps + (b.stumps - a.stumps) * p,
});

const BODY =
  'M 70 214 C 66 150 130 108 225 108 C 300 108 335 128 405 136 C 520 146 640 158 740 176 ' +
  'C 840 194 925 216 985 236 C 920 254 830 266 740 262 C 640 258 520 266 420 274 ' +
  'C 340 280 300 294 225 296 C 135 298 74 272 70 214 Z';

// gill stalks: base and tip, the side facing us (three fan up and back behind the head)
const STALKS: [number, number, number, number][] = [
  [292, 130, 352, 4],
  [304, 140, 452, 34],
  [316, 152, 520, 104],
];

const Gills: React.FC<{size: number; ink: Ink; drop?: number}> = ({size, ink, drop = 0}) => {
  if (size <= 0.01) return null;
  return (
    <g transform={`translate(${drop * 40} ${drop * 260}) rotate(${drop * 35} 300 140)`} opacity={1 - drop}>
      {STALKS.map(([bx, by, tx, ty], i) => {
        const ex = bx + (tx - bx) * size;
        const ey = by + (ty - by) * size;
        const fringes = Array.from({length: 14}, (_, k) => 0.16 + k * 0.062).filter((t) => t <= 1);
        const len = Math.hypot(ex - bx, ey - by) || 1;
        const nx = -(ey - by) / len;
        const ny = (ex - bx) / len;
        return (
          <g key={i}>
            {fringes.map((t) => {
              const px = bx + (ex - bx) * t;
              const py = by + (ey - by) * t;
              const l = 34 * size * (1 - 0.35 * t);
              return (
                <path
                  key={t}
                  d={`M ${px} ${py} l ${nx * l + 6} ${ny * l - 4} M ${px} ${py} l ${-nx * l + 6} ${-ny * l - 4}`}
                  stroke={ink.gill}
                  strokeWidth={6}
                  strokeLinecap="round"
                />
              );
            })}
            <path d={`M ${bx} ${by} L ${ex} ${ey}`} stroke={ink.ink} strokeWidth={15} strokeLinecap="round" />
            <path d={`M ${bx} ${by} L ${ex} ${ey}`} stroke={ink.gill} strokeWidth={9} strokeLinecap="round" />
          </g>
        );
      })}
    </g>
  );
};

const Leg: React.FC<{d: string; toes: string; ink: Ink; thick: number}> = ({d, toes, ink, thick}) => (
  <g>
    <path d={d} stroke={ink.ink} strokeWidth={30 + 10 * thick} strokeLinecap="round" fill="none" />
    <path d={toes} stroke={ink.ink} strokeWidth={11} strokeLinecap="round" fill="none" />
    <path d={d} stroke={ink.wash} strokeWidth={22 + 10 * thick} strokeLinecap="round" fill="none" />
    <path d={toes} stroke={ink.wash} strokeWidth={5} strokeLinecap="round" fill="none" />
  </g>
);

export const AxolotlSide: React.FC<{from: string; to: string; p: number; ink: Ink}> = ({from, to, p, ink}) => {
  const a = LOOKS[from] ?? LOOKS.gilled;
  const b = LOOKS[to] ?? LOOKS.gilled;
  // cutting: the old gills fall away whole; any other change: they grow or shrink in place
  const cutting = to === 'cut' && from !== 'cut';
  const look = mix(a, b, p);
  const fin = look.fin;
  const dorsal =
    `M 420 136 C 560 ${140 - 46 * fin} 780 ${150 - 40 * fin} 985 ${236 - 8 * fin} ` +
    'C 840 194 640 158 420 136 Z';
  const ventral = `M 600 260 C 720 ${262 + 40 * fin} 880 ${262 + 24 * fin} 985 238 C 900 254 760 264 600 260 Z`;
  return (
    <svg viewBox="0 0 1000 420" width="100%" height="100%" style={{overflow: 'visible'}}>
      <Defs />
      <g transform="translate(1000 0) scale(-1 1)">
      <path d={dorsal} fill={ink.wash} opacity={0.55} filter="url(#fwash)" />
      <path d={ventral} fill={ink.wash} opacity={0.55} filter="url(#fwash)" />
      <path d={dorsal} fill="none" stroke={ink.ink} strokeWidth={3} filter="url(#fink)" opacity={0.8} />
      <path d={ventral} fill="none" stroke={ink.ink} strokeWidth={3} filter="url(#fink)" opacity={0.8} />
      <Leg d="M 640 258 Q 668 300 660 336" toes="M 660 336 l -26 22 M 660 336 l -4 30 M 660 336 l 20 24" ink={ink} thick={look.land} />
      <Leg d="M 335 276 Q 330 320 312 350" toes="M 312 350 l -28 12 M 312 350 l -14 26 M 312 350 l 10 26" ink={ink} thick={look.land} />
      {cutting ? (
        <>
          <Gills size={a.gill} ink={ink} drop={p} />
          <Gills size={0} ink={ink} />
        </>
      ) : (
        <Gills size={look.gill} ink={ink} />
      )}
      <path d={BODY} fill={ink.wash} filter="url(#fwash)" />
      <path d="M 120 200 C 300 190 600 200 900 226" stroke={ink.ink} strokeWidth={26} opacity={0.08 + 0.1 * look.land} fill="none" filter="url(#fwash)" />
      <path d={BODY} fill="none" stroke={ink.ink} strokeWidth={5} strokeLinejoin="round" filter="url(#fink)" />
      {/* costal grooves */}
      {Array.from({length: 8}, (_, i) => 430 + i * 32).map((x) => (
        <path key={x} d={`M ${x} 168 q 6 40 0 80`} stroke={ink.ink} strokeWidth={2.5} opacity={0.45} fill="none" />
      ))}
      {/* stumps where gills were cut */}
      {look.stumps > 0.01 &&
        STALKS.map(([bx, by], i) => (
          <path key={i} d={`M ${bx} ${by} l 8 -18`} stroke={ink.ink} strokeWidth={13} strokeLinecap="round" opacity={look.stumps} />
        ))}
      {/* eye and mouth: a plate drawing, no cartoon face */}
      <circle cx={158} cy={176} r={9} fill={ink.ink} />
      <path d="M 84 232 Q 130 246 190 240" stroke={ink.ink} strokeWidth={3} fill="none" opacity={0.7} />
      </g>
    </svg>
  );
};

// --- small figures ------------------------------------------------------------------------------

export const Tadpole: React.FC<{ink: Ink}> = ({ink}) => (
  <svg viewBox="0 0 1000 450" width="100%" height="100%" style={{overflow: 'visible'}}>
    <Defs />
    <path d="M 420 225 C 600 150 820 200 980 230 C 820 250 600 300 420 225 Z" fill={ink.wash} opacity={0.6} filter="url(#fwash)" />
    <ellipse cx={270} cy={225} rx={190} ry={140} fill={ink.wash} filter="url(#fwash)" />
    <ellipse cx={270} cy={225} rx={190} ry={140} fill="none" stroke={ink.ink} strokeWidth={5} filter="url(#fink)" />
    <path d="M 420 225 C 600 150 820 200 980 230 C 820 250 600 300 420 225" fill="none" stroke={ink.ink} strokeWidth={4} filter="url(#fink)" />
    {[0, 1, 2].map((i) => (
      <path key={i} d={`M ${330 + i * 22} 110 l ${30 + i * 18} -60`} stroke={ink.gill} strokeWidth={9} strokeLinecap="round" />
    ))}
    <circle cx={170} cy={190} r={12} fill={ink.ink} />
  </svg>
);

export const Eggs: React.FC<{ink: Ink}> = ({ink}) => {
  const eggs = Array.from({length: 23}, (_, i) => {
    const a = i * 2.4;
    const r = 70 + 34 * Math.sqrt(i);
    return [500 + Math.cos(a) * r * 1.5, 300 + Math.sin(a) * r * 0.9] as const;
  });
  return (
    <svg viewBox="0 0 1000 600" width="100%" height="100%" style={{overflow: 'visible'}}>
      <Defs />
      {eggs.map(([x, y], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r={46} fill={ink.wash} opacity={0.35} filter="url(#fwash)" />
          <circle cx={x} cy={y} r={46} fill="none" stroke={ink.ink} strokeWidth={3.5} filter="url(#fink)" />
          <circle cx={x + 6} cy={y + 4} r={14} fill={ink.ink} opacity={0.85} />
        </g>
      ))}
    </svg>
  );
};

export const Tank: React.FC<{ink: Ink}> = ({ink}) => (
  <svg viewBox="0 0 1000 620" width="100%" height="100%" style={{overflow: 'visible'}}>
    <Defs />
    <rect x={20} y={150} width={960} height={450} fill={ink.wash} opacity={0.18} filter="url(#fwash)" />
    <path d="M 20 40 L 20 600 L 980 600 L 980 40" fill="none" stroke={ink.ink} strokeWidth={7} filter="url(#fink)" />
    <path d="M 20 150 C 200 136 360 164 520 150 C 680 136 840 162 980 150" fill="none" stroke={ink.soft} strokeWidth={4} />
  </svg>
);

export const Drop: React.FC<{ink: Ink; accent: string}> = ({ink, accent}) => (
  <svg viewBox="0 0 1000 1300" width="100%" height="100%" style={{overflow: 'visible'}}>
    <Defs />
    <path d="M 500 40 C 640 360 900 640 900 880 C 900 1110 720 1260 500 1260 C 280 1260 100 1110 100 880 C 100 640 360 360 500 40 Z"
      fill={accent} opacity={0.5} filter="url(#fwash)" />
    <path d="M 500 40 C 640 360 900 640 900 880 C 900 1110 720 1260 500 1260 C 280 1260 100 1110 100 880 C 100 640 360 360 500 40 Z"
      fill="none" stroke={ink.ink} strokeWidth={12} filter="url(#fink)" />
  </svg>
);

// --- tulip, with the state change plain -> broken (red petals turn cream with red flames: the virus) ----------

const RED = '#B33A2E';
const CREAM = '#F1E4C8';
const LEAF = '#6F7D4C';
const PETALS = [
  'M 470 610 C 320 605 280 470 292 340 C 300 268 326 226 360 206 C 382 330 420 480 470 610 Z',
  'M 530 610 C 680 605 720 470 708 340 C 700 268 674 226 640 206 C 618 330 580 480 530 610 Z',
  'M 500 612 C 372 608 352 420 396 262 C 424 184 466 150 500 138 C 534 150 576 184 604 262 C 648 420 628 608 500 612 Z',
];
// flames: feathered strokes from the petal tips down the middle, as on the striped tulips of the 1630s
const FLAMES = [
  'M 500 150 C 480 260 470 380 488 520 C 494 420 500 300 512 210 C 520 320 516 430 506 560 C 530 420 536 280 500 150 Z',
  'M 420 250 C 404 330 404 420 430 520 C 430 440 434 360 446 300 Z',
  'M 580 250 C 596 330 596 420 570 520 C 570 440 566 360 554 300 Z',
  'M 350 240 C 330 320 340 420 380 520 C 372 430 370 340 376 290 Z',
  'M 650 240 C 670 320 660 420 620 520 C 628 430 630 340 624 290 Z',
];

const blend = (a: string, b: string, p: number) => {
  const c = (s: string, i: number) => parseInt(s.slice(1 + i * 2, 3 + i * 2), 16);
  return '#' + [0, 1, 2].map((i) => Math.round(c(a, i) + (c(b, i) - c(a, i)) * p).toString(16).padStart(2, '0')).join('');
};

export const Tulip: React.FC<{from: string; to: string; p: number; ink: Ink}> = ({from, to, p, ink}) => {
  const broken = (s: string) => (s === 'broken' ? 1 : 0);
  const b = broken(from) + (broken(to) - broken(from)) * p;
  const petal = blend(RED, CREAM, b);
  return (
    <svg viewBox="0 0 1000 1500" width="100%" height="100%" style={{overflow: 'visible'}}>
      <Defs />
      <path d="M 500 1490 C 492 1200 512 900 500 610" stroke={LEAF} strokeWidth={22} fill="none" filter="url(#fwash)" />
      <path d="M 500 1490 C 492 1200 512 900 500 610" stroke={ink.ink} strokeWidth={4} fill="none" filter="url(#fink)" />
      {['M 496 1400 C 360 1300 300 1080 340 880 C 400 1040 460 1200 496 1330 Z',
        'M 504 1300 C 640 1220 700 1040 690 860 C 620 1000 560 1140 504 1240 Z'].map((d, i) => (
        <g key={i}>
          <path d={d} fill={LEAF} opacity={0.75} filter="url(#fwash)" />
          <path d={d} fill="none" stroke={ink.ink} strokeWidth={4} filter="url(#fink)" />
        </g>
      ))}
      {PETALS.map((d, i) => (
        <g key={i}>
          <path d={d} fill={petal} filter="url(#fwash)" />
          <path d={d} fill="none" stroke={ink.ink} strokeWidth={5} strokeLinejoin="round" filter="url(#fink)" />
        </g>
      ))}
      <g opacity={b}>
        {FLAMES.map((d, i) => (
          <path key={i} d={d} fill={RED} opacity={0.85} filter="url(#fwash)" />
        ))}
      </g>
    </svg>
  );
};

// --- a tulip bulb: to a sailor, an onion ---------------------------------------------------------------------

export const Bulb: React.FC<{ink: Ink}> = ({ink}) => {
  const body = 'M 500 110 C 520 210 700 300 760 470 C 820 640 700 790 500 800 C 300 790 180 640 240 470 C 300 300 480 210 500 110 Z';
  return (
    <svg viewBox="0 0 1000 900" width="100%" height="100%" style={{overflow: 'visible'}}>
      <Defs />
      <path d={body} fill="#C9A77A" filter="url(#fwash)" />
      <path d="M 500 130 C 470 300 420 560 470 790" stroke={ink.ink} strokeWidth={3} opacity={0.35} fill="none" />
      <path d="M 500 130 C 560 320 620 560 560 790" stroke={ink.ink} strokeWidth={3} opacity={0.35} fill="none" />
      <path d="M 500 130 C 380 330 300 560 360 760" stroke={ink.ink} strokeWidth={3} opacity={0.3} fill="none" />
      <path d={body} fill="none" stroke={ink.ink} strokeWidth={6} strokeLinejoin="round" filter="url(#fink)" />
      <path d="M 500 110 C 496 70 506 40 520 18" stroke={ink.ink} strokeWidth={5} fill="none" filter="url(#fink)" />
      {[-140, -80, -30, 20, 70, 130].map((dx, i) => (
        <path key={i} d={`M ${500 + dx * 0.6} 800 q ${dx * 0.3} 50 ${dx * 0.5} 90`} stroke={ink.soft} strokeWidth={4} fill="none" filter="url(#fink)" />
      ))}
    </svg>
  );
};
