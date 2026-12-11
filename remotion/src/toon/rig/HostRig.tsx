import React from 'react';

// The channel host as an articulated SVG rig, traced by hand from the owner's reference art
// (channel/host/stand.png, 751 x 1700). All coordinates are in that reference space.
// Draw order is separate from the bone tree: legs, torso, arms, head (arms can go in front of the head).

export const C = {
  line: '#0d1222',
  skin: '#f6ae84', skinSh: '#de8168', skinSh2: '#cf6c5c', rim: '#fcd9b6',
  jacket: '#2c3152', jacketSh: '#1f2340', jacketHi: '#55638e',
  coral: '#f4563a', coralSh: '#cc3a30', coralHi: '#ff8c6c',
  teal: '#2f9191', tealSh: '#24707a',
  jeans: '#34526f', jeansSh: '#25364f', jeansHi: '#4f7093',
  gold: '#cfa253', goldHi: '#ecc977', goldSh: '#a2742c',
  leather: '#8b5a2b', leatherSh: '#6a4222', glass: '#d98a3c',
  patch: '#f5a94e',
};
const LW = 13;

let uid = 0;
const useUid = (p: string) => React.useMemo(() => `${p}${uid++}`, [p]);

const Form: React.FC<{d: string; fill: string; lw?: number; children?: React.ReactNode}> = ({d, fill, lw = LW, children}) => {
  const id = useUid('hr');
  return (
    <g>
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill={fill} />
      <g clipPath={`url(#${id})`}>{children}</g>
      <path d={d} fill="none" stroke={C.line} strokeWidth={lw} strokeLinejoin="round" strokeLinecap="round" />
    </g>
  );
};

type P = [number, number];
const rad = (d: number) => (d * Math.PI) / 180;
const along = (a: P, deg: number, len: number): P => [a[0] + Math.sin(rad(deg)) * len, a[1] + Math.cos(rad(deg)) * len];

// Tapered capsule between two joints.
const capsule = (a: P, b: P, wa: number, wb: number) => {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const l = Math.hypot(dx, dy) || 1;
  const nx = -dy / l, ny = dx / l;
  const p = (q: P, w: number, s: number) => `${(q[0] + nx * w * s).toFixed(1)} ${(q[1] + ny * w * s).toFixed(1)}`;
  return `M ${p(a, wa / 2, 1)} L ${p(b, wb / 2, 1)} A ${wb / 2} ${wb / 2} 0 0 0 ${p(b, wb / 2, -1)} L ${p(a, wa / 2, -1)} A ${wa / 2} ${wa / 2} 0 0 0 ${p(a, wa / 2, 1)} Z`;
};
const offsetLine = (a: P, b: P, off: number, t0 = 0.08, t1 = 0.92) => {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const l = Math.hypot(dx, dy) || 1;
  const nx = -dy / l, ny = dx / l;
  const q = (t: number) => `${(a[0] + dx * t + nx * off).toFixed(1)} ${(a[1] + dy * t + ny * off).toFixed(1)}`;
  return `M ${q(t0)} L ${q(t1)}`;
};

export type HandShape = 'relaxed' | 'open' | 'point' | 'fist';
export type Mouth = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'X' | 'smile';

export type HostPose = {
  // arm angles in degrees: 0 = straight down, +90 = towards viewer-right, -90 = viewer-left, 180 = up
  lUpper: number; lFore: number; lHand: number; lShape: HandShape; // viewer-left arm
  rUpper: number; rFore: number; rHand: number; rShape: HandShape; // viewer-right arm
  head: number; // head tilt in degrees around the neck
  headDx: number; headDy: number;
  torso: number; // lean in degrees around the hips
  look: P; // pupil offset, px
  blink: number; // 0 open .. 1 closed
  brow: P; // [left, right] raise in px (negative = up)
  mouth: Mouth;
  turn: number; // head turn -1 (further left) .. 1 (towards camera/right); 0 = reference three-quarter view
  armsFront: boolean; // draw arms over the head
  bodyDy: number;
};

export const NEUTRAL: HostPose = {
  lUpper: -17, lFore: -10, lHand: -4, lShape: 'relaxed',
  rUpper: 22, rFore: -2, rHand: 8, rShape: 'relaxed',
  head: 0, headDx: 0, headDy: 0, torso: 0, look: [0, 0], blink: 0, brow: [0, 0], mouth: 'smile', turn: 0, armsFront: false, bodyDy: 0,
};

