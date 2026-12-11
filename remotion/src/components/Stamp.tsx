import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {color, font, layout} from '../theme';

// A rubber stamp that lands on a spoken word. `x`, `y` are the centre, in fractions of the frame.
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const GLYPH = 0.66; // widest average glyph of the display face in capitals, in em

export const Stamp: React.FC<{text: string; at: number; x: number; y: number; tilt?: number}> = ({text, at, x, y, tilt = -5}) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const room = 2 * Math.min(x * layout.width - layout.margin, layout.width - layout.safeRight - x * layout.width);
  const size = Math.min(150, Math.floor(room / (GLYPH * text.length + 0.7)));
  const land = interpolate(f, [0, 4], [1.7, 1], {...clamp, easing: Easing.in(Easing.quad)});
  // the frame gives a little when the stamp hits
  const hit = f < 8 ? 1 + 0.02 * Math.exp(-f / 2.5) * Math.cos(f * 2.4) : 1;
  return (
    <div style={{position: 'absolute', left: x * layout.width, top: y * layout.height, translate: '-50% -50%'}}>
      <div
        style={{
          fontFamily: font.display,
          fontWeight: 900,
          fontSize: size,
          lineHeight: 1,
          whiteSpace: 'nowrap',
          textTransform: 'uppercase',
          letterSpacing: 2,
          color: color.alert,
          border: `${Math.round(size / 11)}px solid ${color.alert}`,
          borderRadius: size / 7,
          padding: `${size * 0.1}px ${size * 0.24}px ${size * 0.06}px`,
          background: color.paper,
          rotate: `${tilt}deg`,
          scale: String(land * hit),
          opacity: interpolate(f, [0, 2], [0.4, 1], clamp),
          boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
        }}
      >
        {text}
      </div>
    </div>
  );
};
