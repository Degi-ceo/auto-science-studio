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
  // "Okay," small open-hands beat
  {f: 17, antic: true, pose: {lUpper: -24, lFore: -128, lHand: 16, lShape: 'open', rUpper: 28, rFore: 132, rHand: -16, rShape: 'open', head: -3, brow: [-10, -10]}},
  // "think" finger to the temple, eyes up
  {f: 28, pose: {rUpper: 96, rFore: 214, rHand: 6, rShape: 'point', armsFront: true, lUpper: -17, lFore: -10, lHand: -4, lShape: 'relaxed', head: 5, turn: -0.25, look: [8, -14], brow: [-16, -4]}},
  // "tadpoles." offers it with the other hand
  {f: 40, pose: {lUpper: -48, lFore: -118, lHand: 14, lShape: 'open', head: -4, turn: 0.2, look: [0, 0], brow: [-6, -6], torso: -1.5}},
  {f: 56, soft: true, pose: {rUpper: 22, rFore: -2, rHand: 8, rShape: 'relaxed', armsFront: false, lUpper: -26, lFore: -40, lHand: 0, lShape: 'relaxed', head: 0, turn: 0, torso: 0, brow: [0, 0]}},
  // "Babies with gills." hands fan out beside the head
  {f: 66, antic: true, pose: {lUpper: -112, lFore: -176, lHand: -18, lShape: 'open', rUpper: 112, rFore: 176, rHand: 18, rShape: 'open', armsFront: true, head: 0, brow: [-18, -18], bodyDy: -10}},
  {f: 84, pose: {lHand: 16, rHand: -16, head: -4}},
  {f: 89, pose: {lHand: -18, rHand: 18, head: 4}},
  {f: 94, pose: {lHand: 10, rHand: -10, head: 0}},
  {f: 100, soft: true, pose: {lUpper: -17, lFore: -10, lHand: -4, lShape: 'relaxed', rUpper: 22, rFore: -2, rHand: 8, rShape: 'relaxed', armsFront: false, brow: [0, 0], bodyDy: 0}},
  // "Except" one finger up, lean in
  {f: 107, antic: true, pose: {rUpper: 84, rFore: 166, rHand: 4, rShape: 'point', armsFront: true, head: -6, turn: 0.35, torso: 2, brow: [-20, 4], look: [-6, 0]}},
  // "never grows up." shrug
  {f: 128, pose: {rUpper: 30, rFore: 128, rHand: -20, rShape: 'open', lUpper: -26, lFore: -124, lHand: 20, lShape: 'open', armsFront: false, head: 7, turn: 0, torso: 0, brow: [-12, -12], look: [0, 0], bodyDy: -8}},
  {f: 143, pose: {head: -3, bodyDy: 0}},
  // settle into a smug hold
  {f: 158, soft: true, pose: {lUpper: -17, lFore: -10, lHand: -4, lShape: 'relaxed', rUpper: 22, rFore: -2, rHand: 8, rShape: 'relaxed', head: 3, brow: [-8, 6], mouth: 'smile'}},
];

// before a line and on head turns
const BLINKS = [10, 62, 104, 153, 186];

export const HostRigTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const base = alive(poseAt(KEYS, frame, fps), frame);
  const m = mouthAt(CUES, frame, AUDIO_START, fps);
  const talking = frame >= AUDIO_START - 2 && frame < AUDIO_START + 4.55 * fps;
  const pose = {...base, blink: blinkAt(frame, BLINKS), mouth: talking && m ? m : frame >= 158 ? 'smile' as const : frame < AUDIO_START ? 'smile' as const : 'X' as const};
  // entry: pops up from below with a squash and stretch
  const enter = spring({frame, fps, config: {mass: 0.8, damping: 11, stiffness: 150}});
  const sy = 1 + 0.06 * Math.sin(Math.min(1, frame / 14) * Math.PI) * (frame < 14 ? 1 : 0);
  const H = 1380, W = (H * 751) / 1700;
  return (
    <AbsoluteFill style={{background: '#101a33'}}>
      <Img src={staticFile('assets/bg/study.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(0.82)'}} />
      <div style={{position: 'absolute', left: (1080 - W) / 2 + 10, top: 1920 - H - 150 + (1 - enter) * 1500, width: W, height: H, transform: `scale(${2 - sy}, ${sy})`, transformOrigin: '50% 100%'}}>
        <div style={{position: 'absolute', left: W * 0.12, bottom: -24, width: W * 0.76, height: 60, borderRadius: '50%', background: 'rgba(8,12,30,0.45)'}} />
        <svg viewBox="0 0 751 1700" width={W} height={H} style={{position: 'absolute', overflow: 'visible'}}><TracedHost pose={pose} /></svg>
      </div>
      <Sequence from={AUDIO_START}><Audio src={staticFile('audio/host_test_norm.mp3')} /></Sequence>
    </AbsoluteFill>
  );
};