const SH_L: P = [160, 706], SH_R: P = [596, 716];
const UP_L = 186, FO_L = 140, UP_R = 188, FO_R = 146;

// ---------- hands (local space: wrist at origin, fingers towards +y; `side` = 1 thumb on +x) ----------
const Hand: React.FC<{shape: HandShape; side: 1 | -1}> = ({shape, side}) => {
  const body =
    shape === 'fist'
      ? 'M -50 -6 C -62 40 -56 92 -30 108 C 0 122 40 112 52 84 C 60 50 56 20 50 -6 Z'
      : 'M -50 -6 C -64 46 -64 100 -52 140 C -48 166 -30 178 -18 166 C -10 186 12 186 18 166 C 30 176 46 162 46 140 C 58 96 56 40 50 -6 Z';
  return (
    <g transform={`scale(${side} 1)`}>
      {shape !== 'fist' && (
        <Form d="M 40 30 C 72 40 86 80 74 116 C 66 134 44 128 44 104 C 44 80 40 60 34 44 Z" fill={C.coral}>
          <path d="M 60 40 L 90 120 L 60 130 Z" fill={C.coralSh} />
        </Form>
      )}
      {shape === 'point' && (
        <Form d="M -20 110 C -24 160 -22 215 -14 238 C -6 252 16 250 20 236 C 26 200 24 150 20 110 Z" fill={C.coral}>
          <path d="M 4 110 L 30 110 L 30 250 L 8 250 Z" fill={C.coralSh} />
        </Form>
      )}
      <Form d={shape === 'point' ? 'M -50 -6 C -62 40 -56 100 -34 124 C 0 140 40 128 52 100 C 60 60 56 24 50 -6 Z' : body} fill={C.coral}>
        <path d="M 14 -10 L 70 -10 L 70 200 L 30 200 C 36 140 30 60 14 -10 Z" fill={C.coralSh} />
        <path d="M -46 10 C -54 60 -48 110 -38 140" stroke={C.coralHi} strokeWidth={10} fill="none" strokeLinecap="round" />
        {shape !== 'fist' && shape !== 'point' && (
          <g stroke={C.line} strokeWidth={8} strokeLinecap="round" fill="none">
            <path d="M -20 104 C -24 130 -22 150 -18 166" />
            <path d="M 14 108 C 16 132 18 150 18 166" />
          </g>
        )}
        {(shape === 'fist' || shape === 'point') && (
          <g stroke={C.line} strokeWidth={8} strokeLinecap="round" fill="none">
            <path d="M -28 84 Q -14 96 0 86" /><path d="M 4 88 Q 18 98 32 84" />
          </g>
        )}
        <rect x={-26} y={34} width={52} height={40} rx={9} fill={C.patch} stroke={C.coralSh} strokeWidth={6} transform="rotate(-6)" />
      </Form>
      {shape === 'open' && (
        <g>
          {[-34, -10, 14, 36].map((x, i) => (
            <Form key={i} d={`M ${x - 13} 120 C ${x - 16} 160 ${x - 14} ${196 + (i === 1 || i === 2 ? 14 : 0)} ${x} ${204 + (i === 1 || i === 2 ? 14 : 0)} C ${x + 14} ${196 + (i === 1 || i === 2 ? 14 : 0)} ${x + 16} 160 ${x + 13} 120 Z`} fill={C.coral} lw={10}>
              <rect x={x + 2} y={110} width={20} height={120} fill={C.coralSh} />
            </Form>
          ))}
          <path d="M -48 118 L 50 118" stroke={C.coral} strokeWidth={16} />
        </g>
      )}
    </g>
  );
};

const Cuff: React.FC = () => (
  <Form d="M -58 -46 C -20 -56 20 -56 58 -46 L 60 6 C 20 16 -20 16 -60 6 Z" fill={C.coral} lw={12}>
    <path d="M 10 -60 L 70 -60 L 70 20 L 22 20 Z" fill={C.coralSh} />
    <g stroke={C.coralSh} strokeWidth={6}><path d="M -34 -50 L -36 10" /><path d="M -10 -52 L -10 12" /><path d="M -50 -46 L -52 6" /></g>
  </Form>
);

