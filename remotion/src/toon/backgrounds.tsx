import React from 'react';
import {Blur, Glow, INK, Inked, LinGrad, Soft, useUid} from './ink';

// Painted backgrounds: gradients, light sources, softer and thinner lines than the characters,
// plus a depth-of-field blur so the character reads first.

export const StudyNight: React.FC = () => {
  const w = useUid('wall');
  const d = useUid('desk');
  return (
    <g>
      <defs>
        <LinGrad id={w} stops={[[0, '#1b1840'], [0.6, '#2c2560'], [1, '#3a2a5e']]} />
        <LinGrad id={d} stops={[[0, '#7a4a2e'], [1, '#4a2a1c']]} />
      </defs>
      <rect width={1080} height={1920} fill={`url(#${w})`} />
      <Blur amount={3}>
        {/* window with moon */}
        <rect x={110} y={300} width={360} height={470} rx={18} fill="#0f2a55" stroke="#120f22" strokeWidth={14} />
        <Glow cx={360} cy={420} r={260} color="#9fd2ff" opacity={0.5} />
        <circle cx={360} cy={420} r={58} fill="#f4f1d0" />
        <circle cx={382} cy={404} r={52} fill="#0f2a55" />
        {[[180, 360], [230, 600], [420, 650], [300, 520]].map(([x, y], i) => (
          <circle key={i} cx={x} cy={y} r={4} fill="#fff" opacity={0.8} />
        ))}
        <path d="M 290 300 L 290 770 M 110 535 L 470 535" stroke="#120f22" strokeWidth={12} />
        {/* curtain */}
        <path d="M 60 260 C 120 420 70 640 120 820 L 40 820 L 40 260 Z" fill="#6b2d5c" />
        <path d="M 520 260 C 470 420 520 640 480 820 L 560 820 L 560 260 Z" fill="#6b2d5c" />
        {/* shelf with books */}
        <rect x={640} y={520} width={380} height={22} fill="#4a2a3c" />
        {[['#c8463c', 60], ['#3f8f6b', 44], ['#e0b04a', 52], ['#4a6fc0', 40], ['#9a4ab0', 56], ['#c8463c', 38]].map(([c, w2], i, arr) => {
          const x0 = 660 + arr.slice(0, i).reduce((s, a) => s + (a[1] as number) + 6, 0);
          return <rect key={i} x={x0} y={520 - 150 + (i % 2) * 18} width={w2 as number} height={150 - (i % 2) * 18} rx={4} fill={c as string} opacity={0.8} />;
        })}
      </Blur>
      {/* lamp glow on the right */}
      <Glow cx={900} cy={1220} r={720} color="#ffb35c" opacity={0.55} />
      {/* desk */}
      <rect x={0} y={1500} width={1080} height={420} fill={`url(#${d})`} />
      <rect x={0} y={1490} width={1080} height={26} fill="#9a6440" />
      <Soft cx={760} cy={1560} rx={360} ry={40} fill="#ffcf8a" opacity={0.35} blur={20} />
      {/* desk lamp */}
      <g>
        <Inked shape={(p) => <ellipse cx={930} cy={1494} rx={80} ry={18} {...(p as any)} />} fill="#3a3550" lw={7} />
        <path d="M 930 1490 L 880 1240 L 990 1100" fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" strokeLinejoin="round" />
        <path d="M 930 1490 L 880 1240 L 990 1100" fill="none" stroke="#4a4466" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
        <polygon points="905,1150 1015,1205 1060,1494 780,1494" fill="#ffe2a0" opacity={0.18} />
        <Glow cx={958} cy={1185} r={170} color="#fff0c0" opacity={0.95} />
        <Inked shape={(p) => <path d="M 935 1050 C 990 1060 1050 1100 1065 1135 L 1010 1205 C 980 1170 930 1150 895 1150 Z" {...(p as any)} />} fill="#d95a4a" lw={7}>
          <path d="M 1065 1135 L 1010 1205 C 1000 1170 1000 1120 1040 1095 Z" fill="#a63a2d" />
        </Inked>
        <ellipse cx={952} cy={1178} rx={60} ry={22} transform="rotate(33 952 1178)" fill="#fff6d8" stroke={INK} strokeWidth={6} />
      </g>
    </g>
  );
};

