import React from 'react';
import {Composition} from 'remotion';
import {Episode} from './Episode';
import {Timeline} from './types';
import {Stage} from './stage/Stage';
import {StageTimeline} from './stage/types';

const empty: Timeline = {
  version: 2,
  format: 'short',
  fps: 30,
  width: 1080,
  height: 1920,
  duration_ms: 3000,
  draft: true,
  audio: {voice: null, music: null, speech: []},
  blocks: [],
  captions: [],
};

const emptyStage = {
  version: 4, format: 'short', fps: 30, width: 1080, height: 1920, duration_ms: 3000, draft: true,
  audio: {voice: null, music: null, speech: [], drops: []}, sets: [], camera: [], cast: [], beats: [],
  events: [], sfx: [], captions: [],
} as unknown as StageTimeline;

const meta = (t: {fps: number; width: number; height: number; duration_ms: number}) => ({
  fps: t.fps,
  width: t.width,
  height: t.height,
  durationInFrames: Math.max(1, Math.round((t.duration_ms / 1000) * t.fps)),
});

export const RemotionRoot: React.FC = () => (
  <>
  <Composition
    id="Stage"
    component={Stage}
    durationInFrames={90}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{timeline: emptyStage}}
    calculateMetadata={({props}) => meta(props.timeline)}
  />
  <Composition
    id="Episode"
    component={Episode}
    durationInFrames={90}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{timeline: empty}}
    calculateMetadata={({props}) => {
      const t = props.timeline;
      return {
        fps: t.fps,
        width: t.width,
        height: t.height,
        durationInFrames: Math.max(1, Math.round((t.duration_ms / 1000) * t.fps)),
      };
    }}
  />

  </>
);
