import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {color, font, layout, size} from '../theme';

// Short on-screen text: a number, a name or a date. Rendered inside a Sequence that starts at its cue.
export const Headline: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const inP = interpolate(frame, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
  const numeric = /^[\d\s.,%×x<>/-]+$/.test(text);
  const long = text.length > 14;
  const fontSize = numeric ? size.headlineNumber : long ? 80 : size.headline;
  return (
    <div
      style={{
        position: 'absolute',
        left: layout.margin,
        right: layout.margin,
        top: layout.headlineY,
        transform: `translateY(calc(-50% + ${(1 - inP) * 24}px))`,
        opacity: inP,
        textAlign: 'center',
        fontFamily: font.display,
        fontWeight: 900,
        fontSize,
        lineHeight: 1.02,
        letterSpacing: '-0.01em',
        textTransform: 'uppercase',
        color: color.text,
        textShadow: '0 6px 30px rgba(0,0,0,0.85), 0 2px 4px rgba(0,0,0,0.9)',
      }}
    >
      {text}
    </div>
  );
};
