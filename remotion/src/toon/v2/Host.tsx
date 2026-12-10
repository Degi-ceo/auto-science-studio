import React from 'react';
import {HOSTC, INK, LW} from './style';
import {add, ang, autoBlink, Boil, ell, evalKeys, ik, Key, lerp, mul, onTwos, Piece, Pieces, rot, seg, sub, len, useUid, V} from './rig';

// The host: a small field naturalist. Origin = ground between the boots, about 830 units tall.
// Everything is driven by two plain data objects (Pose, Face), so poses and expressions blend.

// Palette of the character being drawn. Set at the top of each Host render; the part builders
// below (hand, arm, boot) are plain functions called during that same render, so they see it.
let C: typeof HOSTC = HOSTC;

// A Look re-dresses the same skeleton as another character.
export type Look = {
  c: Partial<typeof HOSTC>;
  head: 'helmet' | 'sideHair';
  neck: 'kerchief' | 'bow';
  satchel: boolean;
  tails: boolean; // frock-coat tails behind the legs
  nose: boolean;
  brow: string;
  hair?: string;
  hairSh?: string;
  torsoInner?: React.ReactNode;
};

export type HandShape = 'relaxed' | 'open' | 'point' | 'fist';

export type Pose = {
  hipX: number;
  hipY: number; // + = crouch
  lean: number; // torso rotation, degrees, + = to screen right
  shoulderY: number; // - = shrug up
  headTilt: number;
  turn: number; // -1..1 head turn (fake 3D)
  nod: number; // -1 up .. 1 down
  hatTilt: number;
  handL: V; // hand targets in the neck frame (x right, y down)
  handR: V;
  bendL: number;
  bendR: number;
  foreL: number; // upper-arm foreshortening 0.4..1
  foreR: number;
  gripL: HandShape;
  gripR: HandShape;
  handRotL: number;
  handRotR: number;
  footL: V; // ankle targets on the ground plane (y 0 = standing)
  footR: V;
  footDirL: number;
  footDirR: number;
  kneeL: number;
  kneeR: number;
  squash: number; // 1 = none
};

export type Face = {
  browLy: number; // - = raised
  browRy: number;
  browLa: number; // + = inner end down (angry)
  browRa: number;
  lidL: number; // 0..1 upper lid
  lidR: number;
  squint: number; // 0..1 lower lid (smiling eyes), 1 = closed arcs
  eye: number; // eye size
  gaze: V; // -1..1
  mouthW: number;
  open: number;
  smile: number; // -1..1
  skew: number; // -1..1 lopsided
  mouthX: number;
};

export const STAND: Pose = {
  hipX: 0, hipY: 0, lean: 0, shoulderY: 0, headTilt: 0, turn: 0, nod: 0, hatTilt: 0,
  handL: [-96, 214], handR: [96, 214], bendL: 1, bendR: -1, foreL: 1, foreR: 1,
  gripL: 'relaxed', gripR: 'relaxed', handRotL: 0, handRotR: 0,
  footL: [-58, 0], footR: [58, 0], footDirL: -1, footDirR: 1, kneeL: 1, kneeR: -1, squash: 1,
};

export const POSES: Record<string, Partial<Pose>> = {
  wave: {handR: [158, -118], bendR: 1, gripR: 'open', handRotR: -20, headTilt: 5, lean: 2, hipX: -6},
  point: {handR: [262, -30], bendR: 1, gripR: 'point', turn: 0.55, lean: 4, handL: [-96, 150], bendL: 1, gripL: 'fist'},
  pointUp: {handR: [128, -176], bendR: 1, gripR: 'point', handRotR: -8, nod: -0.5, headTilt: -3},
  chin: {handR: [42, 6], bendR: -1, foreR: 0.5, gripR: 'fist', handRotR: 20, handL: [-98, 150], bendL: 1, gripL: 'fist', headTilt: -7, turn: -0.25, nod: 0.2, lean: -2, hipX: 8},
  hips: {handR: [98, 150], bendR: -1, gripR: 'fist', handL: [-98, 150], bendL: 1, gripL: 'fist', lean: 0, hipY: 0},
  shrug: {handR: [196, 70], bendR: 1, gripR: 'open', handRotR: -50, handL: [-196, 70], bendL: -1, gripL: 'open', handRotL: 50, shoulderY: -16, headTilt: 8},
  shock: {handR: [176, -70], bendR: 1, gripR: 'open', handL: [-176, -70], bendL: -1, gripL: 'open', lean: -5, hipX: -10, nod: -0.4, squash: 1.05, hatTilt: -8},
  hold: {handR: [58, 118], bendR: -1, foreR: 0.85, gripR: 'fist', handL: [-58, 118], bendL: 1, foreL: 0.85, gripL: 'fist', nod: 0.55},
  leanIn: {lean: 9, hipX: 14, turn: 0.6, nod: 0.25, handR: [150, 120], handL: [-60, 190]},
};

