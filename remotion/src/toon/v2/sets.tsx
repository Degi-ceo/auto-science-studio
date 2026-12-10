import React from 'react';
import {Img, staticFile} from 'remotion';
import {INK, LW} from './style';
import {useUid} from './rig';

// Sets. Colour key: warm browns for rooms, teal for water, one red accent.
// The host's world is his evidence board: real sources hang on it as physical prints.

export const BOARD_W = 2300;

const HAND = 'Caveat, cursive';

const Tag: React.FC<{x: number; y: number; w: number; rot?: number; lines: string[]; size?: number}> = ({x, y, w, rot = 0, lines, size = 44}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x={6} y={8} width={w} height={lines.length * size * 1.05 + 30} fill="#000" opacity={0.25} />
    <rect width={w} height={lines.length * size * 1.05 + 30} fill="#f7efd9" stroke={INK} strokeWidth={LW.detail} />
    {lines.map((l, i) => (
      <text key={i} x={w / 2} y={size * 0.95 + i * size * 1.05 + 8} textAnchor="middle" fontFamily={HAND} fontWeight={700} fontSize={size} fill={INK}>{l}</text>
    ))}
    <circle cx={w / 2} cy={2} r={11} fill="#d2503c" stroke={INK} strokeWidth={LW.detail} />
    <circle cx={w / 2 - 3} cy={-1} r={3.5} fill="#fff" opacity={0.7} />
  </g>
);

const Tape: React.FC<{x: number; y: number; rot: number}> = ({x, y, rot}) => (
  <rect x={-46} y={-17} width={92} height={34} transform={`translate(${x} ${y}) rotate(${rot})`} fill="#ead9a0" opacity={0.85} stroke={INK} strokeWidth={2.5} strokeOpacity={0.5} />
);

const printStyle = (left: number, top: number, w: number, h: number, rot: number): React.CSSProperties => ({
  position: 'absolute', left, top, width: w, height: h, transform: `rotate(${rot}deg)`,
  border: '22px solid #f8f2e4', outline: `5px solid ${INK}`, boxShadow: '14px 20px 0 rgba(0,0,0,0.28)', boxSizing: 'content-box', background: '#efe6d2',
});

// The evidence board, in world coordinates (BOARD_W x 1920). `over` is drawn on top in the same space.
export const Board: React.FC<{over?: React.ReactNode}> = ({over}) => {
  const cork = useUid('cork');
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: BOARD_W, height: 1920}}>
      <svg width={BOARD_W} height={1920} style={{position: 'absolute', overflow: 'visible'}}>
        <filter id={cork} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves={3} seed={4} />
          <feColorMatrix values="0 0 0 0 0.30  0 0 0 0 0.18  0 0 0 0 0.08  0 0 0 -1.7 1.05" />
        </filter>
        <rect width={BOARD_W} height={1920} fill="#b88a55" />
        <rect width={BOARD_W} height={1920} filter={`url(#${cork})`} opacity={0.55} />
        <rect y={-400} width={BOARD_W} height={550} fill="#5a3b26" />
        <path d={`M 0 150 L ${BOARD_W} 150`} stroke={INK} strokeWidth={LW.contour} />
        <path d={`M 0 60 L ${BOARD_W} 60`} stroke="#7a5236" strokeWidth={10} />
        {/* dressing: notes, a map scrap, string */}
        <g transform="translate(1120 250) rotate(4)">
          <rect x={6} y={8} width={230} height={230} fill="#000" opacity={0.22} />
          <rect width={230} height={230} fill="#f2d66b" stroke={INK} strokeWidth={LW.detail} />
          <text x={115} y={96} textAnchor="middle" fontFamily={HAND} fontWeight={700} fontSize={54} fill={INK}>larva</text>
          <text x={115} y={160} textAnchor="middle" fontFamily={HAND} fontWeight={700} fontSize={54} fill={INK}>or adult?</text>
        </g>
        <g transform="translate(150 1240) rotate(-5)">
          <rect x={6} y={8} width={240} height={170} fill="#000" opacity={0.22} />
          <rect width={240} height={170} fill="#cfe3d6" stroke={INK} strokeWidth={LW.detail} />
          <text x={120} y={74} textAnchor="middle" fontFamily={HAND} fontWeight={700} fontSize={50} fill={INK}>Paris</text>
          <text x={120} y={132} textAnchor="middle" fontFamily={HAND} fontWeight={700} fontSize={50} fill={INK}>1864–65</text>
        </g>
        <path d="M 760 236 Q 1010 330 1236 300 Q 1500 280 1660 500" fill="none" stroke="#000" strokeWidth={6} opacity={0.2} transform="translate(5 9)" />
        <path d="M 760 236 Q 1010 330 1236 300 Q 1500 280 1660 500" fill="none" stroke="#c63b2f" strokeWidth={6} strokeLinecap="round" />
      </svg>
      <Img src={staticFile('assets/b03.jpg')} style={{...printStyle(420, 250, 620, 900, -3), objectFit: 'cover', objectPosition: '50% 12%', filter: 'sepia(0.25) contrast(1.05)'}} />
      <Img src={staticFile('assets/b03s3.jpg')} style={{...printStyle(1250, 520, 820, 330, 2), objectFit: 'contain'}} />
      <svg width={BOARD_W} height={1920} style={{position: 'absolute', overflow: 'visible'}}>
        <Tape x={470} y={262} rot={-38} />
        <Tape x={1050} y={236} rot={32} />
        <Tape x={1290} y={520} rot={-30} />
        <Tape x={2110} y={556} rot={36} />
        <Tag x={400} y={1080} w={500} rot={-2} lines={['Auguste Duméril', 'zoologist · Paris']} size={56} />
        <Tag x={1560} y={905} w={540} rot={1.5} lines={['“Erpétologie générale”', 'the reference book']} size={48} />
        {over}
      </svg>
    </div>
  );
};