// One arm: outline pass for both segments first, then fills, so the elbow never shows a seam.
const Arm: React.FC<{sh: P; up: number; fo: number; hand: number; lu: number; lf: number; shape: HandShape; side: 1 | -1}> = ({sh, up, fo, hand, lu, lf, shape, side}) => {
  const el = along(sh, up, lu);
  const wr = along(el, fo, lf);
  const w = side === -1 ? [168, 152, 118] : [136, 122, 102];
  const dU = capsule(sh, el, w[0], w[1]), dF = capsule(el, wr, w[1], w[2]);
  const outer = side === 1 ? 1 : -1; // which normal side is the body side
  return (
    <g>
      <path d={dU} fill={C.line} stroke={C.line} strokeWidth={LW * 2} strokeLinejoin="round" />
      <path d={dF} fill={C.line} stroke={C.line} strokeWidth={LW * 2} strokeLinejoin="round" />
      <path d={dU} fill={C.jacket} />
      <path d={dF} fill={C.jacket} />
      <path d={offsetLine(sh, el, (w[1] / 2 - 22) * outer, 0.1, 1)} stroke={C.jacketSh} strokeWidth={36} strokeLinecap="round" />
      <path d={offsetLine(el, wr, (w[2] / 2 - 16) * outer, 0, 0.9)} stroke={C.jacketSh} strokeWidth={30} strokeLinecap="round" />
      <path d={offsetLine(sh, el, -(w[1] / 2 - 16) * outer, 0.16, 0.95)} stroke={C.jacketHi} strokeWidth={14} opacity={0.55} strokeLinecap="round" />
      <path d={offsetLine(el, wr, -(w[2] / 2 - 14) * outer, 0.05, 0.85)} stroke={C.jacketHi} strokeWidth={12} opacity={0.55} strokeLinecap="round" />
      {/* elbow folds */}
      <g transform={`translate(${el[0]} ${el[1]}) rotate(${-(up + fo) / 2})`} stroke={C.line} strokeWidth={7} strokeLinecap="round" fill="none">
        <path d={`M ${14 * outer} -16 L ${44 * outer} -30`} /><path d={`M ${10 * outer} 2 L ${46 * outer} -6`} />
      </g>
      {side === -1 && (
        <g>
          <g transform={`translate(${sh[0]} ${sh[1]}) rotate(${-up})`}>
            <rect x={-6} y={-8} width={78} height={66} rx={14} fill="#f1f1f1" stroke={C.line} strokeWidth={9} transform="rotate(-18 30 20)" />
            <rect x={8} y={2} width={52} height={46} rx={9} fill={C.patch} transform="rotate(-18 30 20)" />
          </g>
          <g transform={`translate(${el[0]} ${el[1]}) rotate(${-up})`}>
            <ellipse cx={44} cy={-20} rx={16} ry={52} fill={C.coral} stroke={C.line} strokeWidth={7} />
          </g>
        </g>
      )}
      <g transform={`translate(${wr[0]} ${wr[1]}) rotate(${-fo}) scale(${side === -1 ? 1.14 : 1})`}>
        <g transform={`translate(0 34) rotate(${-hand})`}><Hand shape={shape} side={side} /></g>
        <Cuff />
      </g>
    </g>
  );
};

// ---------- face ----------
export const mouthPath = (m: Mouth): {d: string; open: boolean; teeth?: boolean; tongue?: number} => {
  switch (m) {
    case 'smile': return {d: 'M 210 487 Q 288 524 358 464', open: false};
    case 'X': return {d: 'M 222 492 Q 288 508 350 486', open: false};
    case 'A': return {d: 'M 228 494 Q 288 502 346 492', open: false}; // closed M B P
    case 'B': return {d: 'M 224 478 Q 288 492 352 476 Q 340 512 288 514 Q 236 512 224 478 Z', open: true, teeth: true};
    case 'C': return {d: 'M 222 470 Q 288 486 354 468 Q 346 532 288 536 Q 230 532 222 470 Z', open: true, teeth: true, tongue: 540};
    case 'D': return {d: 'M 216 462 Q 288 480 360 460 Q 354 558 288 562 Q 222 558 216 462 Z', open: true, teeth: true, tongue: 566};
    case 'E': return {d: 'M 240 472 Q 288 462 336 472 Q 340 528 288 532 Q 236 528 240 472 Z', open: true, tongue: 540};
    case 'F': return {d: 'M 262 476 Q 288 466 314 476 Q 320 516 288 520 Q 256 516 262 476 Z', open: true};
    case 'G': return {d: 'M 230 486 Q 288 474 346 486 Q 338 510 288 512 Q 238 510 230 486 Z', open: true, teeth: true}; // F V
  }
};

