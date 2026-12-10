import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {color, font, layout, size} from '../theme';
import {Visual} from '../types';
import {Annotations, AnnotationSpec} from './Annotation';

const PAD = 28;
const MAX_IMG_H = 700;

// A figure from an open-access paper, shown as a document: card, citation, licence.
export const PaperFigure: React.FC<{visual: Visual; tilt: number; annotations: AnnotationSpec[]}> = ({
  visual,
  tilt,
  annotations,
}) => {
  const frame = useCurrentFrame();
  const inP = interpolate(frame, [0, 8], [0, 1], {extrapolateRight: 'clamp'});
  const maxW = layout.cardWidth - PAD * 2;
  const fit = Math.min(maxW / visual.width!, MAX_IMG_H / visual.height!);
  const w = visual.width! * fit;
  const h = visual.height! * fit;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top: layout.cardBandTop, left: 0, width: layout.width, height: layout.cardBandHeight, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          width: layout.cardWidth,
          background: color.paper,
          borderRadius: 10,
          padding: PAD,
          boxSizing: 'border-box',
          boxShadow: '0 30px 70px rgba(0,0,0,0.6)',
          transform: `translateY(${(1 - inP) * 60}px) rotate(${tilt}deg)`,
          opacity: inP,
        }}
      >
        <div
          style={{
            fontFamily: font.body,
            fontWeight: 800,
            fontSize: 24,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: color.muted,
            marginBottom: 18,
          }}
        >
          Figure from the paper
        </div>
        <div style={{position: 'relative', width: w, height: h, margin: '0 auto'}}>
          <Img src={staticFile(visual.src!)} style={{width: w, height: h, display: 'block'}} />
          <Annotations items={annotations} width={w} height={h} />
        </div>
        <div
          style={{
            marginTop: 20,
            fontFamily: font.body,
            fontWeight: 500,
            fontSize: size.citation,
            lineHeight: 1.3,
            color: color.muted,
          }}
        >
          {visual.figure?.citation} · {visual.figure?.license}
        </div>
      </div>
      </div>
    </AbsoluteFill>
  );
};