// Desk in front of the board (screen space): hides the host's feet and fills the lower frame.
export const Desk: React.FC = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute'}}>
    <rect x={-10} y={1560} width={1100} height={380} fill="#6b452b" />
    <rect x={-10} y={1560} width={1100} height={44} fill="#8a5c39" />
    <path d="M -10 1560 L 1090 1560 M -10 1604 L 1090 1604" stroke={INK} strokeWidth={LW.contour} />
    <path d="M 60 1700 Q 300 1680 520 1704 M 600 1790 Q 800 1770 1040 1796" fill="none" stroke="#573620" strokeWidth={LW.inner} strokeLinecap="round" />
    {/* books */}
    <g stroke={INK} strokeWidth={LW.inner} strokeLinejoin="round">
      <rect x={40} y={1500} width={250} height={62} rx={6} fill="#3f6f7c" />
      <rect x={60} y={1444} width={220} height={58} rx={6} fill="#b6503c" />
      <rect x={52} y={1512} width={34} height={38} fill="#e6d9b8" />
      <rect x={76} y={1456} width={30} height={34} fill="#e6d9b8" />
    </g>
    {/* specimen jar */}
    <g stroke={INK} strokeWidth={LW.inner}>
      <rect x={900} y={1404} width={120} height={160} rx={22} fill="#9fd0cf" />
      <rect x={900} y={1404} width={120} height={36} fill="#d5eeee" stroke="none" />
      <rect x={900} y={1404} width={120} height={160} rx={22} fill="none" />
      <rect x={890} y={1380} width={140} height={32} rx={8} fill="#7a5236" />
      <rect x={916} y={1426} width={14} height={110} rx={7} fill="#fff" opacity={0.6} stroke="none" />
    </g>
  </svg>
);

const Jar: React.FC<{x: number; y: number; w: number; h: number; c: string}> = ({x, y, w, h, c}) => (
  <g stroke={INK} strokeWidth={LW.detail} opacity={0.92}>
    <rect x={x} y={y - h} width={w} height={h} rx={w * 0.18} fill={c} />
    <rect x={x + w * 0.12} y={y - h * 0.62} width={w * 0.76} height={h * 0.34} fill="#f2e8cf" />
    <rect x={x - 3} y={y - h - 14} width={w + 6} height={18} rx={5} fill="#5a3f2c" />
    <rect x={x + w * 0.12} y={y - h + 8} width={w * 0.12} height={h * 0.3} rx={3} fill="#fff" opacity={0.6} stroke="none" />
  </g>
);

