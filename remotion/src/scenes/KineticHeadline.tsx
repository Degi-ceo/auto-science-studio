import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout} from '../theme';
import type {SceneProps} from './index';

// Big type that lands line by line, each line on its own reveal cue (schemas/scenes/kinetic_headline.json).
type Line = {text: string; size?: 'xl' | 'l' | 'm'; tone?: 'text' | 'dim' | 'accent'};
type Params = {lines: Line[]; strike?: number};

const SIZE = {xl: 200, l: 170, m: 96};
const TONE = {text: color.text, dim: color.dim, accent: color.accent};
const LEFT = 70;
const WIDTH = layout.width - LEFT - layout.safeRight;
const GLYPH = 0.66; // widest average glyph of the display face in capitals, in em
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const KineticHeadline: React.FC<SceneProps> = ({frames, steps, params}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {lines, strike} = params as unknown as Params;
  if (steps.length < lines.length) throw new Error('kinetic_headline: one reveal cue per line is required');
  const sized = lines.map((l) => Math.min(SIZE[l.size ?? 'l'], Math.floor(WIDTH / (GLYPH * l.text.length))));
  const height = sized.reduce((a, s) => a + s * 0.98 + 18, -18);
  const top = layout.cardBandTop + Math.max(0, (layout.cardBandHeight - height) / 2);
  const drift = 1.05 + 0.05 * (frame / Math.max(1, frames));

  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 70% at 40% 45%, ${color.bgLift}, ${color.bg})`}}>
      <AbsoluteFill style={{scale: String(drift), transformOrigin: '30% 45%'}}>
        <div style={{position: 'absolute', left: LEFT, top}}>
          {lines.map((l, i) => {
            const at = steps[i];
            const pop = spring({frame: frame - at + 1, fps, config: {damping: 13, stiffness: 210, mass: 0.6}});
            const cut = interpolate(frame, [at + 7, at + 15], [0, 1], {...clamp, easing: Easing.bezier(0.33, 0, 0.2, 1)});
            return (
              <div key={i} style={{marginTop: i ? 18 : 0}}>
                <div style={{position: 'relative', display: 'inline-block', scale: String(pop), opacity: frame >= at - 1 ? 1 : 0, transformOrigin: '0% 60%'}}>
                  <div
                    style={{
                      fontFamily: font.display,
                      fontWeight: 900,
                      fontSize: sized[i],
                      lineHeight: 0.98,
                      letterSpacing: -2,
                      whiteSpace: 'nowrap',
                      textTransform: 'uppercase',
                      color: TONE[l.tone ?? 'text'],
                    }}
                  >
                    {l.text}
                  </div>
                  {strike === i && (
                    <div
                      style={{
                        position: 'absolute',
                        left: -14,
                        top: '46%',
                        height: Math.max(10, sized[i] * 0.11),
                        width: `${cut * 104}%`,
                        background: color.alert,
                        rotate: '-3deg',
                        transformOrigin: '0% 50%',
                        borderRadius: 6,
                      }}
                    />
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