const Face: React.FC<{pose: HostPose}> = ({pose}) => {
  const [lx, ly] = pose.look;
  const t = pose.turn * 22; // feature slide for a small head turn
  const eyeL = `M 118 352 A 52 74 0 1 1 222 352 A 52 74 0 1 1 118 352 Z`;
  const eyeR = `M 316 354 A 66 78 0 1 1 448 354 A 66 78 0 1 1 316 354 Z`;
  const lid = pose.blink;
  const m = mouthPath(pose.mouth);
  const mid = useUid('hm');
  return (
    <g transform={`translate(${t} 0)`}>
      {/* brows */}
      <path transform={`translate(0 ${pose.brow[0]})`} d="M 118 250 C 112 232 140 212 186 212 C 206 212 216 222 212 233 C 190 237 150 239 132 253 C 126 258 120 256 118 250 Z" fill={C.line} />
      <path transform={`translate(0 ${pose.brow[1]})`} d="M 328 229 C 330 213 370 208 420 214 C 446 220 456 236 451 252 C 447 262 437 260 431 250 C 400 237 360 239 338 241 C 330 241 326 236 328 229 Z" fill={C.line} />
      {lid < 0.85 ? (
        <g>
          <Form d={eyeL} fill="#fbfcff" lw={8}>
            <ellipse cx={170} cy={290} rx={66} ry={36} fill="#c7d4ec" />
            <ellipse cx={186 + lx} cy={352 + ly} rx={31} ry={45} fill={C.line} />
            <ellipse cx={184 + lx} cy={376 + ly} rx={18} ry={15} fill="#1f4763" />
            <circle cx={194 + lx} cy={332 + ly} r={11} fill="#fff" />
            {lid > 0 && <rect x={100} y={260} width={140} height={170 * lid} fill={C.skin} />}
            {lid > 0 && <path d={`M 108 ${262 + 170 * lid} H 232`} stroke={C.line} strokeWidth={11} />}
          </Form>
          <path d="M 116 338 C 122 290 160 268 196 276 C 214 282 224 300 226 322" fill="none" stroke={C.line} strokeWidth={12} strokeLinecap="round" />
          <Form d={eyeR} fill="#fbfcff" lw={8}>
            <ellipse cx={382} cy={288} rx={80} ry={38} fill="#c7d4ec" />
            <ellipse cx={402 + lx} cy={357 + ly} rx={40} ry={49} fill={C.line} />
            <ellipse cx={398 + lx} cy={382 + ly} rx={24} ry={17} fill="#1f4763" />
            <circle cx={404 + lx} cy={334 + ly} r={13} fill="#fff" />
            {lid > 0 && <rect x={300} y={262} width={170} height={176 * lid} fill={C.skin} />}
            {lid > 0 && <path d={`M 306 ${264 + 176 * lid} H 458`} stroke={C.line} strokeWidth={11} />}
          </Form>
          <path d="M 316 338 C 322 290 366 266 408 274 C 432 282 446 302 450 326" fill="none" stroke={C.line} strokeWidth={17} strokeLinecap="round" />
        </g>
      ) : (
        <g fill="none" stroke={C.line} strokeWidth={14} strokeLinecap="round">
          <path d="M 118 372 Q 170 404 224 372" /><path d="M 316 374 Q 382 408 448 374" />
        </g>
      )}
      {/* mouth */}
      {m.open ? (
        <g>
          <clipPath id={mid}><path d={m.d} /></clipPath>
          <path d={m.d} fill="#5b1b26" />
          <g clipPath={`url(#${mid})`}>
            {m.teeth && <rect x={200} y={440} width={180} height={pose.mouth === 'G' ? 58 : 50} fill="#fff" />}
            {m.tongue && <ellipse cx={288} cy={m.tongue} rx={48} ry={26} fill="#e8736b" />}
          </g>
          <path d={m.d} fill="none" stroke={C.line} strokeWidth={11} strokeLinejoin="round" />
        </g>
      ) : (
        <g fill="none" stroke={C.line} strokeLinecap="round">
          <path d={m.d} strokeWidth={12} />
          {pose.mouth === 'smile' && <path d="M 350 458 Q 368 462 372 478" strokeWidth={11} />}
        </g>
      )}
    </g>
  );
};

