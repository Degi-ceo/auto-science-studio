import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout, size} from '../theme';
import {CaptionPage} from '../types';

// One page of 1-3 words at a time. Each page pops in on a spring; the spoken word turns amber.
export const Captions: React.FC<{pages: CaptionPage[]}> = ({pages}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const page = pages.find((p) => ms >= p.start_ms && ms < p.end_ms);
  if (!page) return null;
  const since = frame - Math.round((page.start_ms / 1000) * fps);
  const pop = spring({frame: since, fps, config: {damping: 14, stiffness: 220}, durationInFrames: 8});
  return (
    <div
      style={{
        position: 'absolute',
        left: layout.margin,
        right: layout.margin,
        top: layout.captionY,
        transform: `translateY(-50%) scale(${0.82 + 0.18 * pop})`,
        opacity: Math.min(1, pop * 2),
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        columnGap: 28,
        rowGap: 4,
        fontFamily: font.body,
        fontWeight: 800,
        fontSize: size.caption,
        lineHeight: 1.12,
      }}
    >
      {page.words.map((w, i) => {
        const active = ms >= w.start_ms && ms < Math.max(w.end_ms, page.words[i + 1]?.start_ms ?? w.end_ms);
        return (
          <span
            key={i}
            style={{
              color: active ? color.accent : color.text,
              WebkitTextStroke: `12px ${color.bg}`,
              paintOrder: 'stroke fill',
              display: 'inline-block',
              transform: active ? 'scale(1.08)' : undefined,
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};
