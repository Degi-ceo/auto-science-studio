import React from 'react';
import {INK, smoothClosed} from './plate';

// An axolotl seen from above, drawn as ink over a watercolour wash. Coordinates are relative:
// the snout is at (0, 0), the tail tip at (0, 910); wrap it in a <g transform> to place it.
// gills: draw = how much of the ink outline is drawn (0..1); cut/drop = the gills are cut and fall
// away; grow = new gills growing back (0..1). sway moves the tail (-1..1).
export const BODY = '#F1BFC6';
export const GILL = '#E07A8C';
export const FRINGE = '#9E2A3A';

const RIGHT: [number, number][] = [
  [0, 0], [60, 4], [118, 30], [150, 80], [156, 140], [140, 195], [100, 235], [78, 270], [92, 330],
  [98, 410], [90, 490], [72, 560], [50, 640], [30, 730], [14, 820], [0, 910],
];

// Base, angle (degrees from straight out, + = toward the tail) and length of the three stalks.
const STALKS = [
  {y: 150, deg: -35, len: 175},
  {y: 178, deg: -5, len: 165},
  {y: 206, deg: 14, len: 140},
];

const outline = (sway: number) => {
  const bend = ([x, y]: [number, number]): [number, number] => [x + (y > 480 ? sway * 38 * ((y - 480) / 430) ** 2 : 0), y];
  const left = RIGHT.slice(1, -1).reverse().map(([x, y]) => [-x, y] as [number, number]);
  return smoothClosed([...RIGHT, ...left].map(bend));
};

const Stalk: React.FC<{side: 1 | -1; s: (typeof STALKS)[number]; grow: number; drop: number}> = ({side, s, grow, drop}) => {
  const a = (s.deg * Math.PI) / 180;
  const len = s.len * grow;
  const dx = Math.cos(a) * len * side;
  const dy = Math.sin(a) * len;
  const bx = side * 132;
  // the stalk bends a little toward the tail
  const cx = bx + dx * 0.55 - side * 6;
  const cy = s.y + dy * 0.55 + 18;
  const at = (t: number): [number, number] => [
    (1 - t) ** 2 * bx + 2 * (1 - t) * t * cx + t * t * (bx + dx),
    (1 - t) ** 2 * s.y + 2 * (1 - t) * t * cy + t * t * (s.y + dy),
  ];
  const fringes = Array.from({length: 10}, (_, i) => 0.22 + i * 0.085).filter((t) => t <= 1);
  const stalk = `M ${bx} ${s.y} Q ${cx} ${cy} ${bx + dx} ${s.y + dy}`;
  const nx = -Math.sin(a) * side;
  const ny = Math.cos(a);
  return (
    <g
      transform={`translate(${side * drop * 90} ${drop * 520}) rotate(${side * drop * 55} ${bx} ${s.y})`}
      opacity={1 - drop}
    >
      {len > 2 &&
        fringes.map((t) => {
          const [px, py] = at(t);
          const l = 34 * (1 - 0.45 * t);
          // fringes sweep back toward the tail on both sides of the stalk
          return (
            <path
              key={t}
              d={`M ${px} ${py} l ${(nx * l + side * 10) } ${ny * l + 12} M ${px} ${py} l ${(-nx * l + side * 10)} ${-ny * l + 12}`}
              stroke={FRINGE}
              strokeWidth={5}
              strokeLinecap="round"
              opacity={0.9}
            />
          );
        })}
      {len > 2 && (
        <>
          <path d={stalk} stroke={INK} strokeWidth={24} strokeLinecap="round" fill="none" />
          <path d={stalk} stroke={GILL} strokeWidth={17} strokeLinecap="round" fill="none" />
        </>
      )}
    </g>
  );
};

const Limb: React.FC<{d: string; fingers: [number, number, number, number][]}> = ({d, fingers}) => (
  <g>
    <path d={d} stroke={INK} strokeWidth={30} strokeLinecap="round" fill="none" />
    {fingers.map(([x, y, fx, fy], i) => (
      <path key={i} d={`M ${x} ${y} l ${fx} ${fy}`} stroke={INK} strokeWidth={13} strokeLinecap="round" />
    ))}
    <path d={d} stroke={BODY} strokeWidth={22} strokeLinecap="round" fill="none" />
    {fingers.map(([x, y, fx, fy], i) => (
      <path key={i} d={`M ${x} ${y} l ${fx} ${fy}`} stroke={BODY} strokeWidth={7} strokeLinecap="round" />
    ))}
  </g>
);

