import React from 'react';
import { Composition, staticFile } from 'remotion';
import { MainComposition } from './MainComposition';
import { TimelineData } from './types';

const fallbackTimeline: TimelineData = {
  format: 'short',
  has_voiceover: false,
  total_duration_ms: 15000,
  blocks: [],
  words: [],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ScienceShort"
        component={MainComposition}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ timelineUrl: 'build/timeline.json', fallback: fallbackTimeline }}
        calculateMetadata={async () => {
          try {
            const res = await fetch(staticFile('build/timeline.json'));
            const data: TimelineData = await res.json();
            const frames = Math.max(90, Math.ceil((data.total_duration_ms / 1000) * 30));
            return { durationInFrames: frames, props: { timeline: data } };
          } catch {
            return { durationInFrames: 300, props: { timeline: fallbackTimeline } };
          }
        }}
      />
      <Composition
        id="ScienceLong"
        component={MainComposition}
        durationInFrames={3600}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ timelineUrl: 'build/timeline.json', fallback: fallbackTimeline }}
        calculateMetadata={async () => {
          try {
            const res = await fetch(staticFile('build/timeline.json'));
            const data: TimelineData = await res.json();
            const frames = Math.max(90, Math.ceil((data.total_duration_ms / 1000) * 30));
            return { durationInFrames: frames, props: { timeline: data } };
          } catch {
            return { durationInFrames: 300, props: { timeline: fallbackTimeline } };
          }
        }}
      />
    </>
  );
};
