import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout, size} from '../theme';

// Short on-screen text: a number, a name or a date. Rendered inside a Sequence that starts at its cue.
export const Headline: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inP = spring({frame, fps, config: {damping: 12, stiffness: 200}, durationInFrames: 10});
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
        transform: `translateY(-50%) scale(${0.7 + 0.3 * inP})`,
        opacity: Math.min(1, inP * 2),
        textAlign: 'center',
        fontFamily: font.display,
        fontWeight: 900,
        fontSize,
        lineHeight: 1.02,
        letterSpacing: '-0.01em',
        textTransform: 'uppercase',
        color: numeric ? color.accent : color.text,
        WebkitTextStroke: `14px ${color.bg}`,
        paintOrder: 'stroke fill',
        textShadow: '0 6px 30px rgba(0,0,0,0.85), 0 2px 4px rgba(0,0,0,0.9)',
      }}
    >
      {text}
    </div>
  );
};