export const Underwater: React.FC = () => {
  const g = useUid('water');
  return (
    <g>
      <defs>
        <LinGrad id={g} stops={[[0, '#5fd3d8'], [0.45, '#1f86a8'], [1, '#0c3a66']]} />
      </defs>
      <rect width={1080} height={1920} fill={`url(#${g})`} />
      <Blur amount={14}>
        {[[200, 0.18], [430, 0.12], [640, 0.2], [880, 0.1]].map(([x, o], i) => (
          <polygon key={i} points={`${x - 40},0 ${x + 60},0 ${x + 260},1500 ${x - 120},1500`} fill="#e8ffff" opacity={o} />
        ))}
      </Blur>
      <Blur amount={4}>
        {/* far plants */}
        {[90, 260, 780, 960].map((x, i) => (
          <path key={i} d={`M ${x} 1920 C ${x - 40} 1700 ${x + 50} 1560 ${x} ${1380 + i * 30} C ${x + 30} 1560 ${x + 40} 1720 ${x + 40} 1920 Z`} fill="#0f5a5a" opacity={0.8} />
        ))}
      </Blur>
      {/* sand */}
      <path d="M 0 1680 C 260 1630 520 1700 760 1660 C 900 1640 1000 1650 1080 1670 L 1080 1920 L 0 1920 Z" fill="#c9a56a" />
      <path d="M 0 1740 C 300 1700 600 1770 1080 1730 L 1080 1920 L 0 1920 Z" fill="#a9844f" />
      {/* near weed */}
      <Inked shape={(p) => <path d="M 60 1920 C 20 1700 120 1560 70 1400 C 140 1540 150 1720 130 1920 Z" {...(p as any)} />} fill="#2f9a6a" lw={8}>
        <path d="M 100 1920 C 120 1700 110 1560 70 1400 L 160 1400 L 160 1920 Z" fill="#1f7350" />
      </Inked>
      {/* bubbles */}
      {[[860, 400, 16], [900, 330, 10], [840, 260, 7], [230, 700, 12], [260, 610, 8]].map(([x, y, r], i) => (
        <g key={i}>
          <circle cx={x} cy={y} r={r} fill="none" stroke="#e8ffff" strokeWidth={4} opacity={0.8} />
          <circle cx={x - r * 0.35} cy={y - r * 0.35} r={r * 0.25} fill="#fff" />
        </g>
      ))}
    </g>
  );
};

export const ParisDusk: React.FC = () => {
  const sky = useUid('sky');
  return (
    <g>
      <defs>
        <LinGrad id={sky} stops={[[0, '#3b2a6b'], [0.45, '#c45a6a'], [0.75, '#f2a45a'], [1, '#f7c87a']]} />
      </defs>
      <rect width={1080} height={1920} fill={`url(#${sky})`} />
      <Glow cx={540} cy={1050} r={600} color="#ffd38a" opacity={0.6} />
      <Blur amount={3}>
        {/* far cathedral towers (simplified, flat-topped) */}
        <g fill="#5a3a6a">
          <rect x={300} y={640} width={150} height={500} />
          <rect x={610} y={640} width={150} height={500} />
          <rect x={440} y={820} width={180} height={320} />
          <circle cx={530} cy={900} r={56} fill="#7a4a7a" />
          <rect x={286} y={620} width={178} height={24} />
          <rect x={596} y={620} width={178} height={24} />
          <path d="M 700 640 L 700 470 L 716 470 L 716 640 Z" />
        </g>
        {/* rooftops */}
        <path d="M 0 1180 L 0 1000 L 120 1000 L 160 940 L 260 940 L 300 1010 L 300 1180 Z" fill="#462a52" />
        <path d="M 760 1180 L 760 980 L 850 980 L 880 920 L 980 920 L 1080 990 L 1080 1180 Z" fill="#462a52" />
        {[[60, 1060], [200, 1040], [820, 1040], [960, 1020]].map(([x, y], i) => (
          <rect key={i} x={x} y={y} width={36} height={52} fill="#ffcf7a" opacity={0.85} />
        ))}
      </Blur>
      {/* street */}
      <rect x={0} y={1180} width={1080} height={740} fill="#5e4466" />
      <path d="M 0 1180 L 1080 1180 L 1080 1240 L 0 1240 Z" fill="#7a5a7a" />
      {Array.from({length: 7}).map((_, r) =>
        Array.from({length: 9}).map((__, c) => (
          <ellipse key={`${r}-${c}`} cx={c * 130 + (r % 2) * 65} cy={1300 + r * 90} rx={52} ry={18} fill="#6b4f73" />
        )),
      )}
      {/* gas lamp */}
      <g>
        <path d="M 150 1660 L 150 1020" stroke={INK} strokeWidth={22} />
        <path d="M 150 1660 L 150 1020" stroke="#2c2438" strokeWidth={10} />
        <Inked shape={(p) => <path d="M 110 960 L 190 960 L 176 1030 L 124 1030 Z" {...(p as any)} />} fill="#ffe7a8" lw={7} />
        <Glow cx={150} cy={995} r={220} color="#ffd27a" opacity={0.85} />
      </g>
    </g>
  );
};