// Zoology lab, 1860s. `tank` is drawn inside the water of the glass tank.
export const Lab: React.FC<{tank?: React.ReactNode; dim?: number}> = ({tank, dim = 0}) => {
  const wall = useUid('wall');
  const glass = useUid('glass');
  const water = useUid('water');
  const clip = useUid('tank');
  return (
    <g>
      <defs>
        <linearGradient id={wall} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#8a6c55" />
          <stop offset="1" stopColor="#5a4336" />
        </linearGradient>
        <linearGradient id={glass} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f7edc9" />
          <stop offset="1" stopColor="#c9dbd6" />
        </linearGradient>
        <linearGradient id={water} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#79c0c4" />
          <stop offset="1" stopColor="#2f7f95" />
        </linearGradient>
        <clipPath id={clip}>
          <rect x={84} y={960} width={560} height={366} />
        </clipPath>
      </defs>
      <rect x={-200} y={0} width={1480} height={1920} fill={`url(#${wall})`} />
      {/* wainscot */}
      <rect x={-200} y={1180} width={1480} height={420} fill="#4a362b" />
      <path d="M -200 1180 L 1280 1180" stroke={INK} strokeWidth={LW.inner} />
      {[-120, 180, 480, 780, 1080].map((px) => (
        <rect key={px} x={px} y={1220} width={250} height={330} rx={6} fill="none" stroke="#3a2a21" strokeWidth={LW.inner} />
      ))}
      {/* arched window */}
      <path d="M 96 1080 L 96 430 Q 96 250 284 250 Q 472 250 472 430 L 472 1080 Z" fill={`url(#${glass})`} stroke={INK} strokeWidth={LW.contour} strokeLinejoin="round" />
      <path d="M 284 250 L 284 1080 M 96 470 L 472 470 M 96 680 L 472 680 M 96 880 L 472 880" stroke="#4a362b" strokeWidth={14} />
      <path d="M 284 250 L 284 1080 M 96 470 L 472 470 M 96 680 L 472 680 M 96 880 L 472 880" stroke={INK} strokeWidth={3} opacity={0.5} />
      <rect x={70} y={1076} width={428} height={34} rx={6} fill="#6a4a36" stroke={INK} strokeWidth={LW.inner} />
      <polygon points="110,440 470,440 980,1920 320,1920" fill="#fff2c4" opacity={0.13} />
      {/* shelves with specimen jars */}
      {[560, 840].map((sy, r) => (
        <g key={sy}>
          <rect x={560} y={sy} width={560} height={24} fill="#5a3f2c" stroke={INK} strokeWidth={LW.inner} />
          <path d={`M 600 ${sy + 24} l 0 40 l 40 -40 M 1040 ${sy + 24} l 0 40 l -40 -40`} fill="none" stroke={INK} strokeWidth={LW.inner} strokeLinejoin="round" />
          {(r === 0
            ? [[590, 70, 150, '#a9c6a0'], [676, 90, 190, '#c9b27a'], [786, 64, 120, '#9fc0cc'], [868, 84, 170, '#b7a880'], [972, 70, 140, '#a3bb96']]
            : [[600, 96, 170, '#9fc0cc'], [716, 66, 130, '#c9b27a'], [800, 80, 200, '#a9c6a0'], [900, 64, 110, '#b7a880'], [980, 84, 160, '#9fc0cc']]
          ).map(([jx, jw, jh, jc], i) => <Jar key={i} x={jx as number} y={sy} w={jw as number} h={jh as number} c={jc as string} />)}
        </g>
      ))}
      {/* floor */}
      <rect x={-200} y={1600} width={1480} height={900} fill="#3a2a22" />
      <path d="M -200 1600 L 1280 1600" stroke={INK} strokeWidth={LW.contour} />
      {[1680, 1780, 1880, 1980, 2080].map((fy) => <path key={fy} d={`M -200 ${fy} L 1280 ${fy}`} stroke="#2a1d17" strokeWidth={LW.inner} />)}
      {/* table */}
      <rect x={60} y={1400} width={50} height={300} fill="#4a2f1e" stroke={INK} strokeWidth={LW.inner} />
      <rect x={620} y={1400} width={50} height={300} fill="#3c2517" stroke={INK} strokeWidth={LW.inner} />
      <rect x={10} y={1330} width={720} height={84} rx={8} fill="#7a4e30" stroke={INK} strokeWidth={LW.contour} />
      <rect x={10} y={1330} width={720} height={26} rx={8} fill="#9a6a44" />
      <path d="M 10 1356 L 730 1356" stroke={INK} strokeWidth={LW.detail} opacity={0.6} />
      {/* tank */}
      <rect x={84} y={960} width={560} height={366} fill={`url(#${water})`} />
      <g clipPath={`url(#${clip})`}>
        <rect x={84} y={960} width={560} height={46} fill="#c2e6e4" opacity={0.8} />
        <path d="M 84 1290 Q 200 1262 330 1286 Q 470 1306 644 1276 L 644 1330 L 84 1330 Z" fill="#b59a66" />
        <path d="M 84 1310 Q 260 1290 420 1310 Q 540 1322 644 1300 L 644 1330 L 84 1330 Z" fill="#8f7648" />
        <path d="M 560 1300 C 540 1200 590 1140 566 1050 C 610 1130 610 1220 596 1300 Z" fill="#3c8f62" stroke={INK} strokeWidth={LW.detail} />
        <path d="M 600 1300 C 610 1230 640 1200 626 1140 C 652 1200 646 1260 632 1300 Z" fill="#2f7350" stroke={INK} strokeWidth={LW.detail} />
        {tank}
        <rect x={104} y={980} width={20} height={320} rx={10} fill="#fff" opacity={0.35} />
        <rect x={136} y={980} width={8} height={220} rx={4} fill="#fff" opacity={0.25} />
      </g>
      <rect x={84} y={960} width={560} height={366} fill="none" stroke={INK} strokeWidth={LW.contour} />
      <rect x={72} y={940} width={584} height={28} rx={6} fill="#5a3f2c" stroke={INK} strokeWidth={LW.inner} />
      <rect x={72} y={1318} width={584} height={20} rx={5} fill="#5a3f2c" stroke={INK} strokeWidth={LW.inner} />
      {dim > 0 && <rect x={-200} y={0} width={1480} height={1920} fill="#1a120e" opacity={dim} />}
    </g>
  );
};