export const NEUTRAL: Face = {
  browLy: 0, browRy: 0, browLa: 0, browRa: 0, lidL: 0.1, lidR: 0.1, squint: 0, eye: 1.12, gaze: [0, 0],
  mouthW: 26, open: 0, smile: 0.3, skew: 0, mouthX: 0,
};

export const FACES: Record<string, Partial<Face>> = {
  wry: {browLy: 2, browLa: 3, browRy: -16, browRa: -8, lidL: 0.3, lidR: 0.2, mouthW: 30, smile: 0.55, skew: 0.8},
  happy: {browLy: -9, browRy: -9, lidL: 0.05, lidR: 0.05, squint: 0.4, open: 0.5, smile: 1, mouthW: 36},
  shock: {browLy: -26, browRy: -26, browLa: -10, browRa: -10, lidL: 0, lidR: 0, eye: 1.3, open: 0.95, mouthW: 17, smile: -0.3},
  think: {browLy: 7, browLa: 10, browRy: -17, browRa: -6, lidL: 0.34, lidR: 0.26, gaze: [0.7, -0.8], mouthW: 17, smile: -0.15, skew: -0.6, mouthX: 12},
  doubt: {browLy: 3, browLa: 13, browRy: -6, browRa: 4, lidL: 0.48, lidR: 0.42, mouthW: 24, smile: -0.55, skew: 0.5, gaze: [-0.5, 0]},
  laugh: {browLy: -12, browRy: -12, squint: 1, open: 1, smile: 1, mouthW: 42},
  set: {browLy: 5, browRy: 5, browLa: 16, browRa: 16, lidL: 0.22, lidR: 0.22, mouthW: 22, smile: 0.15},
  sad: {browLy: -6, browRy: -6, browLa: -16, browRa: -16, lidL: 0.3, lidR: 0.3, mouthW: 22, smile: -0.8, gaze: [0, 0.6]},
};

// ---------- parts ----------

const hand = (shape: HandShape, f: number): Piece[] => {
  const skin = {fill: C.skin};
  const palmShade = <path d={ell(30, 12, 26, 20)} fill={C.skinSh} />;
  const FW = 19;
  switch (shape) {
    case 'open':
      return [
        {d: seg([32, -14], [52, -24]), w: FW, ...skin},
        {d: seg([36, 0], [60, 0]), w: FW, ...skin},
        {d: seg([32, 14], [52, 24]), w: FW, ...skin},
        {d: seg([10, -16 * f], [14, -36 * f]), w: FW, ...skin},
        {d: ell(20, 0, 27, 25), ...skin, inner: palmShade},
      ];
    case 'point':
      return [
        {d: seg([34, -10 * f], [72, -12 * f]), w: FW, ...skin},
        {d: seg([12, -16 * f], [26, -32 * f]), w: FW, ...skin},
        {d: ell(40, 9 * f, 17, 16), ...skin},
        {d: ell(20, 0, 27, 25), ...skin, inner: palmShade},
      ];
    case 'fist':
      return [
        {d: ell(24, 0, 29, 26), ...skin, inner: (
          <>
            {palmShade}
            <path d="M 40 -12 Q 46 -4 40 4 M 38 6 Q 44 13 37 19" fill="none" stroke={INK} strokeWidth={LW.detail} strokeLinecap="round" opacity={0.55} />
          </>
        )},
        {d: seg([16, -15 * f], [38, -12 * f]), w: 17, ...skin},
      ];
    default:
      return [
        {d: seg([12, -14 * f], [24, -28 * f]), w: 18, ...skin},
        {d: ell(38, 3, 23, 20), ...skin},
        {d: ell(20, 0, 26, 24), ...skin, inner: palmShade},
      ];
  }
};

