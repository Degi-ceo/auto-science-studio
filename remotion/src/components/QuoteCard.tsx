import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {color, font, layout, size} from '../theme';
import {Visual} from '../types';

const SWEEP_FRAMES = 12;

// A sentence quoted from the source. The highlighter sweeps over the key phrase at the cue.
export const QuoteCard: React.FC<{visual: Visual; revealAt: number}> = ({visual, revealAt}) => {
  const frame = useCurrentFrame();
  const inP = interpolate(frame, [0, 8], [0, 1], {extrapolateRight: 'clamp'});
  const sweep = interpolate(frame - revealAt, [0, SWEEP_FRAMES], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const {text, highlight, citation} = visual.quote!;
  const at = highlight ? text.toLowerCase().indexOf(highlight.toLowerCase()) : -1;
  const before = at >= 0 ? text.slice(0, at) : text;
  const marked = at >= 0 ? text.slice(at, at + highlight!.length) : '';
  const after = at >= 0 ? text.slice(at + highlight!.length) : '';
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top: layout.cardBandTop, left: 0, width: layout.width, height: layout.cardBandHeight, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          width: layout.cardWidth,
          background: color.paper,
          borderRadius: 10,
          padding: '56px 56px 44px',
          boxSizing: 'border-box',
          boxShadow: '0 30px 70px rgba(0,0,0,0.6)',
          transform: `translateY(${(1 - inP) * 60}px)`,
          opacity: inP,
        }}
      >
        <div
          style={{
            fontFamily: font.serif,
            fontSize: 150,
            lineHeight: 0.6,
            height: 70,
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
