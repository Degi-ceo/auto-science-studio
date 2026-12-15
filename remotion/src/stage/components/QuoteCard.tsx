import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout, size} from '../../theme';

const SWEEP_FRAMES = 12;

// Kept from the v3 renderer for the Stage `quote_card` kind (PLAN_v5.md 5.2, Etap 5); not used by Stage yet.
export interface QuoteSpec {
  text: string;
  highlight?: string | null;
  citation: string;
}

// A sentence quoted from the source, set like a page of the paper and filling the frame.
// The highlighter sweeps over the key phrase at the cue.
export const QuoteCard: React.FC<{quote: QuoteSpec; revealAt: number}> = ({quote, revealAt}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inP = spring({frame, fps, config: {damping: 16, stiffness: 160}, durationInFrames: 12});
  const drift = interpolate(frame, [0, 6 * fps], [1, 1.06]);
  const sweep = interpolate(frame - revealAt, [0, SWEEP_FRAMES], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const {text, highlight, citation} = quote;
  const at = highlight ? text.toLowerCase().indexOf(highlight.toLowerCase()) : -1;
  const before = at >= 0 ? text.slice(0, at) : text;
  const marked = at >= 0 ? text.slice(at, at + highlight!.length) : '';
  const after = at >= 0 ? text.slice(at + highlight!.length) : '';
  return (
    <AbsoluteFill style={{background: color.paper}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 55%, rgba(60,45,20,0.28) 100%)'}} />
      <div style={{position: 'absolute', top: layout.cardBandTop, left: 0, width: layout.width, height: layout.cardBandHeight, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          width: layout.cardWidth,
          padding: '0 12px',
          boxSizing: 'border-box',
          transform: `translateY(${(1 - inP) * 50}px) scale(${drift})`,
          opacity: inP,
        }}
      >
        <div
          style={{
            fontFamily: font.serif,
            fontSize: 220,
            lineHeight: 0.6,
            height: 100,
            color: color.accent,
          }}
        >
          “
        </div>
        <div style={{fontFamily: font.serif, fontWeight: 500, fontSize: size.quote, lineHeight: 1.35, color: color.ink}}>
          {before}
          {marked && (
            <span
              style={{
                backgroundImage: `linear-gradient(${color.highlight}, ${color.highlight})`,
                backgroundRepeat: 'no-repeat',
                backgroundSize: `${sweep}% 100%`,
                boxDecorationBreak: 'clone',
                WebkitBoxDecorationBreak: 'clone',
                padding: '2px 4px',
                margin: '0 -4px',
              }}
            >
              {marked}
            </span>
          )}
          {after}
        </div>
        <div
          style={{
            marginTop: 36,
            paddingTop: 22,
            borderTop: `2px solid ${color.ink}22`,
            fontFamily: font.body,
            fontWeight: 500,
            fontSize: size.citation,
            color: color.muted,
          }}
        >
          {citation}
        </div>
      </div>
      </div>
    </AbsoluteFill>
  );
};
