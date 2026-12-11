import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {TracedHost} from '../traced/TracedHost';
import {alive, blinkAt, Cue, Key, mouthAt, poseAt} from './motion';

// Host rig test: one voiced sentence. The figure is the traced drawing, skinned and moved in code.
// "Okay, think tadpoles. Babies with gills. Except this one never grows up."
const AUDIO_START = 20;

// Rhubarb Lip Sync 1.14.0 output for audio/host_test.wav (extended shapes G, X)
const CUES: Cue[] = [
  {start: 0.0, end: 0.03, value: 'X'},
  {start: 0.03, end: 0.1, value: 'E'},
  {start: 0.1, end: 0.3, value: 'C'},
  {start: 0.3, end: 0.65, value: 'B'},
  {start: 0.65, end: 0.79, value: 'C'},
  {start: 0.79, end: 0.86, value: 'B'},
  {start: 0.86, end: 0.94, value: 'A'},
  {start: 0.94, end: 1.09, value: 'E'},
  {start: 1.09, end: 1.16, value: 'F'},
  {start: 1.16, end: 1.51, value: 'B'},
  {start: 1.51, end: 1.65, value: 'A'},
  {start: 1.65, end: 1.7, value: 'C'},
  {start: 1.7, end: 1.78, value: 'A'},
  {start: 1.78, end: 1.93, value: 'B'},
  {start: 1.93, end: 2.0, value: 'F'},
  {start: 2.0, end: 2.49, value: 'B'},
  {start: 2.49, end: 3.0, value: 'X'},
  {start: 3.0, end: 3.13, value: 'B'},
  {start: 3.13, end: 3.21, value: 'A'},
  {start: 3.21, end: 3.48, value: 'B'},
  {start: 3.48, end: 3.55, value: 'F'},
  {start: 3.55, end: 3.69, value: 'C'},
  {start: 3.69, end: 3.76, value: 'G'},
  {start: 3.76, end: 4.04, value: 'E'},
  {start: 4.04, end: 4.11, value: 'B'},
  {start: 4.11, end: 4.18, value: 'C'},
  {start: 4.18, end: 4.36, value: 'A'},
  {start: 4.36, end: 4.55, value: 'X'},
];

// word starts (frames): Okay 20, think 34, tadpoles 41, Babies 69, gills 84, Except 110, never 130, grows 137, up 145
const KEYS: Key[] = [
  // "Okay," one small hand raise
  {f: 16, antic: true, pose: {rUpper: 30, rFore: 150, rHand: -14, head: -3, torso: -1}},
  // "think" hand to the temple, eyes up
  {f: 28, pose: {rUpper: 96, rFore: 214, rHand: 6, armsFront: true, head: 5, turn: -0.25, look: [8, -12]}},
  // "tadpoles." offers it with the other hand
  {f: 39, pose: {lUpper: -34, lFore: -142, lHand: 18, head: -4, turn: 0.2, look: [0, 0], torso: -2}},
  {f: 54, soft: true, pose: {rUpper: 22, rFore: -2, rHand: 8, armsFront: false, lUpper: -24, lFore: -50, lHand: 0, head: 0, turn: 0, torso: 0}},
  // "Babies with gills." hands fan out beside the head, one higher than the other
  {f: 67, antic: true, pose: {lUpper: -62, lFore: -180, lHand: -14, rUpper: 74, rFore: 190, rHand: 14, armsFront: true, head: 2, bodyDy: -10}},
  {f: 84, pose: {lHand: 16, rHand: -14, head: -4}},
  {f: 89, pose: {lHand: -18, rHand: 18, head: 4}},
  {f: 94, pose: {lHand: 10, rHand: -10, head: 0}},
  {f: 99, soft: true, pose: {lUpper: -17, lFore: -10, lHand: -4, rUpper: 22, rFore: -2, rHand: 8, armsFront: false, bodyDy: 0}},
  // "Except" close-up: lean in, head tilts, eyes to the viewer, then a second beat on "this one"
  {f: 107, antic: true, pose: {head: -7, turn: 0.5, torso: 2.5, look: [-6, 0], bodyDy: 6}},
  {f: 118, pose: {head: 4, turn: -0.2, look: [4, -3]}},
  // "never grows up." shrug with a tilted head, left hand leads
  {f: 127, pose: {lUpper: -22, lFore: -150, lHand: 22, rUpper: 26, rFore: 146, rHand: -20, head: 8, turn: 0, torso: -1.5, look: [0, 0], bodyDy: -8}},
  {f: 144, pose: {head: -4, bodyDy: 4, lFore: -140, rFore: 138}},
  {f: 152, pose: {head: 6, bodyDy: 0}},
  // settle
  {f: 164, soft: true, pose: {lUpper: -17, lFore: -10, lHand: -4, rUpper: 22, rFore: -2, rHand: 8, head: 3, torso: 1, mouth: 'smile'}},
];