const Lens: React.FC<{cx: number; cy: number; rx: number; ry: number; rot: number}> = ({cx, cy, rx, ry, rot}) => {
  const id = useUid('hl');
  const k = 0.74;
  return (
    <g transform={`rotate(${rot} ${cx} ${cy})`}>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={C.gold} stroke={C.line} strokeWidth={LW} />
      <path d={`M ${cx - rx * 0.86} ${cy - ry * 0.2} A ${rx * 0.88} ${ry * 0.88} 0 0 1 ${cx + rx * 0.5} ${cy - ry * 0.74}`} stroke={C.goldHi} strokeWidth={10} fill="none" strokeLinecap="round" />
      <path d={`M ${cx - rx * 0.6} ${cy + ry * 0.66} A ${rx * 0.88} ${ry * 0.88} 0 0 0 ${cx + rx * 0.8} ${cy + ry * 0.36}`} stroke={C.goldSh} strokeWidth={10} fill="none" strokeLinecap="round" />
      <clipPath id={id}><ellipse cx={cx} cy={cy} rx={rx * k} ry={ry * k} /></clipPath>
      <ellipse cx={cx} cy={cy} rx={rx * k} ry={ry * k} fill={C.glass} />
      <g clipPath={`url(#${id})`}>
        <ellipse cx={cx + rx * 0.1} cy={cy + ry * 0.5} rx={rx * 0.7} ry={ry * 0.4} fill="#c9762c" />
        <path d={`M ${cx - rx} ${cy + ry * 0.5} L ${cx + rx * 0.1} ${cy - ry} L ${cx + rx * 0.36} ${cy - ry} L ${cx - rx * 0.74} ${cy + ry * 0.5} Z`} fill="#f7e3bf" opacity={0.6} />
        <path d={`M ${cx - rx * 0.5} ${cy + ry * 0.6} L ${cx + rx * 0.6} ${cy - ry} L ${cx + rx * 0.72} ${cy - ry} L ${cx - rx * 0.38} ${cy + ry * 0.6} Z`} fill="#f7e3bf" opacity={0.5} />
      </g>
      <ellipse cx={cx} cy={cy} rx={rx * k} ry={ry * k} fill="none" stroke={C.line} strokeWidth={10} />
    </g>
  );
};

const SKULL = 'M 72 320 L 70 225 C 60 120 150 22 300 8 C 430 0 560 60 620 180 C 640 225 652 265 654 300 C 654 360 632 412 604 446 C 585 484 545 530 480 565 C 430 590 380 600 330 600 C 230 600 120 560 82 480 C 60 430 62 370 72 320 Z';
const GOGGLE_BASE = 'M 68 178 C 58 110 108 40 170 34 C 214 32 240 58 252 86 C 280 80 300 86 312 100 C 330 44 400 14 452 30 C 512 50 534 110 522 162 C 506 218 440 218 390 208 C 350 200 320 182 306 152 C 282 142 262 150 250 166 C 236 206 190 226 150 224 C 104 220 74 206 68 178 Z';

