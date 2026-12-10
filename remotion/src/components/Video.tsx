import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout, size} from '../theme';
import {Visual} from '../types';
import {Annotations, AnnotationSpec} from './Annotation';

const LABEL_H = 64;
const HOLD_FRAMES = 40; // the subject moves, so a mark on footage is only true for a moment

// Real footage (from a paper or the author's own file), full width, with its source underneath.
export const Video: React.FC<{visual: Visual; blockStartMs: number; frames: number; annotations: AnnotationSpec[]}> = ({
  visual,
  blockStartMs,
  frames,
  annotations,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const segments = visual.segments ?? [];
  const w = layout.width;
  const h = Math.min(Math.round((visual.height! / visual.width!) * w), layout.cardBandHeight - LABEL_H - 80);
  const top = layout.cardBandTop + (layout.cardBandHeight - h) / 2;
  const starts = segments.map((s) => Math.max(0, Math.round(((s.at_ms - blockStartMs) / 1000) * fps)));
  const current = starts.filter((s) => s <= frame).length - 1;
  const sinceCut = frame - (starts[current] ?? 0);
  const drift = interpolate(frame, [0, Math.max(frames, 1)], [1.0, 1.05]);
  const flash = current > 0 ? interpolate(sinceCut, [0, 5], [0.5, 0], {extrapolateRight: 'clamp'}) : 0;
  const inP = interpolate(frame, [0, 6], [0, 1], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill>
      {visual.label && (
        <div
          style={{
            position: 'absolute',
            top: top - LABEL_H,
            left: layout.margin,
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            fontFamily: font.body,
            fontWeight: 800,
            fontSize: 26,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: color.text,
            opacity: 0.85 * inP,
          }}
        >
          <div style={{width: 16, height: 16, borderRadius: 8, background: '#EF4444'}} />
          {visual.label}
        </div>
      )}
      <div style={{position: 'absolute', top, left: 0, width: w, height: h, overflow: 'hidden', background: '#000', opacity: inP}}>
        <div style={{width: w, height: h, transform: `scale(${drift})`}}>
          {segments.map((s, i) => {
            const len = (starts[i + 1] ?? frames) - starts[i];
            if (len <= 0) return null;
            return (
              <Sequence key={i} from={starts[i]} durationInFrames={len} layout="none">
                <OffthreadVideo
                  src={staticFile(visual.src!)}
                  muted
                  trimBefore={Math.round((s.from_ms / 1000) * fps)}
                  playbackRate={s.rate}
                  style={{position: 'absolute', width: w, height: h, objectFit: 'cover'}}
                />
              </Sequence>
            );
          })}
        </div>
        <AbsoluteFill style={{background: '#fff', opacity: flash}} />
        <Annotations items={annotations.filter((a) => a.at >= (starts[current] ?? 0) && frame < a.at + HOLD_FRAMES)} width={w} height={h} />
      </div>
      {(visual.figure || visual.credit) && (
        <div
          style={{
            position: 'absolute',
            top: top + h + 18,
            left: layout.margin,
            right: layout.margin,
            fontFamily: font.body,
            fontWeight: 500,
            fontSize: size.citation,
            color: color.text,
            opacity: 0.65 * inP,
          }}
        >
          {visual.figure ? `${visual.figure.citation} · ${visual.figure.license}` : visual.credit}
        </div>
      )}
    </AbsoluteFill>
  );
};