// never within 6 frames of a cut
const BLINKS = [11, 50, 94, 150, 184];

// Shots: the picture changes with the sentence. top/height are in drawing pixels (what the frame shows),
// `to` is the height at the end of the shot (slow push). Cuts land 2 frames before the cue word.
const SHOTS = [
  {from: 0, cx: 372, top: -140, height: 1960, to: 1860},
  {from: 64, cx: 372, top: -130, height: 1540, to: 1470},
  {from: 105, cx: 345, top: -60, height: 1060, to: 1000},
  {from: 126, cx: 385, top: -130, height: 1840, to: 1760},
];

const Grain: React.FC<{seed: number}> = ({seed}) => (
  <svg width="100%" height="100%" style={{position: 'absolute', mixBlendMode: 'overlay', opacity: 0.16}}>
    <filter id="hg"><feTurbulence type="fractalNoise" baseFrequency={0.9} numOctaves={2} seed={seed} /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="100%" height="100%" filter="url(#hg)" />
  </svg>
);

export const HostRigTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const base = alive(poseAt(KEYS, frame, fps), frame);
  const m = mouthAt(CUES, frame, AUDIO_START, fps);
  const talking = frame >= AUDIO_START - 2 && frame < AUDIO_START + 4.55 * fps;
  const pose = {...base, blink: blinkAt(frame, BLINKS), mouth: talking && m ? m : frame >= 158 ? 'smile' as const : frame < AUDIO_START ? 'smile' as const : 'X' as const};
  // entry: pops up from below with a squash and stretch
  const enter = spring({frame, fps, config: {mass: 0.8, damping: 17, stiffness: 150}});
  const sy = 1 + 0.06 * Math.sin(Math.min(1, frame / 14) * Math.PI) * (frame < 14 ? 1 : 0);

  const si = SHOTS.reduce((acc, sh, i) => (frame >= sh.from ? i : acc), 0);
  const shot = SHOTS[si];
  const end = si + 1 < SHOTS.length ? SHOTS[si + 1].from : durationInFrames;
  const t = (frame - shot.from) / (end - shot.from);
  const height = shot.height + (shot.to - shot.height) * t;
  const k = 1920 / height; // screen px per drawing px
  const left = 540 - shot.cx * k, top = -shot.top * k;
  const bgZoom = 1.06 + 0.1 * (1900 / height - 1);

  return (
    <AbsoluteFill style={{background: '#0b1226', overflow: 'hidden'}}>
      {/* background: softer and darker than the figure, moves less than the camera */}
      <Img src={staticFile('assets/bg/study.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(5px) brightness(0.62) saturate(0.9)', scale: String(bgZoom), translate: `${(375 - shot.cx) * 0.25}px ${-12 * (1900 / height - 1) * 10}px`}} />
      {/* warm lamp pool from the left */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 45% at 12% 48%, rgba(255,170,90,0.30), rgba(255,170,90,0) 70%)'}} />
      <div style={{position: 'absolute', left, top: top + (1 - enter) * 1500 * k, width: 751 * k, height: 1700 * k, scale: `${2 - sy} ${sy}`, transformOrigin: '50% 100%'}}>
        <div style={{position: 'absolute', left: '4%', bottom: -46 * k, width: '92%', height: 130 * k, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(2,4,14,0.9), rgba(2,4,14,0) 68%)'}} />
        {/* soft warm rim on the lamp side, slight grade towards the room */}
        <svg viewBox="0 0 751 1700" width={751 * k} height={1700 * k} style={{position: 'absolute', overflow: 'visible', filter: `drop-shadow(${-3 * k}px ${-1 * k}px ${1.5 * k}px rgba(255,190,130,0.6)) brightness(0.97) saturate(0.96)`}}>
          <TracedHost pose={pose} />
        </svg>
      </div>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(3,5,16,0.62) 100%)'}} />
      <Grain seed={Math.floor(frame / 2)} />
      <Sequence from={AUDIO_START} premountFor={fps}><Audio src={staticFile('audio/host_test_norm.mp3')} /></Sequence>
      <Sequence from={0} premountFor={fps}><Audio src={staticFile('audio/sfx/whoosh.wav')} volume={0.35} /></Sequence>
      <Sequence from={66} premountFor={fps}><Audio src={staticFile('audio/sfx/pop.wav')} volume={0.3} /></Sequence>
      <Sequence from={107} premountFor={fps}><Audio src={staticFile('audio/sfx/hit.wav')} volume={0.22} /></Sequence>
      <Sequence from={128} premountFor={fps}><Audio src={staticFile('audio/sfx/whoosh.wav')} volume={0.18} /></Sequence>
    </AbsoluteFill>
  );
};
