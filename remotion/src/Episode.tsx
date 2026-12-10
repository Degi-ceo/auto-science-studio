import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {Background} from './components/Background';
import {Captions} from './components/Captions';
import {Chart} from './components/Chart';
import {CreditLine} from './components/CreditLine';
import {Cutout} from './components/Cutout';
import {Headline} from './components/Headline';
import {PaperFigure} from './components/PaperFigure';
import {Photo} from './components/Photo';
import {QuoteCard} from './components/QuoteCard';
import {TitleCard} from './components/TitleCard';
import {Video} from './components/Video';
import {scenes} from './scenes';
import {useFonts} from './fonts';
import {color, font, layout, msToFrame} from './theme';
import {Block, Timeline} from './types';

const SFX_VOLUME = 0.13; // about -18 dB under the voice
const MUSIC_VOLUME = 0.1;

const BlockView: React.FC<{block: Block; frames: number}> = ({block, frames}) => {
  const {fps} = useVideoConfig();
  const rel = (ms: number) => Math.max(0, msToFrame(ms - block.start_ms, fps));
  const v = block.visual;
  const annotations = block.events
    .filter((e) => e.action === 'annotate')
    .map((e) => ({at: rel(e.at_ms), shape: e.shape!, x: e.x!, y: e.y!, label: e.label ?? null}));
  const reveal = block.events.find((e) => e.action === 'reveal');
  const revealAt = reveal ? rel(reveal.at_ms) : Math.min(12, frames);
  const showText = block.events.find((e) => e.action === 'show_text');
  const steps = block.events.filter((e) => e.action === 'reveal').map((e) => rel(e.at_ms));
  const Scene = v.type === 'scene' ? scenes[v.scene ?? ''] : null;
  if (v.type === 'scene' && !Scene) throw new Error(`Unknown scene: ${v.scene}`);

  return (
    <AbsoluteFill>
      {(v.type === 'commons_photo' || v.type === 'manual') && (
        <Photo visual={v} frames={frames} annotations={annotations} />
      )}
      {v.type === 'cutout' && <Cutout visual={v} annotations={annotations} />}
      {v.type === 'paper_figure' && <PaperFigure visual={v} tilt={block.id % 2 ? -1.2 : 1.2} annotations={annotations} />}
      {v.type === 'video' && <Video visual={v} blockStartMs={block.start_ms} frames={frames} annotations={annotations} />}
      {Scene && <Scene frames={frames} steps={steps} caption={v.caption ?? ''} />}
      {v.type === 'quote_card' && <QuoteCard visual={v} revealAt={revealAt} />}
      {v.type === 'chart' && <Chart visual={v} revealAt={revealAt} frames={frames} />}
      {v.type === 'title_card' && <TitleCard text={block.on_screen_text ?? ''} />}
      {v.credit && v.type !== 'paper_figure' && v.type !== 'video' && <CreditLine text={v.credit} />}
      {block.on_screen_text && v.type !== 'title_card' && showText && (
        <Sequence from={rel(showText.at_ms)} layout="none">
          <Headline text={block.on_screen_text} />
        </Sequence>
      )}
      {block.events
        .filter((e) => e.action === 'sfx' && e.src)
        .map((e, i) => (
          <Sequence key={i} from={rel(e.at_ms)} layout="none">
            <Audio src={staticFile(e.src!)} volume={SFX_VOLUME} />
          </Sequence>
        ))}
    </AbsoluteFill>
  );
};

export const Episode: React.FC<{timeline: Timeline}> = ({timeline}) => {
  useFonts();
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{backgroundColor: color.bg}}>
      <Background />
      {timeline.blocks.map((block) => {
        const from = msToFrame(block.start_ms, fps);
        const frames = Math.max(1, msToFrame(block.end_ms, fps) - from);
        return (
          <Sequence key={block.id} from={from} durationInFrames={frames}>
            <BlockView block={block} frames={frames} />
          </Sequence>
        );
      })}
      <Captions pages={timeline.captions} />
      {timeline.draft && (
        <div
          style={{
            position: 'absolute',
            top: layout.safeTop + 10,
            left: layout.margin,
            fontFamily: font.body,
            fontWeight: 800,
            fontSize: 26,
            letterSpacing: 4,
            color: color.text,
            opacity: 0.45,
          }}
        >
          DRAFT
        </div>
      )}
      {timeline.audio.voice && <Audio src={staticFile(timeline.audio.voice)} />}
      {timeline.audio.music && <Audio src={staticFile(timeline.audio.music)} volume={MUSIC_VOLUME} loop />}
    </AbsoluteFill>
  );
};
