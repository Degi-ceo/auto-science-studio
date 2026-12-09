import React from 'react';
import { AbsoluteFill, Video, staticFile, useCurrentFrame, interpolate } from 'remotion';

interface Props {
  src: string;
  isShort: boolean;
}

export const TalkingHeadPiP: React.FC<Props> = ({ src, isShort }) => {
  const frame = useCurrentFrame();
  const punchZoom = interpolate(frame % 120, [0, 60, 61, 120], [1.0, 1.0, 1.07, 1.07]);

  if (isShort) {
    return (
      <AbsoluteFill style={{ alignItems: 'center', paddingTop: 90, pointerEvents: 'none' }}>
        <div
          style={{
            width: 240,
            height: 240,
            borderRadius: '50%',
            overflow: 'hidden',
            border: '5px solid #F59E0B',
            boxShadow: '0 14px 40px rgba(0,0,0,0.75)',
          }}
        >
          <Video src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <Video
        src={staticFile(src)}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${punchZoom})` }}
      />
    </AbsoluteFill>
  );
};
