import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, layout} from '../theme';
import {Visual} from '../types';
import {Annotations, AnnotationSpec} from './Annotation';
import {Grain} from './Grain';

// Full-frame photo. The image is laid out at its "cover" size around `focus`, and the annotations
// sit inside the same box, so their x/y are fractions of the image and move with the zoom.
export const Photo: React.FC<{visual: Visual; frames: number; annotations: AnnotationSpec[]}> = ({
  visual,
  frames,
  annotations,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const W = layout.width;
  const H = layout.height;
  const iw = visual.width ?? W;
  const ih = visual.height ?? H;
  const cover = Math.max(W / iw, H / ih);
  const dw = iw * cover;
  const dh = ih * cover;
  const focus = visual.focus ?? {x: 0.5, y: 0.5};
  const left = (W - dw) * focus.x;
  const top = (H - dh) * focus.y;
  // Focus point in frame coordinates: zoom happens around it.
  const ox = left + dw * focus.x;
  const oy = top + dh * focus.y;

  const zoom = focus.zoom ?? 1.15;
  const p = interpolate(frame, [0, Math.max(frames - 1, 1)], [0, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.33, 0, 0.2, 1),
  });
  const motion = visual.motion ?? 'static';
  let scale = 1;
  let shift = 0;
  if (motion === 'push_in') scale = 1 + (zoom - 1) * p;
  if (motion === 'pull_out') scale = zoom - (zoom - 1) * p;
  if (motion === 'pan_left') {
    scale = 1.12;
    shift = 40 - 80 * p;
  }
  if (motion === 'pan_right') {
    scale = 1.12;
    shift = -40 + 80 * p;
  }
  // The hard punch-in is the episode's one surprise: the shot lands too close and settles.
  if (motion === 'punch') {
    const settle = spring({frame, fps, config: {damping: 18, stiffness: 180}, durationInFrames: 10});
    scale = zoom * (1 + 0.12 * (1 - settle));
  }

  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: color.bg}}>
      <div
        style={{
          position: 'absolute',
          left,
          top,
          width: dw,
          height: dh,
          transform: `translateX(${shift}px) scale(${scale})`,
          transformOrigin: `${ox - left}px ${oy - top}px`,
        }}
      >
        <Img
          src={staticFile(visual.src!)}
          style={{width: '100%', height: '100%', display: 'block'}}
        />
        <Annotations items={annotations} width={dw} height={dh} />
      </div>
      <Grain />
      {/* Darken top and the caption area only, so the picture keeps the whole frame. */}
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(11,21,30,0.55) 0%, rgba(11,21,30,0) 16%, rgba(11,21,30,0) 52%, rgba(11,21,30,0.72) 68%, rgba(11,21,30,0.35) 86%, rgba(11,21,30,0.1) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
