import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {color, font, layout, size} from '../theme';
import {CaptionPage} from '../types';

// One page of 1-4 words at a time. Pages cut in hard; only the spoken word changes colour.
export const Captions: React.FC<{pages: CaptionPage[]}> = ({pages}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const page = pages.find((p) => ms >= p.start_ms && ms < p.end_ms);
  if (!page) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: layout.margin,
        right: layout.margin,
        top: layout.captionY,
        transform: 'translateY(-50%)',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        columnGap: 18,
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
              WebkitTextStroke: `10px ${color.bg}`,
              paintOrder: 'stroke fill',
              display: 'inline-block',
              transform: active ? 'scale(1.06)' : undefined,
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};