const arm = (S: V, T: V, bend: number, fore: number, grip: HandShape, handRot: number, side: number): Piece[] => {
  const {joint: E, end: H} = ik(S, T, 100 * fore, 96, bend);
  const v = mul(sub(H, E), 1 / (len(sub(H, E)) || 1));
  const a = ang(sub(H, E)) + handRot;
  // Thumb goes on the side that faces up/inwards for this arm direction.
  const f = Math.cos((a * Math.PI) / 180) * side >= 0 ? 1 : -1;
  const W = add(H, mul(v, -6));
  const t = `translate(${W[0].toFixed(1)} ${W[1].toFixed(1)}) rotate(${a.toFixed(1)}) scale(1.18)`;
  return [
    {d: `${seg(S, E)} L ${W[0].toFixed(1)} ${W[1].toFixed(1)}`, w: 44, fill: C.shirt, shade: C.shirtSh},
    {d: seg(sub(W, mul(v, 16)), sub(W, mul(v, 4))), w: 50, fill: C.cuff, shade: C.cuffSh},
    ...hand(grip, f).map((p) => ({...p, t})),
  ];
};

const boot = (A: V, dir: number): Piece => ({
  d: 'M -24 -30 L 24 -30 L 28 -4 C 56 -6 82 6 82 20 L 82 32 L -30 32 L -30 -4 Z',
  fill: C.boot,
  t: `translate(${A[0].toFixed(1)} ${A[1].toFixed(1)}) scale(${dir} 1)`,
  inner: (
    <>
      <rect x={-40} y={21} width={140} height={20} fill={C.sole} />
      <path d="M 30 -3 C 44 0 50 8 50 20" fill="none" stroke={C.sole} strokeWidth={LW.detail} opacity={0.7} />
      <path d="M -8 -18 L 14 -16 M -8 -6 L 16 -4" stroke="#c9b28a" strokeWidth={LW.detail} strokeLinecap="round" />
      <path d="M -22 -26 Q -14 -8 -20 14" fill="none" stroke="#6a4a3c" strokeWidth={8} strokeLinecap="round" opacity={0.7} />
    </>
  ),
});

