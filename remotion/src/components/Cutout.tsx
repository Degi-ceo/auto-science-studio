import React from 'react';
import {AbsoluteFill, Img, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Visual} from '../types';
import {Annotations, AnnotationSpec} from './Annotation';

const BOX_W = 900;
const BOX_H = 720;

export const Cutout: React.FC<{visual: Visual; annotations: AnnotationSpec[]}> = ({visual, annotations}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 14, stiffness: 170}, durationInFrames: 14});
  const fit = Math.min(BOX_W / visual.width!, BOX_H / visual.height!);
  const w = visual.width! * fit;
  const h = visual.height! * fit;
  return (
    <AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          left: (1080 - w) / 2,
          top: 920 - h / 2,
          width: w,
          height: h,
          transform: `scale(${0.85 + 0.15 * pop}) rotate(-3deg)`,
          opacity: Math.min(1, pop * 2),
        }}
      >
        <Img
          src={staticFile(visual.src!)}
          style={{width: '100%', height: '100%', filter: 'drop-shadow(0 26px 40px rgba(0,0,0,0.6))'}}
        />
        <Annotations items={annotations} width={w} height={h} />
      </div>
    </AbsoluteFill>
  );
};
