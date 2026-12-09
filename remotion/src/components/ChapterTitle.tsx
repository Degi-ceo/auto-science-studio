import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig, spring } from 'remotion';

interface Props {
  title: string;
}

export const ChapterTitle: React.FC<Props> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 110 } });

  const firstWord = title.split(' ')[0] || '';
  const rest = title.split(' ').slice(1).join(' ');

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0B151E',
        justifyContent: 'center',
        alignItems: 'center',
        padding: 80,
      }}
    >
      <div
        style={{
          transform: `scale(${0.9 + 0.1 * s})`,
          opacity: s,
          fontFamily: 'system-ui, -apple-system, sans-serif',
          fontWeight: 900,
          fontSize: 84,
          textTransform: 'uppercase',
          letterSpacing: 2,
          textAlign: 'center',
        }}
      >
        <span style={{ color: '#F59E0B' }}>{firstWord} </span>
        <span style={{ color: '#F8FAFC' }}>{rest}</span>
      </div>
    </AbsoluteFill>
  );
};