const Head: React.FC<{pose: HostPose}> = ({pose}) => {
  const g = pose.turn * 12; // goggles slide a little less than the face
  return (
    <g transform={`translate(${pose.headDx} ${pose.headDy}) rotate(${pose.head} 340 590)`}>
      {/* ears */}
      <Form d="M 76 288 C 44 270 22 305 28 350 C 34 392 52 412 74 418 Z" fill={C.skin}>
        <path d="M 60 300 C 44 330 46 380 64 404 L 80 410 L 80 290 Z" fill={C.skinSh} />
      </Form>
      {/* skull */}
      <Form d={SKULL} fill={C.skinSh}>
        <path d="M -50 -50 L 470 -50 L 470 28 C 540 100 592 260 590 420 C 545 505 420 562 300 572 C 220 578 140 560 96 524 L -50 524 Z" fill={C.skin} />
        <path d="M 480 520 C 420 566 300 590 200 566 L 200 620 L 520 620 Z" fill={C.skinSh2} opacity={0.55} />
        <path d="M 86 300 C 74 380 86 450 112 500" stroke={C.rim} strokeWidth={16} fill="none" strokeLinecap="round" />
        <path d="M 250 30 C 330 12 420 22 470 46" stroke={C.rim} strokeWidth={14} fill="none" strokeLinecap="round" opacity={0.8} />
        <path d={GOGGLE_BASE} fill={C.skinSh} transform={`translate(${g + 2} 16)`} />
        <path d="M 500 190 L 650 300 L 652 340 L 500 232 Z" fill={C.skinSh} />
      </Form>
      <path d="M 590 306 C 612 270 690 275 702 345 C 708 410 655 455 598 452 C 584 450 574 444 566 430 Z" fill={C.skin} />
      <ellipse cx={650} cy={374} rx={28} ry={54} fill={C.skinSh} transform="rotate(14 650 374)" />
      <path d="M 604 298 C 642 280 686 300 694 344" stroke={C.rim} strokeWidth={11} fill="none" strokeLinecap="round" />
      <path d="M 592 304 C 612 270 690 275 702 345 C 708 410 655 455 598 452 C 584 450 574 444 566 430" fill="none" stroke={C.line} strokeWidth={LW} strokeLinecap="round" />
      <g fill="none" stroke={C.line} strokeWidth={10} strokeLinecap="round">
        <path d="M 600 388 C 612 336 664 318 668 350" /><path d="M 604 390 C 622 376 638 386 630 402 C 626 414 620 420 616 422" />
      </g>
      <Face pose={pose} />
      {/* goggles */}
      <g transform={`translate(${g} 0)`}>
        <Form d="M 496 122 L 540 132 L 654 252 L 652 300 L 628 292 L 496 178 Z" fill={C.leather}>
          <path d="M 500 160 L 650 280 L 650 320 L 500 210 Z" fill={C.leatherSh} />
        </Form>
        <Form d={GOGGLE_BASE} fill={C.leather}>
          <path d="M 60 170 C 120 240 220 230 250 170 C 270 150 296 150 306 160 C 340 220 470 230 530 160 L 530 240 L 60 240 Z" fill={C.leatherSh} />
        </Form>
        <Lens cx={152} cy={128} rx={74} ry={70} rot={-12} />
        <Lens cx={402} cy={120} rx={92} ry={84} rot={-8} />
        <Form d="M 500 134 L 542 148 L 530 206 L 490 192 Z" fill={C.gold} lw={10}>
          <path d="M 520 140 L 546 148 L 534 208 L 510 200 Z" fill={C.goldSh} />
        </Form>
        <circle cx={507} cy={154} r={5} fill={C.line} /><circle cx={501} cy={176} r={5} fill={C.line} />
      </g>
    </g>
  );
};

// ---------- body ----------
const JACKET = 'M 182 620 C 150 650 128 720 124 800 L 124 1040 L 210 1108 L 226 1092 L 226 1076 L 362 1076 L 372 1118 L 572 1088 L 590 1010 C 598 880 580 730 530 650 L 506 586 L 440 598 L 330 598 L 250 598 Z';