const Eye: React.FC<{x: number; y: number; sx: number; e: number; lid: number; squint: number; gaze: V; blink: boolean; side: number}> = ({
  x, y, sx, e, lid, squint, gaze, blink, side,
}) => {
  const id = useUid('eye');
  const rx = 24 * e * sx;
  const ry = 32 * e;
  if (blink) return <path d={`M ${x - rx - 3} ${y + 2} Q ${x} ${y + 14} ${x + rx + 3} ${y + 2}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />;
  if (squint >= 0.9) return <path d={`M ${x - rx - 5} ${y + 8} Q ${x} ${y - 20} ${x + rx + 5} ${y + 8}`} fill="none" stroke={INK} strokeWidth={10} strokeLinecap="round" />;
  const cx = x + gaze[0] * 8;
  const cy = y + gaze[1] * 7;
  const top = y - ry + 2 * ry * lid;
  const slant = -side * 3;
  const bot = y + ry - 2 * ry * squint * 0.5;
  const L = x - rx - 14;
  const R = x + rx + 14;
  return (
    <g>
      <clipPath id={id}>
        <path d={`M ${L} ${top - slant} Q ${x} ${top - 6} ${R} ${top + slant} L ${R} ${bot} Q ${x} ${bot - 16 * squint} ${L} ${bot} Z`} />
      </clipPath>
      <g clipPath={`url(#${id})`}>
        <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={INK} />
        <circle cx={cx - 7 * sx - gaze[0] * 3} cy={cy - 9 + ry * lid * 0.9} r={7.5 * e} fill="#fff" />
        <circle cx={cx + 7 * sx} cy={cy + 12} r={3.6 * e} fill="#fff" opacity={0.9} />
      </g>
      {lid > 0.18 && <path d={`M ${x - rx - 5} ${top - slant} Q ${x} ${top - 6} ${x + rx + 5} ${top + slant}`} fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" />}
      {squint > 0.3 && <path d={`M ${x - rx + 4} ${bot - 2} Q ${x} ${bot - 14 * squint} ${x + rx - 4} ${bot - 2}`} fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />}
    </g>
  );
};

const Mouth: React.FC<{x: number; y: number; f: Face}> = ({x, y, f}) => {
  const id = useUid('mouth');
  const w = f.mouthW;
  const yl = y - f.smile * 10 + f.skew * 8;
  const yr = y - f.smile * 10 - f.skew * 8;
  if (f.open < 0.08) {
    return <path d={`M ${x - w} ${yl} Q ${x} ${y + f.smile * 20} ${x + w} ${yr}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />;
  }
  const top = y - f.open * 10 - Math.max(0, -f.smile) * 6;
  const bottom = y + f.open * 64 + f.smile * 16;
  const d = `M ${x - w} ${yl} Q ${x} ${top} ${x + w} ${yr} Q ${x + w * 0.9} ${bottom} ${x} ${bottom} Q ${x - w * 0.9} ${bottom} ${x - w} ${yl} Z`;
  return (
    <g>
      <clipPath id={id}>
        <path d={d} />
      </clipPath>
      <path d={d} fill={C.mouth} />
      <g clipPath={`url(#${id})`}>
        {f.smile > 0.3 && f.open > 0.25 && <rect x={x - w} y={y - 30} width={2 * w} height={36} fill="#fff" />}
        {f.open > 0.3 && <ellipse cx={x + 2} cy={bottom + 2} rx={w * 0.62} ry={16 + f.open * 8} fill={C.tongue} />}
      </g>
      <path d={d} fill="none" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    </g>
  );
};

// ---------- the host ----------

export const Host: React.FC<{
  x: number;
  y: number;
  s?: number;
  pose?: Pose;
  face?: Face;
  frame?: number; // drives breathing, blinking and line wobble
  swing?: number; // degrees: scarf and satchel trail behind the body
  blink?: boolean;
  held?: React.ReactNode; // prop drawn in the neck frame, under the arms
  propL?: React.ReactNode; // props held in a hand: drawn in the hand frame (x along the forearm)
  propR?: React.ReactNode;
  boil?: boolean;
  shadow?: boolean;
  look?: Look;
}> = ({x, y, s = 1, pose = STAND, face = NEUTRAL, frame = 0, swing = 0, blink, held, propL, propR, boil = true, shadow = true, look}) => {
  C = {...HOSTC, ...look?.c};
  const p = pose;
  const breath = Math.sin(frame / 14);
  const isBlink = blink ?? autoBlink(frame);

  const hip: V = [p.hipX, -262 + p.hipY];
  // legs (character frame)
  const legPieces: Piece[] = [];
  const boots: Piece[] = [];
  ([[-1, p.footL, p.kneeL, p.footDirL], [1, p.footR, p.kneeR, p.footDirR]] as [number, V, number, number][]).forEach(([side, foot, knee, dir]) => {
    const J = add(hip, rot([side * 46, 8], p.lean * 0.4));
    const A: V = [foot[0], foot[1] - 32];
    const {joint: K, end} = ik(J, A, 114, 111, knee);
    legPieces.push({d: seg(K, end), w: 50, fill: C.trousers, shade: C.trousersSh});
    legPieces.push({d: seg(J, K), w: 58, fill: C.trousers, shade: C.trousersSh});
    boots.push(boot(end, dir));
  });
  const pelvis: Piece = {
    d: 'M -98 -30 L 98 -30 C 104 2 98 34 76 40 L 22 42 L 0 24 L -22 42 L -76 40 C -98 34 -104 2 -98 -30 Z',
    fill: C.trousers,
    t: `translate(${hip[0]} ${hip[1]}) rotate(${p.lean * 0.4})`,
    inner: <path d="M 40 -40 C 70 0 80 30 60 60 L 130 60 L 130 -40 Z" fill={C.trousersSh} />,
  };

  // torso frame: origin at the hip, neck at (0, -178)
  const NECK: V = [0, -178];
  const sh = (side: number): V => [side * 78, NECK[1] + 30 + p.shoulderY + breath * -1.5];
  const tgt = (h: V): V => [h[0], NECK[1] + h[1]];
  const armL = arm(sh(-1), tgt(p.handL), p.bendL, p.foreL, p.gripL, p.handRotL, -1);
  const armR = arm(sh(1), tgt(p.handR), p.bendR, p.foreR, p.gripR, p.handRotR, 1);

  const defaultTorsoInner = (
      <>
        <path d="M 52 -190 C 96 -150 104 -70 96 0 L 140 0 L 140 -190 Z" fill={C.shirtSh} />
        <ellipse cx={0} cy={-172} rx={104} ry={30} fill={C.shirtSh} opacity={0.85} />
        <path d="M 0 -150 L 0 -44" stroke={C.shirtSh} strokeWidth={LW.inner} />
        {[-116, -86].map((by) => <circle key={by} cx={0} cy={by} r={5} fill={C.cuff} stroke={INK} strokeWidth={2.5} />)}
        {[-1, 1].map((sd) => (
          <g key={sd} transform={`translate(${sd * 52} -104)`}>
            <rect x={-24} y={0} width={48} height={42} rx={7} fill={sd > 0 ? C.shirtSh : C.shirt} stroke={INK} strokeWidth={LW.detail} opacity={0.9} />
            <path d="M -26 -2 L 26 -2 L 26 10 L 0 18 L -26 10 Z" fill={C.cuff} stroke={INK} strokeWidth={LW.detail} strokeLinejoin="round" />
          </g>
        ))}
        <rect x={-120} y={-46} width={240} height={32} fill={C.strap} />
        <rect x={40} y={-46} width={80} height={32} fill="#6a3f20" />
        <rect x={-16} y={-44} width={32} height={26} rx={4} fill="#d9b25a" stroke={INK} strokeWidth={LW.detail} />
        <path d="M -120 -46 L 120 -46" stroke={INK} strokeWidth={LW.detail} />
      </>
    );
  const torso: Piece = {
    d: 'M -66 -172 C -102 -152 -108 -70 -101 -16 L 101 -16 C 108 -70 102 -152 66 -172 C 30 -184 -30 -184 -66 -172 Z',
    fill: C.shirt,
    inner: look?.torsoInner ?? defaultTorsoInner,
  };

  const sw = Math.max(-28, Math.min(28, swing));
  const scarf: Piece[] = [
    {d: 'M 0 0 C 12 16 12 36 2 52 C -8 38 -10 16 0 0 Z', fill: C.bandSh, t: `translate(-62 -166) rotate(${52 + sw * 1.3})`},
    {d: 'M 0 0 C 14 18 14 42 2 60 C -10 42 -12 18 0 0 Z', fill: C.band, t: `translate(-58 -162) rotate(${24 + sw})`},
    {
      d: 'M -78 -184 C -40 -168 40 -168 78 -184 C 70 -150 30 -112 4 -92 C -30 -116 -70 -150 -78 -184 Z',
      fill: C.band,
      t: `rotate(${sw * 0.25} 0 -178)`,
      inner: (
        <>
          <path d="M 14 -200 L 100 -200 L 100 -80 L 4 -80 Z" fill={C.bandSh} />
          <path d="M -50 -160 Q -10 -132 4 -104" fill="none" stroke={C.bandSh} strokeWidth={LW.detail} strokeLinecap="round" />
        </>
      ),
    },
    {d: ell(-58, -166, 14, 12), fill: C.band},
  ];

  // head (head frame: origin at the head centre)
  const fx = p.turn * 44;
  const fy = p.nod * 26;
  const far = (side: number) => (Math.sign(p.turn) === side ? 1 - 0.3 * Math.abs(p.turn) : 1);
  const spread = 56 * (1 - 0.1 * Math.abs(p.turn));
  const hx = p.turn * 16;
  const brow = (side: number, by: number, ba: number) => (
    <g transform={`translate(${fx + side * spread} ${-44 + fy + by}) rotate(${-side * ba})`}>
      <path d={`M ${-30 * far(side)} 3 Q 0 -9 ${30 * far(side)} 3`} fill="none" stroke={look?.brow ?? INK} strokeWidth={14} strokeLinecap="round" />
    </g>
  );

  const body = (
    <g transform={`translate(${x} ${y}) scale(${s / Math.sqrt(p.squash)} ${s * p.squash})`}>
      {shadow && <ellipse cx={p.hipX * 0.5} cy={30} rx={170} ry={20} fill={INK} opacity={0.2} />}
      {look?.tails && (
        <g transform={`translate(${hip[0]} ${hip[1]}) rotate(${p.lean * 0.6 + sw * 0.3})`}>
          <Pieces items={[{
            d: 'M -106 -24 C -124 60 -116 130 -90 176 L -34 156 L 0 70 L 34 156 L 90 176 C 116 130 124 60 106 -24 Z',
            fill: C.shirt,
            inner: <path d="M 0 70 L 34 156 L 90 176 C 116 130 124 60 106 -24 L 40 -24 Z" fill={C.shirtSh} />,
          }]} />
        </g>
      )}
      <Pieces items={[...legPieces, pelvis]} />
      <Pieces items={boots} />
      <g transform={`translate(${hip[0]} ${hip[1]}) rotate(${p.lean}) scale(1 ${1 + breath * 0.008})`}>
        <Pieces items={[torso]} />
        {/* satchel strap and bag */}
        {(look?.satchel ?? true) && <Pieces lw={LW.inner} items={[{d: seg([-58, -164], [92, -40]), w: 14, fill: C.strap}]} />}
        <g transform={`translate(92 -44) rotate(${sw * 0.8})`} display={(look?.satchel ?? true) ? undefined : 'none'}>
          <Pieces lw={LW.inner} items={[{
            d: 'M -30 0 L 30 0 C 38 0 42 6 42 14 L 40 56 C 40 64 34 68 26 68 L -26 68 C -34 68 -40 64 -40 56 L -42 14 C -42 6 -38 0 -30 0 Z',
            fill: C.satchel,
            inner: (
              <>
                <path d="M 10 -10 L 60 -10 L 60 80 L 20 80 Z" fill={C.satchelSh} />
                <path d="M -44 0 L 44 0 L 40 30 Q 0 46 -40 30 Z" fill={C.satchelSh} stroke={INK} strokeWidth={LW.detail} />
                <rect x={-7} y={28} width={14} height={16} rx={3} fill="#d9b25a" stroke={INK} strokeWidth={3} />
              </>
            ),
          }]} />
        </g>
        {look?.neck === 'bow' ? (
          <Pieces lw={LW.inner} items={[
            {d: 'M -46 -188 L -24 -160 L 0 -176 L 24 -160 L 46 -188 L 30 -196 L -30 -196 Z', fill: '#f6f2ea'},
            {d: 'M 0 -150 L -40 -168 L -40 -132 Z', fill: '#1b1820'},
            {d: 'M 0 -150 L 40 -168 L 40 -132 Z', fill: '#1b1820'},
            {d: ell(0, -150, 10, 10), fill: '#2c2832'},
          ]} />
        ) : (
          <Pieces lw={LW.inner} items={scarf} />
        )}
        {held && <g transform={`translate(${NECK[0]} ${NECK[1]})`}>{held}</g>}
        {/* head */}
        <g transform={`translate(${NECK[0]} ${NECK[1]}) rotate(${p.headTilt}) translate(${p.turn * 10} ${-124 + p.nod * 6})`}>
          <Pieces items={[{
            d: 'M -150 -20 C -150 -112 -80 -144 0 -144 C 80 -144 150 -112 150 -20 C 150 72 96 132 0 132 C -96 132 -150 72 -150 -20 Z',
            fill: C.skin,
            inner: (
              <>
                <path d="M 152 -40 C 150 66 96 134 0 134 C -30 134 -58 128 -84 114 C 10 120 110 70 134 -40 Z" fill={C.skinSh} />
                {(!look || look.head === 'helmet') && <ellipse cx={hx + 10} cy={-96 + p.nod * 10} rx={176} ry={34} fill={C.skinSh} opacity={0.7} />}
                <path d="M -128 -30 Q -138 30 -108 74" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" opacity={0.9} />
              </>
            ),
          }]} />
          {brow(-1, face.browLy, face.browLa)}
          {brow(1, face.browRy, face.browRa)}
          <Eye x={fx - spread} y={6 + fy} sx={far(-1)} e={face.eye} lid={face.lidL} squint={face.squint} gaze={face.gaze} blink={isBlink} side={1} />
          <Eye x={fx + spread} y={6 + fy} sx={far(1)} e={face.eye} lid={face.lidR} squint={face.squint} gaze={face.gaze} blink={isBlink} side={-1} />
          <Mouth x={fx * 1.05 + face.mouthX} y={78 + fy} f={face} />
          {look?.nose && (
            <path d={`M ${fx + 2} ${20 + fy} C ${fx + 12} ${38 + fy} ${fx + 26} ${44 + fy} ${fx + 18} ${54 + fy} C ${fx + 10} ${58 + fy} ${fx - 2} ${56 + fy} ${fx - 6} ${50 + fy}`}
              fill={C.skin} stroke={INK} strokeWidth={LW.inner} strokeLinecap="round" strokeLinejoin="round" />
          )}
          {look?.head === 'sideHair' && (
            <>
              <Pieces lw={LW.inner} items={[
                {d: 'M -146 -56 C -170 -40 -170 34 -148 66 C -138 40 -134 0 -132 -40 Z', fill: look.hair ?? '#d2ccc0'},
                {d: 'M 146 -56 C 170 -40 170 34 148 66 C 138 40 134 0 132 -40 Z', fill: look.hairSh ?? '#a7a195'},
              ]} />
              <path d={`M ${-60 + hx} -128 Q ${hx} -146 ${56 + hx} -130`} fill="none" stroke="#fff8ee" strokeWidth={10} strokeLinecap="round" opacity={0.8} />
              <path d={`M ${-84 + hx} -118 Q ${-40 + hx} -150 ${10 + hx} -148 M ${-30 + hx} -140 Q ${30 + hx} -156 ${84 + hx} -124`} fill="none" stroke={look.hair ?? '#d2ccc0'} strokeWidth={LW.inner} strokeLinecap="round" />
            </>
          )}
          {/* pith helmet */}
          <g display={look && look.head !== 'helmet' ? 'none' : undefined} transform={`translate(0 ${Math.min(0, (face.browLy + face.browRy) / 2) * 0.9}) rotate(${p.hatTilt} 0 -90)`}>
            <Pieces items={[{
              d: ell(hx, -92, 206, 34 + p.nod * 12),
              fill: C.hat,
              inner: <ellipse cx={hx + 46} cy={-74} rx={214} ry={30 + p.nod * 10} fill={C.hatSh} />,
            }]} />
            <Pieces items={[{
              d: 'M -134 -96 C -138 -196 -72 -246 0 -246 C 72 -246 138 -196 134 -96 C 80 -82 -80 -82 -134 -96 Z',
              fill: C.hat,
              t: `translate(${hx} 0)`,
              inner: (
                <>
                  <path d="M 50 -250 C 120 -220 140 -160 136 -80 L 70 -80 C 92 -150 86 -210 50 -250 Z" fill={C.hatSh} />
                  <path d="M -140 -134 C -70 -118 70 -118 140 -134 L 140 -100 C 70 -84 -70 -84 -140 -100 Z" fill={C.band} />
                  <path d="M 66 -122 C 100 -126 124 -130 140 -134 L 140 -100 C 120 -94 96 -90 72 -88 Z" fill={C.bandSh} />
                  <path d="M -140 -134 C -70 -118 70 -118 140 -134" fill="none" stroke={INK} strokeWidth={LW.detail} opacity={0.6} />
                  <path d={`M ${-p.turn * 30} -244 C ${-14 - p.turn * 40} -200 ${-18 - p.turn * 40} -160 ${-16 - p.turn * 36} -124`} fill="none" stroke={C.hatSh} strokeWidth={LW.inner} strokeLinecap="round" />
                  <path d="M -104 -176 Q -84 -222 -40 -236" fill="none" stroke={C.hatHi} strokeWidth={12} strokeLinecap="round" opacity={0.85} />
                </>
              ),
            }]} />
            <Pieces lw={LW.inner} items={[{d: ell(hx, -250, 13, 11), fill: C.hatSh}]} />
          </g>
        </g>
        {/* arms on top, so a hand can cross the body or the face */}
        {propL && <g transform={armL[armL.length - 1].t}>{propL}</g>}
        <Pieces items={armL} />
        {propR && <g transform={armR[armR.length - 1].t}>{propR}</g>}
        <Pieces items={armR} />
      </g>
    </g>
  );
  return boil ? <Boil frame={frame}>{body}</Boil> : body;
};

// Walk cycle as a pose, phase 0..1, dir = +1 walks to screen right.
export const walkPose = (phase: number, dir: number, stride = 46): Partial<Pose> => {
  const foot = (ph: number): V => {
    const q = ((ph % 1) + 1) % 1;
    if (q < 0.5) return [dir * lerp(stride, -stride, q / 0.5), 0];
    const u = (q - 0.5) / 0.5;
    return [dir * lerp(-stride, stride, u), -Math.sin(u * Math.PI) * 46];
  };
  const c = Math.cos(phase * 2 * Math.PI);
  const bounce = Math.sin(phase * 2 * Math.PI) ** 2;
  return {
    footR: foot(phase), footL: foot(phase + 0.5), footDirL: dir, footDirR: dir, kneeL: -dir, kneeR: -dir,
    hipY: 12 - 20 * bounce, lean: dir * 5, turn: dir * 0.7,
    handR: [104 - dir * c * 52, 196 - Math.abs(c) * 10], handL: [-104 + dir * c * 52, 196 - Math.abs(c) * 10],
    bendR: -dir, bendL: -dir,
    hatTilt: -dir * (2 + bounce * 2),
  };
};

// ---------- acting: keys in, moving host out ----------

export type Talk = {from: number; to: number}[];

const talkOpen = (talk: Talk | undefined, f: number) => {
  if (!talk) return 0;
  for (const w of talk) {
    if (f >= w.from && f < w.to) return 0.28 + 0.5 * Math.abs(Math.sin(((f - w.from) / 4.2) * Math.PI));
  }
  return 0;
};

export const HostActor: React.FC<{
  x: number;
  y: number;
  s?: number;
  frame: number;
  fps: number;
  basePose?: Partial<Pose>;
  baseFace?: Partial<Face>;
  poseKeys?: Key<Pose>[];
  faceKeys?: Key<Face>[];
  talk?: Talk;
  held?: React.ReactNode;
  propL?: React.ReactNode;
  propR?: React.ReactNode;
  look?: Look;
  walk?: {until: number; dir: number; fromX: number; cycle?: number};
}> = ({x, y, s, frame, fps, basePose, baseFace, poseKeys = [], faceKeys = [], talk, held, propL, propR, look, walk}) => {
  const f = onTwos(frame);
  if (walk && f < walk.until) {
    // walk in: the body travels exactly as far as the feet step, so they do not slide
    const cyc = walk.cycle ?? 20;
    const ph = f / cyc;
    const wx = x - walk.dir * 184 * (walk.until / cyc - ph);
    const wf: Face = {...NEUTRAL, ...baseFace};
    return <Host x={wx} y={y} s={s} pose={{...STAND, ...walkPose(ph, walk.dir)}} face={wf} frame={f} swing={-walk.dir * 12} propL={propL} propR={propR} look={look} />;
  }
  const b: Pose = {...STAND, ...basePose};
  const pose = evalKeys(b, poseKeys, f, fps);
  const prev = evalKeys(b, poseKeys, f - 4, fps);
  const face = evalKeys({...NEUTRAL, ...baseFace}, faceKeys, f, fps);
  const o = talkOpen(talk, f);
  const mouth: Face = o > face.open ? {...face, open: o, mouthW: lerp(face.mouthW, 24, 0.5)} : face;
  // idle life: tiny weight shift and head drift
  const idle: Pose = {...pose, hipX: pose.hipX + Math.sin(f / 23) * 3, headTilt: pose.headTilt + Math.sin(f / 17) * 1.2};
  const swing = (pose.hipX - prev.hipX) * 1.6 + (pose.lean - prev.lean) * 3 + (pose.hipY - prev.hipY) * 0.8;
  return <Host x={x} y={y} s={s} pose={idle} face={mouth} frame={f} swing={-swing} held={held} propL={propL} propR={propR} look={look} />;
};

