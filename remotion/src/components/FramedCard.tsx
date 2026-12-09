import React from 'react';
import { AbsoluteFill, Img, Video, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring } from 'remotion';

interface Props {
  assetPath: string;
  caption?: string | null;
  isShort: boolean;
}

export const FramedCard: React.FC<Props> = ({ assetPath, caption, isShort }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entrance = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const scale = interpolate(frame, [0, 180], [1.0, 1.06], { extrapolateRight: 'clamp' });
  const isVideo = assetPath.toLowerCase().endsWith('.mp4');

  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: isShort ? 48 : 96 }}>
      <div
        style={{
          transform: `scale(${0.92 + 0.08 * entrance})`,
          opacity: entrance,
          backgroundColor: '#F8FAFC',
          padding: isShort ? 14 : 20,
          borderRadius: 6,
          boxShadow: '0 28px 70px rgba(0, 0, 0, 0.72)',
          maxWidth: isShort ? '94%' : '76%',
          maxHeight: isShort ? '62%' : '76%',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
        }}
      >
        <div style={{ overflow: 'hidden', width: '100%', borderRadius: 2 }}>
          {isVideo ? (
            <Video
              src={staticFile(assetPath)}
              muted
              style={{ width: '100%', height: 'auto', transform: `scale(${scale})`, display: 'block' }}
            />
          ) : (
            <Img
              src={staticFile(assetPath)}
              style={{ width: '100%', height: 'auto', transform: `scale(${scale})`, display: 'block' }}
            />
          )}
        </div>
      </div>

      {caption && (
        <div
          style={{
            marginTop: 28,
            backgroundColor: 'rgba(11, 21, 30, 0.92)',
            border: '2px solid #F59E0B',
            color: '#F8FAFC',
            padding: '12px 26px',
            borderRadius: 8,
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontWeight: 800,
            fontSize: isShort ? 34 : 38,
            letterSpacing: 1.2,
            textTransform: 'uppercase',
            boxShadow: '0 10px 30px rgba(0,0,0,0.5)',
          }}
        >
          {caption}
        </div>
      )}
    </AbsoluteFill>
  );
};