const Torso: React.FC = () => (
  <g>
    {/* neck */}
    <path d="M 282 570 L 282 650 L 402 650 L 402 570 Z" fill={C.skinSh2} />
    <Form d={JACKET} fill={C.jacket}>
      <path d="M 470 780 C 520 900 540 1000 556 1110 L 610 1110 L 610 760 Z" fill={C.jacketSh} />
      <path d="M 120 700 L 160 700 L 150 1060 L 120 1040 Z" fill={C.jacketSh} />
      {/* sweater */}
      <path d="M 236 596 L 424 596 L 372 722 L 356 900 L 366 1076 L 226 1076 L 238 900 L 234 720 Z" fill={C.teal} />
      <path d="M 330 700 L 372 722 L 356 900 L 366 1076 L 318 1076 C 330 950 320 820 330 700 Z" fill={C.tealSh} />
      <path d="M 226 1022 L 366 1022 L 366 1076 L 226 1076 Z" fill={C.tealSh} />
      <g stroke={C.teal} strokeWidth={5}>{[250, 276, 302, 328, 350].map((x) => <path key={x} d={`M ${x} 1026 L ${x} 1072`} />)}</g>
      <path d="M 228 1022 L 366 1022" stroke={C.line} strokeWidth={8} />
      <path d="M 262 612 Q 330 672 408 616" stroke={C.tealSh} strokeWidth={26} fill="none" />
      <path d="M 256 628 Q 330 690 412 632" stroke={C.line} strokeWidth={8} fill="none" />
      {/* collar lining */}
      <path d="M 180 610 L 266 614 L 244 706 C 226 672 204 640 180 610 Z" fill={C.coral} stroke={C.line} strokeWidth={9} strokeLinejoin="round" />
      <path d="M 508 566 L 424 600 L 368 706 L 372 730 C 410 690 460 660 520 648 Z" fill={C.coral} stroke={C.line} strokeWidth={9} strokeLinejoin="round" />
      <path d="M 508 566 L 470 584 L 400 690 L 372 730 C 410 690 460 660 520 648 Z" fill={C.coralSh} opacity={0.5} />
      {/* zippers */}
      <path d="M 170 626 C 216 650 240 700 240 760 L 222 1096" stroke={C.line} strokeWidth={24} fill="none" strokeLinecap="round" />
      <path d="M 170 626 C 216 650 240 700 240 760 L 222 1096" stroke="#9fb0cc" strokeWidth={10} fill="none" strokeLinecap="round" />
      <path d="M 506 652 C 430 668 374 700 368 762 L 352 900 L 372 1114" stroke={C.line} strokeWidth={24} fill="none" strokeLinecap="round" />
      <path d="M 506 652 C 430 668 374 700 368 762 L 352 900 L 372 1114" stroke="#9fb0cc" strokeWidth={10} fill="none" strokeLinecap="round" />
      {/* hem bands */}
      <path d="M 436 1072 L 568 1050 L 576 1092 L 442 1116 Z" fill={C.coral} stroke={C.line} strokeWidth={9} />
      <g stroke={C.coralSh} strokeWidth={6}><path d="M 470 1068 L 474 1108" /><path d="M 500 1062 L 504 1104" /><path d="M 534 1058 L 538 1098" /></g>
      <path d="M 122 1028 L 168 1058 L 166 1092 L 122 1062 Z" fill={C.coral} stroke={C.line} strokeWidth={9} />
      {/* pockets */}
      <path d="M 168 910 L 180 930 L 134 994 L 122 976 Z" fill={C.coral} stroke={C.line} strokeWidth={9} strokeLinejoin="round" />
      <path d="M 446 920 L 532 990 L 520 1014 L 432 942 Z" fill={C.coral} stroke={C.line} strokeWidth={9} strokeLinejoin="round" />
      {/* folds */}
      <g stroke={C.line} strokeWidth={7} strokeLinecap="round" fill="none"><path d="M 500 800 Q 520 840 548 850" /><path d="M 160 700 Q 158 730 166 752" /></g>
    </Form>
    {/* name tag */}
    <g transform="rotate(12 186 768)">
      <rect x={160} y={746} width={56} height={44} rx={5} fill="#f1f1f1" stroke={C.line} strokeWidth={8} />
      <rect x={164} y={770} width={48} height={12} fill="#3fb6b6" />
      <rect x={168} y={753} width={28} height={10} rx={5} fill="#b9bcc6" /><circle cx={200} cy={758} r={7} fill={C.coral} />
    </g>
    {/* atom badge */}
    <circle cx={440} cy={766} r={43} fill={C.gold} stroke={C.line} strokeWidth={9} />
    <circle cx={440} cy={766} r={32} fill="#2a4466" stroke={C.goldSh} strokeWidth={4} />
    {[0, 60, 120].map((a) => <ellipse key={a} cx={440} cy={766} rx={25} ry={9} fill="none" stroke="#9fe0ea" strokeWidth={4} transform={`rotate(${a} 440 766)`} />)}
    <circle cx={440} cy={766} r={5} fill={C.coral} />
    <rect x={208} y={1072} width={14} height={30} rx={3} fill="#9fb0cc" stroke={C.line} strokeWidth={6} />
  </g>
);

