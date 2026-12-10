import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {color, layout} from '../theme';
import {Visual} from '../types';
import {Annotations, AnnotationSpec} from './Annotation';

export const Photo: React.FC<{visual: Visual; frames: number; annotations: AnnotationSpec[]}> = ({
  visual,
  frames,
  annotations,
}) => {
  const frame = useCurrentFrame();
  const src = staticFile(visual.src!);
  const focus = visual.focus ?? {x: 0.5, y: 0.5};
  const zoom = focus.zoom ?? 1.12;
  const p = interpolate(frame, [0, Math.max(frames - 1, 1)], [0, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.quad),
  });
  const motion = visual.motion ?? 'push_in';
  let scale = 1.06;
  let shift = 0;
  if (motion === 'push_in') scale = 1 + (zoom - 1) * p;
  if (motion === 'pull_out') scale = zoom - (zoom - 1) * p;
  if (motion === 'pan_left') shift = 3 - 6 * p;
  if (motion === 'pan_right') shift = -3 + 6 * p;

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <Img
          src={src}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: `${focus.x * 100}% ${focus.y * 100}%`,
            filter: 'blur(40px) brightness(0.5) saturate(1.1)',
            transform: 'scale(1.2)',
          }}
        />
      </AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          top: layout.photoTop,
          left: 0,
          width: layout.width,
          height: layout.photoHeight,
          overflow: 'hidden',
          boxShadow: '0 30px 80px rgba(0,0,0,0.55)',
        }}
      >
        <Img
          src={src}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: `${focus.x * 100}% ${focus.y * 100}%`,
            transform: `scale(${scale}) translateX(${shift}%)`,
            transformOrigin: `${focus.x * 100}% ${focus.y * 100}%`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `linear-gradient(180deg, rgba(11,21,30,0.55) 0%, rgba(11,21,30,0) 22%, rgba(11,21,30,0) 58%, ${color.bg}E6 100%)`,
          }}
        />
        <Annotations items={annotations} width={layout.width} height={layout.photoHeight} />
      </div>
    </AbsoluteFill>
  );
};