// 1860s zoology lab, built as depth layers for a 2.5D camera move:
// far wall (blurred), window light beam, table + tank (sharp), foreground jars (very blurred).
export const LabLayers: React.FC<{layer: 'back' | 'mid' | 'front'; children?: React.ReactNode}> = ({layer, children}) => {
  const wall = useUid('lwall');
  const beam = useUid('beam');
  const wood = useUid('wood');
  if (layer === 'back') {
    return (
      <g>
        <defs>
          <LinGrad id={wall} stops={[[0, '#4a3a33'], [0.5, '#6e5546'], [1, '#3a2c27']]} />
          <LinGrad id={beam} stops={[[0, '#fff1c8'], [1, '#fff1c8']]} />
        </defs>
        <rect width={1080} height={1920} fill={`url(#${wall})`} />
        <Blur amount={5}>
          {/* tall arched window */}
          <path d="M 120 1100 L 120 420 Q 120 260 290 260 Q 460 260 460 420 L 460 1100 Z" fill="#cfe0e8" stroke="#2a1f1a" strokeWidth={18} />
          <path d="M 290 260 L 290 1100 M 120 640 L 460 640 M 120 880 L 460 880" stroke="#2a1f1a" strokeWidth={12} />
          {/* shelves of specimen jars */}
          {[520, 760].map((sy) => (
            <g key={sy}>
              <rect x={600} y={sy} width={440} height={18} fill="#2e211b" />
              {[0, 1, 2, 3, 4].map((i) => (
                <g key={i}>
                  <rect x={620 + i * 84} y={sy - 120 + (i % 2) * 20} width={66} height={120 - (i % 2) * 20} rx={10} fill={['#a7c4a0', '#c9b27a', '#9fb9c4', '#b8a37a', '#a3b896'][i]} opacity={0.75} />
                  <rect x={626 + i * 84} y={sy - 130 + (i % 2) * 20} width={54} height={14} rx={3} fill="#5a463a" />
                </g>
              ))}
            </g>
          ))}
        </Blur>
        <Glow cx={290} cy={600} r={520} color="#ffe6b0" opacity={0.5} />
        <polygon points="140,420 460,420 900,1700 300,1700" fill={`url(#${beam})`} opacity={0.12} />
      </g>
    );
  }
  if (layer === 'mid') {
    return (
      <g>
        <defs>
          <LinGrad id={wood} stops={[[0, '#7a4e30'], [1, '#4a2e1c']]} />
        </defs>
        {/* table */}
        <rect x={-20} y={1380} width={1120} height={560} fill={`url(#${wood})`} stroke={INK} strokeWidth={9} />
        <rect x={-20} y={1380} width={1120} height={30} fill="#9a6a44" stroke={INK} strokeWidth={9} />
        {/* glass tank */}
        <Inked shape={(p) => <rect x={110} y={1040} width={560} height={350} rx={14} {...(p as any)} />} fill="#5f9aa0" lw={10}>
          <rect x={110} y={1040} width={560} height={60} fill="#a9d6d8" />
          <rect x={110} y={1330} width={560} height={60} fill="#8a7550" />
          {children}
          <rect x={140} y={1060} width={22} height={300} rx={11} fill="#fff" opacity={0.35} />
          <rect x={600} y={1060} width={60} height={320} fill="#1f4a52" opacity={0.3} />
        </Inked>
        <rect x={96} y={1028} width={588} height={22} rx={6} fill="#5a463a" stroke={INK} strokeWidth={8} />
        {/* notebook and quill */}
        <Inked shape={(p) => <path d="M 700 1430 L 960 1410 L 990 1520 L 720 1550 Z" {...(p as any)} />} fill="#efe4c8" lw={8}>
          {[1450, 1475, 1500].map((ly) => <path key={ly} d={`M 740 ${ly + 10} L 950 ${ly - 8}`} stroke="#8a7a60" strokeWidth={4} />)}
        </Inked>
      </g>
    );
  }
  return (
    <Blur amount={16}>
      <rect x={-60} y={1480} width={260} height={460} rx={60} fill="#3f6a5a" opacity={0.95} />
      <rect x={-40} y={1440} width={220} height={60} rx={20} fill="#2a1f1a" />
      <rect x={880} y={1560} width={240} height={380} rx={50} fill="#7a5a3a" opacity={0.95} />
    </Blur>
  );
};