const limbs = (side: 1 | -1) => {
  const s = side;
  return (
    <>
      <Limb
        d={`M ${s * 88} 352 Q ${s * 160} 372 ${s * 198} 330`}
        fingers={[[s * 198, 330, s * 4, -36], [s * 198, 330, s * 24, -28], [s * 198, 330, s * 34, -8], [s * 198, 330, s * 30, 12]]}
      />
      <Limb
        d={`M ${s * 76} 520 Q ${s * 168} 528 ${s * 186} 598`}
        fingers={[
          [s * 186, 598, s * -8, 34], [s * 186, 598, s * 12, 36], [s * 186, 598, s * 30, 26], [s * 186, 598, s * 38, 8], [s * 186, 598, s * 34, -10],
        ]}
      />
    </>
  );
};

export const Axolotl: React.FC<{
  draw: number;
  cut: number;
  drop: number;
  grow: number;
  sway: number;
  blink: boolean;
}> = ({draw, cut, drop, grow, sway, blink}) => {
  const body = outline(sway);
  const sides = [1, -1] as const;
  return (
    <g>
      {/* old gills (fall away once cut) and new ones (grow from the stumps) */}
      {drop < 1 && sides.map((side) => STALKS.map((s) => <Stalk key={`o${side}${s.y}`} side={side} s={s} grow={draw} drop={drop} />))}
      {grow > 0 && sides.map((side) => STALKS.map((s) => <Stalk key={`n${side}${s.y}`} side={side} s={s} grow={grow} drop={0} />))}
      <g opacity={Math.min(1, draw * 1.5)}>
        {limbs(1)}
        {limbs(-1)}
      </g>
      {/* watercolour body, then a lighter wash on the head and a darker one along the spine */}
      <path d={body} fill={BODY} filter="url(#wash)" opacity={Math.min(1, draw * 1.4)} />
      <ellipse cx={0} cy={110} rx={110} ry={70} fill="#FFFFFF" opacity={0.28 * draw} filter="url(#wash)" />
      <path d={`M 0 250 Q ${sway * 8} 560 ${sway * 30} 880`} stroke="#C98593" strokeWidth={26} strokeLinecap="round" fill="none" opacity={0.35 * draw} filter="url(#wash)" />
      {/* ink outline, drawn on */}
      <path
        d={body}
        fill="none"
        stroke={INK}
        strokeWidth={5}
        strokeLinejoin="round"
        pathLength={1}
        strokeDasharray={1}
        strokeDashoffset={1 - draw}
        filter="url(#ink)"
      />
      {/* costal grooves along the flanks */}
      {sides.map((side) =>
        Array.from({length: 7}, (_, i) => 320 + i * 30).map((y) => (
          <path
            key={`${side}${y}`}
            d={`M ${side * 60} ${y} q ${side * 18} 6 ${side * 30} 2`}
            stroke={INK}
            strokeWidth={2.5}
            fill="none"
            opacity={0.55 * draw}
          />
        )),
      )}
      {/* tail fin crest */}
      <path d={`M 0 470 Q ${sway * 10} 690 ${sway * 36} 900`} stroke={INK} strokeWidth={2} fill="none" opacity={0.5 * draw} strokeDasharray="10 8" />
      {/* eyes */}
      {sides.map((side) => (
        <g key={side} opacity={draw}>
          <ellipse cx={side * 98} cy={72} rx={14} ry={blink ? 2 : 13} fill={INK} />
          {!blink && <circle cx={side * 98 + 4} cy={67} r={4} fill="#FFFFFF" />}
        </g>
      ))}
      {/* cut lines at the gill bases */}
      {sides.map((side) => (
        <path
          key={`c${side}`}
          d={`M ${side * 126} 118 L ${side * 132} 240`}
          stroke="#B3392F"
          strokeWidth={6}
          strokeDasharray="14 10"
          strokeLinecap="round"
          opacity={cut * (1 - grow)}
        />
      ))}
    </g>
  );
};
