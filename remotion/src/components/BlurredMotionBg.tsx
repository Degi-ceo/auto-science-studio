import React from 'react';
import { AbsoluteFill, useCurrentFrame, interpolate } from 'remotion';

export const BlurredMotionBg: React.FC = () => {
  const frame = useCurrentFrame();
  const shiftX = interpolate(frame % 600, [0, 300, 600], [-30, 30, -30]);
  const shiftY = interpolate(frame % 450, [0, 225, 450], [-20, 20, -20]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#0B151E', overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          inset: -120,
          transform: `translate(${shiftX}px, ${shiftY}px)`,
          background:
            'radial-gradient(circle at 25% 30%, rgba(245, 158, 11, 0.14), transparent 48%), radial-gradient(circle at 78% 72%, rgba(56, 189, 248, 0.15), transparent 52%)',
          filter: 'blur(40px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)',
          backgroundSize: '64px 64px',
        }}
      />
    </AbsoluteFill>
  );
};
