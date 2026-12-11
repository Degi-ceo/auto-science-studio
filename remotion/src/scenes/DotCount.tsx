import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout, size} from '../theme';
import type {SceneProps} from './index';

// A counted group as dots; on the first reveal cue some light up and move out to a label
// (schemas/scenes/dot_count.json). The optional second reveal cue times the label.
type Params = {total: number; highlight: number; title: string; label: string; sublabel?: string};

const COLS = 9;
const PITCH = 82;
const DOT = 58;
const LEFT = 118;
const WIDTH = layout.width - (LEFT - DOT / 2) - layout.safeRight;
const GLYPH = 0.66; // widest average glyph of the display face in capitals, in em
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const DotCount: React.FC<SceneProps> = ({steps, caption, params}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = params as unknown as Params;
  if (!steps.length) throw new Error('dot_count: a reveal cue is required');
  const pickAt = steps[0];
  const goAt = pickAt + 10;
  const labelAt = steps[1] ?? goAt + 4;
  // the chosen dots are spread evenly through the group
  const chosen = Array.from({length: p.highlight}, (_, k) => Math.floor(((k + 0.5) * p.total) / p.highlight));
  const rows = Math.ceil(p.total / COLS);
  // title, grid, cluster and label are centred together in the band above the captions
  const height = 130 + (rows - 1) * PITCH + 150 + 60 + 150;
  const TOP = layout.cardBandTop + Math.max(0, (layout.cardBandHeight - height) / 2) + 130;
  const clusterY = TOP + (rows - 1) * PITCH + 150;
  const labelSize = Math.min(84, Math.floor(WIDTH / (GLYPH * p.label.length)));
  const label = spring({frame: frame - labelAt, fps, config: {damping: 14, stiffness: 180, mass: 0.8}});

  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 70% at 40% 40%, ${color.bgLift}, ${color.bg})`}}>
      <div style={{position: 'absolute', left: LEFT - DOT / 2, top: TOP - 130, fontFamily: font.display, fontWeight: 900, fontSize: 48, letterSpacing: 2, color: color.dim, textTransform: 'uppercase'}}>
        {p.title}
      </div>
      {Array.from({length: p.total}, (_, i) => {
        const col = i % COLS;
        const row = Math.floor(i / COLS);
        const k = chosen.indexOf(i);
        const inn = spring({frame: frame - 1 - col - row, fps, config: {damping: 12, stiffness: 220, mass: 0.5}});
        const hot = k >= 0 ? interpolate(frame, [pickAt + k, pickAt + k + 3], [0, 1], clamp) : 0;
        const go = k >= 0 ? spring({frame: frame - goAt - k * 2, fps, config: {damping: 15, stiffness: 110, mass: 0.8}}) : 0;
        const x0 = LEFT + col * PITCH;
        const y0 = TOP + row * PITCH;
        const x = x0 + (LEFT + k * PITCH - x0) * go;
        const y = y0 + (clusterY - y0) * go;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x - DOT / 2,
              top: y - DOT / 2,
              width: DOT,
              height: DOT,
              borderRadius: DOT / 2,
              background: hot ? color.accent : color.slate,
              scale: String(inn * (1 + 0.25 * hot * (1 - go))),
              zIndex: k >= 0 ? 1 : 0,
            }}
          />
        );
      })}
      <div style={{position: 'absolute', left: LEFT - DOT / 2, top: clusterY + 60, width: WIDTH, opacity: label, translate: `0px ${(1 - label) * 30}px`}}>
        <div style={{fontFamily: font.display, fontWeight: 900, fontSize: labelSize, color: color.text, lineHeight: 1.05, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{p.label}</div>
        {p.sublabel && <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 34, color: color.dim, marginTop: 6}}>{p.sublabel}</div>}
      </div>
      <div style={{position: 'absolute', left: layout.margin, top: layout.creditY, width: layout.width - layout.margin - layout.safeRight, fontFamily: font.body, fontSize: size.credit, color: color.dim, opacity: 0.8}}>
        {caption}
      </div>
    </AbsoluteFill>
  );
};
