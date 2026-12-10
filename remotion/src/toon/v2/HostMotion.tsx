import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {INK, PAPER} from './style';
import {FACES, Host, HostActor, NEUTRAL, POSES, STAND, walkPose} from './Host';
import {onTwos} from './rig';

// Motion test for the host alone: walk in, stop, wave + talk, point, think, shock take, shrug.
export const HOST_MOTION_FRAMES = 300;

export const HostMotion: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const walkEnd = 48;
  const ground = 1500;
  let node: React.ReactNode;
  if (frame < walkEnd) {
    const f = onTwos(frame);
    const phase = f / 20;
    const x = 540 - 184 * (walkEnd / 20 - phase);
    node = <Host x={x} y={ground} s={1.05} pose={{...STAND, ...walkPose(phase, 1)}} face={{...NEUTRAL, ...FACES.happy, open: 0}} frame={f} swing={-14} />;
  } else {
    const t = frame - walkEnd;
    node = (
      <HostActor
        x={540} y={ground} s={1.05} frame={t} fps={fps}
        basePose={{...walkPose(0.25, 1), hipX: 0}}
        baseFace={FACES.happy}
        poseKeys={[
          {at: 0, to: {...STAND, squash: 0.94, hipY: 14}, damping: 14},
          {at: 5, to: {squash: 1, hipY: 0}},
          {at: 14, to: {...STAND, ...POSES.wave, hipY: 8, squash: 0.97}, damping: 9},
          {at: 18, to: {hipY: 0, squash: 1}},
          {at: 26, to: {handRotR: 18}}, {at: 32, to: {handRotR: -24}}, {at: 38, to: {handRotR: 18}}, {at: 44, to: {handRotR: -20}},
          {at: 62, to: {...STAND, lean: -4, hipX: -10}, damping: 14},
          {at: 68, to: {...STAND, ...POSES.point}, damping: 9},
          {at: 108, to: {...STAND, ...POSES.chin}, damping: 12},
          {at: 150, to: {...STAND, hipY: 22, squash: 0.9, nod: 0.5}, damping: 16, stiffness: 260},
          {at: 155, to: {...STAND, ...POSES.shock, hipY: -30}, damping: 7, stiffness: 240},
          {at: 163, to: {hipY: 0}, damping: 9},
          {at: 200, to: {...STAND, ...POSES.shrug}, damping: 10},
          {at: 232, to: {...STAND, ...POSES.hips}, damping: 11},
        ]}
        faceKeys={[
          {at: 14, to: {...NEUTRAL, ...FACES.happy}},
          {at: 62, to: {...NEUTRAL, ...FACES.set}},
          {at: 108, to: {...NEUTRAL, ...FACES.think}},
          {at: 150, to: {...NEUTRAL, ...FACES.set, lidL: 0.6, lidR: 0.6}, stiffness: 260},
          {at: 155, to: {...NEUTRAL, ...FACES.shock}, damping: 8, stiffness: 240},
          {at: 200, to: {...NEUTRAL, ...FACES.doubt}},
          {at: 232, to: {...NEUTRAL, ...FACES.wry}},
        ]}
        talk={[{from: 20, to: 34}, {from: 38, to: 56}, {from: 72, to: 84}, {from: 88, to: 102}, {from: 206, to: 226}]}
      />
    );
  }
  return (
    <AbsoluteFill style={{background: PAPER}}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <rect x={0} y={1500} width={1080} height={420} fill="#e2d6bb" />
        <path d="M 0 1500 L 1080 1500" stroke={INK} strokeWidth={6} opacity={0.5} />
        {node}
      </svg>
    </AbsoluteFill>
  );
};
