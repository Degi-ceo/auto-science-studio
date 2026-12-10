import React from 'react';
import {DUMERILC, INK, LW} from './style';
import {Look} from './Host';

// 1860s zoologist on the host's skeleton: frock coat, waistcoat, bow, grey side hair.
// A period costume, not a likeness of the real Auguste Duméril (his real portrait is shown as a source).
export const SCHOLAR: Look = {
  c: DUMERILC,
  head: 'sideHair',
  neck: 'bow',
  satchel: false,
  tails: true,
  nose: true,
  brow: '#77716a',
  hair: '#d2ccc0',
  hairSh: '#a7a195',
  torsoInner: (
    <>
      <path d="M 52 -190 C 96 -150 104 -70 96 0 L 140 0 L 140 -190 Z" fill={DUMERILC.shirtSh} />
      <path d="M -46 -180 L 0 -116 L 46 -180 L 54 -10 L -54 -10 Z" fill="#7d2f36" stroke={INK} strokeWidth={LW.detail} strokeLinejoin="round" />
      <path d="M 20 -150 L 46 -180 L 54 -10 L 30 -10 Z" fill="#5e2229" />
      <path d="M -28 -184 L 0 -132 L 28 -184 Z" fill="#f6f2ea" stroke={INK} strokeWidth={LW.detail} strokeLinejoin="round" />
      {[-96, -66, -36].map((by) => <circle key={by} cx={0} cy={by} r={6} fill="#d9b25a" stroke={INK} strokeWidth={2.5} />)}
      <path d="M -46 -180 L -84 -150 L -56 -92 L 0 -116 Z" fill={DUMERILC.shirt} stroke={INK} strokeWidth={LW.detail} strokeLinejoin="round" />
      <path d="M 46 -180 L 84 -150 L 56 -92 L 0 -116 Z" fill={DUMERILC.shirtSh} stroke={INK} strokeWidth={LW.detail} strokeLinejoin="round" />
      <path d="M 62 -70 q 14 -6 26 0" fill="none" stroke="#d9b25a" strokeWidth={LW.detail} strokeLinecap="round" />
    </>
  ),
};
