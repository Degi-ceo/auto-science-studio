import React from 'react';
import {Img, staticFile} from 'remotion';

// The channel host as pre-drawn sprites (art: owner's Gemini pack, cut by studio/chroma.py).
// Poses are swapped whole; the face overlay (mouth shapes, blink) exists for poses listed in FACE.

export type HostPose =
  | 'stand' | 'point' | 'walk' | 'crossed' | 'shock_full'
  | 'present' | 'gasp' | 'think' | 'idea' | 'worried' | 'hmm' | 'facepalm' | 'smug' | 'laugh';

const SIZE: Record<HostPose, [number, number]> = {
  stand: [751, 1700], point: [960, 1700], walk: [974, 1700], crossed: [694, 1700], shock_full: [1122, 1700],
  present: [1408, 1700], gasp: [1099, 1700], think: [1016, 1700], idea: [1297, 1700], worried: [1019, 1700],
  hmm: [1030, 1700], facepalm: [1075, 1700], smug: [916, 1700], laugh: [1009, 1700],
};

const LINE = '#0d1222';
const SKIN = '#f8b186';

export type Mouth = 0 | 1 | 2 | 3; // 0 drawn smile, 1 half open, 2 wide open, 3 "oo"

const PresentFace: React.FC<{mouth: Mouth; blink: boolean}> = ({mouth, blink}) => (
  <g>
    {blink && (
      <g>
        <ellipse cx={530} cy={505} rx={108} ry={124} fill={SKIN} />
        <ellipse cx={826} cy={502} rx={98} ry={120} fill={SKIN} />
        <path d="M 440 520 Q 530 590 622 520" fill="none" stroke={LINE} strokeWidth={15} strokeLinecap="round" />
        <path d="M 746 518 Q 826 584 908 518" fill="none" stroke={LINE} strokeWidth={15} strokeLinecap="round" />
      </g>
    )}
    {mouth !== 0 && (
      <g>
        <path d="M 524 652 Q 552 712 655 722 Q 725 722 768 698" fill="none" stroke={SKIN} strokeWidth={50} strokeLinecap="round" />
        {mouth === 3 ? (
          <g>
            <ellipse cx={650} cy={716} rx={44} ry={54} fill="#5b1b26" stroke={LINE} strokeWidth={13} />
            <ellipse cx={650} cy={742} rx={26} ry={20} fill="#e8736b" />
          </g>
        ) : (
          <g>
            <clipPath id="hostMouthClip">
              <path d={mouth === 1 ? 'M 548 676 Q 650 706 752 676 Q 742 770 650 772 Q 558 770 548 676 Z' : 'M 540 668 Q 650 700 760 668 Q 752 826 650 830 Q 548 826 540 668 Z'} />
            </clipPath>
            <path
              d={mouth === 1 ? 'M 548 676 Q 650 706 752 676 Q 742 770 650 772 Q 558 770 548 676 Z' : 'M 540 668 Q 650 700 760 668 Q 752 826 650 830 Q 548 826 540 668 Z'}
              fill="#5b1b26"
            />
            <g clipPath="url(#hostMouthClip)">
              <rect x={530} y={650} width={240} height={mouth === 1 ? 52 : 58} fill="#fff" />
              <ellipse cx={650} cy={mouth === 1 ? 786 : 836} rx={78} ry={46} fill="#e8736b" />
            </g>
            <path
              d={mouth === 1 ? 'M 548 676 Q 650 706 752 676 Q 742 770 650 772 Q 558 770 548 676 Z' : 'M 540 668 Q 650 700 760 668 Q 752 826 650 830 Q 548 826 540 668 Z'}
              fill="none" stroke={LINE} strokeWidth={13} strokeLinejoin="round"
            />
          </g>
        )}
      </g>
    )}
  </g>
);

export const HostSprite: React.FC<{
  pose: HostPose;
  x: number; // centre of the sprite on screen
  bottom: number; // y of the sprite's bottom edge
  h: number; // drawn height in px
  mouth?: Mouth;
  blink?: boolean;
  flip?: boolean;
  rot?: number;
  breathe?: number; // -1..1
  squash?: number; // 1 = none, <1 squashed
}> = ({pose, x, bottom, h, mouth = 0, blink = false, flip = false, rot = 0, breathe = 0, squash = 1}) => {
  const [w0, h0] = SIZE[pose];
  const k = h / h0;
  const sy = squash * (1 + breathe * 0.012);
  const sx = (flip ? -1 : 1) * (1 + (1 - squash) * 0.6 - breathe * 0.006);
  return (
    <div
      style={{
        position: 'absolute', left: x - (w0 * k) / 2, top: bottom - h, width: w0 * k, height: h,
        transformOrigin: '50% 100%', transform: `rotate(${rot}deg) scale(${sx}, ${sy})`,
        filter: 'drop-shadow(0 18px 22px rgba(0,0,0,0.45))',
      }}
    >
      <Img src={staticFile(`assets/host/${pose}.png`)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} />
      {pose === 'present' && (
        <svg viewBox={`0 0 ${w0} ${h0}`} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}>
          <PresentFace mouth={mouth} blink={blink} />
        </svg>
      )}
    </div>
  );
};
