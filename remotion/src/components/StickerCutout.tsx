import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig, spring, interpolate } from 'remotion';

interface Props {
  assetPath: string;
  caption?: string | null;
  isShort: boolean;
}

export const StickerCutout: React.FC<Props> = ({ assetPath, caption, isShort }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pop = spring({ frame, fps, config: { damping: 10, stiffness: 160 } });
  const wobble = interpolate(frame % 90, [0, 45, 90], [-2.5, 2.5, -2.5]);

  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: 48 }}>
      <Img
        src={staticFile(assetPath)}
        style={{
          maxWidth: isShort ? '82%' : '54%',
          maxHeight: isShort ? '56%' : '66%',
          transform: `scale(${pop}) rotate(${wobble}deg)`,
          filter: 'drop-shadow(0 24px 36px rgba(0,0,0,0.65))',
        }}
      />
      {caption && (
        <div
          style={{
            marginTop: 24,
            color: '#F59E0B',
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontWeight: 900,
            fontSize: isShort ? 40 : 44,
            textTransform: 'uppercase',
            textShadow: '0 4px 18px rgba(0,0,0,0.85)',
          }}
        >
          {caption}
        </div>
      )}
    </AbsoluteFill>
  );
};