const Legs: React.FC = () => (
  <g>
    <Form d="M 330 1090 L 562 1090 L 566 1300 C 580 1380 590 1470 592 1544 L 426 1562 C 410 1500 400 1440 394 1380 C 380 1300 350 1200 330 1140 Z" fill={C.jeans}>
      <path d="M 500 1080 C 520 1250 540 1400 560 1570 L 620 1570 L 600 1080 Z" fill={C.jeansSh} />
      <path d="M 330 1100 L 420 1100 C 400 1140 380 1150 340 1150 Z" fill={C.jeansSh} />
      <path d="M 410 1380 C 420 1440 430 1500 440 1560" stroke={C.jeansHi} strokeWidth={14} fill="none" opacity={0.8} />
      <g stroke={C.line} strokeWidth={7} strokeLinecap="round" fill="none"><path d="M 426 1338 Q 450 1368 476 1374" /><path d="M 452 1480 Q 490 1490 528 1476" /><path d="M 454 1518 Q 500 1508 540 1512" /></g>
    </Form>
    <Form d="M 150 1090 L 332 1090 L 330 1300 C 322 1340 332 1400 330 1440 C 334 1480 326 1500 328 1538 L 160 1532 C 150 1500 168 1470 162 1430 C 165 1380 152 1330 152 1290 Z" fill={C.jeans}>
      <path d="M 286 1080 L 340 1080 L 340 1550 L 296 1550 C 300 1400 280 1250 286 1080 Z" fill={C.jeansSh} />
      <path d="M 166 1100 C 160 1240 172 1380 176 1520" stroke={C.jeansHi} strokeWidth={14} fill="none" opacity={0.8} />
      <g stroke={C.line} strokeWidth={7} strokeLinecap="round" fill="none"><path d="M 196 1462 Q 226 1474 256 1492" /><path d="M 280 1326 Q 296 1340 290 1362" /></g>
    </Form>
    {/* shoes */}
    <Form d="M 60 1622 C 48 1572 110 1548 160 1532 C 200 1504 262 1520 324 1540 L 322 1606 C 250 1642 150 1658 70 1652 C 54 1648 54 1634 60 1622 Z" fill={C.jacket}>
      <path d="M 140 1540 C 190 1512 252 1524 330 1540 L 330 1604 L 204 1622 C 196 1584 172 1556 140 1540 Z" fill="#e2604f" />
      <path d="M 250 1520 L 330 1540 L 330 1600 L 282 1606 Z" fill={C.coralSh} opacity={0.6} />
      <path d="M 52 1612 C 110 1598 112 1632 204 1626 L 330 1594 L 330 1670 L 52 1670 Z" fill="#f08070" />
      <path d="M 60 1614 C 110 1600 114 1634 204 1628 L 324 1596" stroke={C.line} strokeWidth={9} fill="none" />
      <path d="M 140 1544 C 180 1552 200 1584 204 1622" stroke={C.line} strokeWidth={9} fill="none" />
      <path d="M 150 1538 C 176 1530 204 1540 216 1556" stroke="#f4a08c" strokeWidth={16} fill="none" strokeLinecap="round" />
    </Form>
    <Form d="M 430 1562 C 420 1600 424 1650 430 1670 C 470 1702 570 1702 608 1670 C 616 1620 600 1580 586 1552 C 540 1532 470 1536 430 1562 Z" fill={C.jacket}>
      <path d="M 430 1556 C 470 1536 550 1536 590 1552 L 600 1612 C 560 1588 470 1590 432 1630 Z" fill="#e2604f" />
      <path d="M 424 1650 C 450 1638 480 1666 500 1656 C 520 1648 590 1646 612 1638 L 612 1710 L 424 1710 Z" fill="#f08070" />
      <path d="M 430 1650 C 452 1640 480 1666 500 1656 C 520 1648 590 1646 608 1640" stroke={C.line} strokeWidth={9} fill="none" />
      <path d="M 434 1630 C 470 1590 560 1588 600 1612" stroke={C.line} strokeWidth={9} fill="none" />
      <path d="M 468 1556 Q 510 1546 552 1556" stroke="#f4a08c" strokeWidth={16} fill="none" strokeLinecap="round" />
      <path d="M 472 1582 Q 510 1572 548 1580" stroke="#f4a08c" strokeWidth={14} fill="none" strokeLinecap="round" />
    </Form>
  </g>
);

export const HostRig: React.FC<{pose?: Partial<HostPose>}> = ({pose: p}) => {
  const pose = {...NEUTRAL, ...p};
  const arms = (
    <g>
      <Arm sh={SH_R} up={pose.rUpper} fo={pose.rFore} hand={pose.rHand} lu={UP_R} lf={FO_R} shape={pose.rShape} side={-1} />
      <Arm sh={SH_L} up={pose.lUpper} fo={pose.lFore} hand={pose.lHand} lu={UP_L} lf={FO_L} shape={pose.lShape} side={1} />
    </g>
  );
  return (
    <g transform={`translate(0 ${pose.bodyDy})`}>
      <Legs />
      <g transform={`rotate(${pose.torso} 340 1090)`}>
        <Torso />
        {!pose.armsFront && arms}
        <Head pose={pose} />
        {pose.armsFront && arms}
      </g>
    </g>
  );
};
