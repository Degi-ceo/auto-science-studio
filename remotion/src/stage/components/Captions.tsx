import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {layout} from '../../theme';
import {CaptionPage, World, WorldSet} from '../types';
import {fontFamily} from '../../fonts';

// One page of 1-3 words at a time, in the world's caption style (worlds/<id>.json captions). Each page pops in
// on a spring. The text is the set's ink with a soft halo in the set's surface colour and a soft drop shadow,
// no hard outline; the spoken word sits in a pill or on an underline. Every word keeps the same padding, so
// the line does not shift when the pill moves to the next word.
export const Captions: React.FC<{pages: CaptionPage[]; style: World['captions']; set: WorldSet}> = ({pages, style, set}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const page = pages.find((p) => ms >= p.start_ms && ms < p.end_ms);
  if (!page) return null;
  const since = frame - Math.round((page.start_ms / 1000) * fps);
  const pop = spring({frame: since, fps, config: {damping: 14, stiffness: 220}, durationInFrames: 8});
  const h = style.halo_px;
  const halo = h > 0 ? [h * 0.25, h * 0.6, h].map((r) => `0 0 ${r.toFixed(1)}px ${set.surface}`).join(', ') + ', ' : '';
  return (
    <div
      style={{
        position: 'absolute',
        left: layout.margin,
        right: layout.margin,
        top: page.y ?? layout.captionY, // the compiler moves a page off the subject
        transform: `translateY(-50%) scale(${0.82 + 0.18 * pop})`,
        opacity: Math.min(1, pop * 2),
        textAlign: 'center',
        whiteSpace: 'normal',
        fontFamily: fontFamily(style.font),
        fontWeight: style.weight,
        fontSize: style.size,
        lineHeight: 1.12,
        textTransform: style.case === 'upper' ? 'uppercase' : 'none',
      }}
    >
      {page.words.map((w, i) => {
        const active = ms >= w.start_ms && ms < Math.max(w.end_ms, page.words[i + 1]?.start_ms ?? w.end_ms);
        const pill = active && style.active === 'pill';
        const under = active && style.active === 'underline';
        return (
          <React.Fragment key={i}>
            {i > 0 ? ' ' : null}
            <span
              style={{
                display: 'inline-block',
                whiteSpace: 'nowrap',
                padding: '0.02em 0.16em 0.06em',
                borderRadius: '0.26em',
                color: pill ? style.active_text : set.ink,
                background: pill ? style.active_fill : undefined,
                backgroundImage: under ? `linear-gradient(${style.active_fill}, ${style.active_fill})` : undefined,
                backgroundRepeat: 'no-repeat',
                backgroundSize: under ? '100% 0.13em' : undefined,
                backgroundPosition: under ? '0 96%' : undefined,
                textShadow: pill ? 'none' : `${halo}${style.shadow}`,
                boxShadow: pill ? style.shadow : undefined,
                transform: active ? 'scale(1.06)' : undefined,
              }}
            >
              {w.text}
            </span>
          </React.Fragment>
        );
      })}
    </div>
  );
};
