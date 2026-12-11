import React from 'react';
import {Composition} from 'remotion';
import {Episode} from './Episode';
import {EpisodeAnimated} from './animated/EpisodeAnimated';
import {Timeline} from './types';
import {ToonSamples, TOON_SAMPLE_COUNT} from './toon/Samples';
import {HybridTest, HYBRID_FRAMES} from './toon/HybridTest';
import {HostSheet} from './toon/v2/HostSheet';
import {HostMotion, HOST_MOTION_FRAMES} from './toon/v2/HostMotion';
import {Test2, TEST2_FRAMES} from './toon/v2/Test2';
import {MascotSheet} from './toon/MascotSheet';
import {HybridTest4} from './toon/HybridTest4';
import {ChibiSheet} from './toon/ChibiSheet';
import {RigCheck} from './toon/rig/RigCheck';
import {HostRigTest} from './toon/rig/HostRigTest';
import {AxolotlSeg, SEG_FRAMES} from './toon/seg/Seg';
import {HostSheet2} from './toon/HostSheet2';
import {HeroDesigns} from './toon/HeroDesigns';
import {HybridTest3, HYBRID3_FRAMES} from './toon/HybridTest3';

const empty: Timeline = {
  version: 2,
  format: 'short',
  fps: 30,
  width: 1080,
  height: 1920,
  duration_ms: 3000,
  draft: true,
  audio: {voice: null, music: null},
  blocks: [],
  captions: [],
};

const metadata = ({props}: {props: {timeline: Timeline}}) => {
  const t = props.timeline;
  return {
    fps: t.fps,
    width: t.width,
    height: t.height,
    durationInFrames: Math.max(1, Math.round((t.duration_ms / 1000) * t.fps)),
  };
};

// "Episode" is the main style (archive pictures). "EpisodeAnimated" is an experimental 2D drawn
// version built from the same timeline.json (build_video.py --style animated).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Episode" component={Episode} durationInFrames={90} fps={30} width={1080} height={1920}
      defaultProps={{timeline: empty}} calculateMetadata={metadata} />
    <Composition id="EpisodeAnimated" component={EpisodeAnimated} durationInFrames={90} fps={30} width={1080} height={1920}
      defaultProps={{timeline: empty}} calculateMetadata={metadata} />
    <Composition id="HostMotion" component={HostMotion} durationInFrames={HOST_MOTION_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="HybridTest3" component={HybridTest3} durationInFrames={HYBRID3_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="HybridTest4" component={HybridTest4} durationInFrames={HYBRID3_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MascotSheet" component={MascotSheet} durationInFrames={4} fps={30} width={1080} height={1920} />
    <Composition id="HostSheet2" component={HostSheet2} durationInFrames={5} fps={30} width={1080} height={1920} />
    <Composition id="HostRigTest" component={HostRigTest} durationInFrames={200} fps={30} width={1080} height={1920} />
    <Composition id="AxolotlSeg" component={AxolotlSeg} durationInFrames={SEG_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="AxolotlSegNoHost" component={AxolotlSeg} defaultProps={{host: false}} durationInFrames={SEG_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="RigCheck" component={RigCheck} durationInFrames={5} fps={30} width={1502} height={1700} />
    <Composition id="ChibiSheet" component={ChibiSheet} durationInFrames={2} fps={30} width={1080} height={1920} />
    <Composition id="HeroDesigns" component={HeroDesigns} durationInFrames={4} fps={30} width={1080} height={1920} />
    <Composition id="Test2" component={Test2} durationInFrames={TEST2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="HostSheet" component={HostSheet} durationInFrames={4} fps={30} width={1080} height={1920} />
    <Composition id="HybridTest" component={HybridTest} durationInFrames={HYBRID_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ToonSamples" component={ToonSamples} durationInFrames={TOON_SAMPLE_COUNT} fps={30} width={1080} height={1920} />
  </>
);
