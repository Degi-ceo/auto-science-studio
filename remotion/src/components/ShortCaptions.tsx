import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { WordTiming } from '../types';

interface Props {
  words: WordTiming[];
}

export const ShortCaptions: React.FC<Props> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;

  // Group words into chunks of 3
  const chunks: WordTiming[][] = [];
  for (let i = 0; i < words.length; i += 3) {
    chunks.push(words.slice(i, i + 3));
  }

  const activeChunk = chunks.find(
    (c) => currentMs >= c[0].start_ms - 80 && currentMs <= c[c.length - 1].end_ms + 140
  );

  if (!activeChunk) return null;

  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        alignItems: 'center',
        paddingBottom: 230,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          display: 'flex',
          gap: 16,
          flexWrap: 'wrap',
          justifyContent: 'center',
          padding: '14px 28px',
          backgroundColor: 'rgba(11, 21, 30, 0.78)',
          borderRadius: 14,
        }}
      >
        {activeChunk.map((w, idx) => {
          const isCurrent = currentMs >= w.start_ms && currentMs <= w.end_ms + 80;
          return (
            <span
              key={idx}
              style={{
                fontFamily: 'system-ui, -apple-system, sans-serif',
                fontWeight: 900,
                fontSize: 64,
                textTransform: 'uppercase',
                color: isCurrent ? '#F59E0B' : '#F8FAFC',
                textShadow: '0 4px 14px rgba(0,0,0,0.95)',
              }}
            >
              {w.word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