// Open water, for the view through the magnifier.
export const Water: React.FC<{frame: number}> = ({frame}) => {
  const g = useUid('deep');
  return (
    <g>
      <defs>
        <linearGradient id={g} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#7cc6c8" />
          <stop offset="0.5" stopColor="#2f7f95" />
          <stop offset="1" stopColor="#173f5c" />
        </linearGradient>
      </defs>
      <rect x={-300} y={-200} width={1700} height={2400} fill={`url(#${g})`} />
      {[[160, 0.14], [420, 0.1], [700, 0.16], [930, 0.08]].map(([x, o], i) => (
        <polygon key={i} points={`${x - 60},-200 ${x + 70},-200 ${x + 330 + Math.sin(frame / 30 + i) * 20},2000 ${x - 160 + Math.sin(frame / 30 + i) * 20},2000`} fill="#eaffff" opacity={o} />
      ))}
      {[[200, 1500, 12], [260, 1100, 8], [860, 1300, 14], [920, 700, 9], [140, 500, 10], [760, 300, 7]].map(([x, y, r], i) => {
        const yy = ((y - frame * (1.5 + i * 0.4)) % 2000 + 2000) % 2000;
        return (
          <g key={i} transform={`translate(${x + Math.sin(frame / 12 + i) * 10} ${yy})`}>
            <circle r={r} fill="none" stroke="#eaffff" strokeWidth={4} opacity={0.8} />
            <circle cx={-r * 0.35} cy={-r * 0.35} r={r * 0.25} fill="#fff" />
          </g>
        );
      })}
    </g>
  );
};
