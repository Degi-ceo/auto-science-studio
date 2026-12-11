import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {Background} from './components/Background';
import {Captions} from './components/Captions';
import {Chart} from './components/Chart';
import {CreditLine} from './components/CreditLine';
import {Cutout} from './components/Cutout';
import {Headline} from './components/Headline';
import {LightLeak} from './components/LightLeak';
import {PaperFigure} from './components/PaperFigure';
import {Photo} from './components/Photo';
import {QuoteCard} from './components/QuoteCard';
import {Stamp} from './components/Stamp';
import {TitleCard} from './components/TitleCard';
import {Video} from './components/Video';
import {scenes} from './scenes';
import {useFonts} from './fonts';
import {color, font, layout, msToFrame} from './theme';
import {Block, Shot, Timeline} from './types';

const SFX_VOLUME = 0.13; // about -18 dB under the voice
// Music arrives at the loudness of the voice (studio/audio.py), so these gains are levels under it.
const MUSIC_UNDER = 0.25; // about -12 dB while someone speaks
const MUSIC_OPEN = 0.45; // about -7 dB in pauses
const MUSIC_RAMP = 8; // frames to move between the two
const MUSIC_IN = 12;
const MUSIC_OUT = 36;
const LEAK_FRAMES = 18; // centred on the cut between two chapters

// One shot of a block: its picture, annotations and reveal steps. Times are relative to the shot.
const ShotView: React.FC<{block: Block; shot: Shot; frames: number}> = ({block, shot, frames}) => {
  const {fps} = useVideoConfig();
  const rel = (ms: number) => Math.max(0, msToFrame(ms - shot.start_ms, fps));
  const inShot = (ms: number) => ms >= shot.start_ms && ms < shot.end_ms;
  const v = shot.visual;
  const own = block.events.filter((e) => inShot(e.at_ms));
  const annotations = own
    .filter((e) => e.action === 'annotate')
    .map((e) => ({at: rel(e.at_ms), shape: e.shape!, x: e.x!, y: e.y!, label: e.label ?? null}));
  const steps = own.filter((e) => e.action === 'reveal').map((e) => rel(e.at_ms));
  const revealAt = steps.length ? steps[0] : Math.min(12, frames);
  const Scene = v.type === 'scene' ? scenes[v.scene ?? ''] : null;
  if (v.type === 'scene' && !Scene) throw new Error(`Unknown scene: ${v.scene}`);

  return (
    <AbsoluteFill>
      {(v.type === 'commons_photo' || v.type === 'manual') && (
        <Photo visual={v} frames={frames} annotations={annotations} />
      )}
      {v.type === 'cutout' && <Cutout visual={v} annotations={annotations} />}
      {v.type === 'paper_figure' && <PaperFigure visual={v} tilt={block.id % 2 ? -1.2 : 1.2} annotations={annotations} />}
      {v.type === 'video' && <Video visual={v} blockStartMs={shot.start_ms} frames={frames} annotations={annotations} />}
      {Scene && <Scene frames={frames} steps={steps} caption={v.caption ?? ''} params={v.params} />}
      {v.type === 'quote_card' && <QuoteCard visual={v} revealAt={revealAt} />}
      {v.type === 'chart' && <Chart visual={v} revealAt={revealAt} frames={frames} />}
      {v.type === 'title_card' && <TitleCard text={block.on_screen_text ?? ''} />}
      {own
        .filter((e) => e.action === 'stamp')
        .map((e, i) => (
          <Stamp key={i} text={e.label ?? ''} at={rel(e.at_ms)} x={e.x!} y={e.y!} tilt={i % 2 ? 4 : -5} />
        ))}
      {v.credit && v.type !== 'paper_figure' && v.type !== 'video' && <CreditLine text={v.credit} />}
    </AbsoluteFill>
  );
};

// A block: its shots one after another, plus what spans the whole block (headline, sound effects).
const BlockView: React.FC<{block: Block}> = ({block}) => {
  const {fps} = useVideoConfig();
  const rel = (ms: number) => Math.max(0, msToFrame(ms - block.start_ms, fps));
  const showText = block.events.find((e) => e.action === 'show_text');
  const hasTitleCard = block.shots.some((s) => s.visual.type === 'title_card');
  // A headline belongs to the shot it appears in and leaves with it.
  const headShot = showText && block.shots.find((s) => showText.at_ms >= s.start_ms && showText.at_ms < s.end_ms);
  const headlineFrames = Math.max(1, rel(headShot ? headShot.end_ms : block.end_ms) - rel(showText ? showText.at_ms : block.start_ms));

  return (
    <AbsoluteFill>
      {block.shots.map((shot, i) => {
        const from = rel(shot.start_ms);
        const frames = Math.max(1, rel(shot.end_ms) - from);
        return (
          <Sequence key={i} from={from} durationInFrames={frames}>
            <ShotView block={block} shot={shot} frames={frames} />
          </Sequence>
        );
      })}
      {block.on_screen_text && !hasTitleCard && showText && (
        <Sequence from={rel(showText.at_ms)} durationInFrames={headlineFrames} layout="none">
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
  const {fps, durationInFrames} = useVideoConfig();
  const spans = timeline.audio.speech.map(([a, b]) => [msToFrame(a, fps), msToFrame(b, fps)]);
  const musicVolume = (f: number) => {
    // how far inside the nearest stretch of speech, in ramp units: the music dips just before a word
    const near = Math.max(0, ...spans.map(([a, b]) => Math.min(f - a + MUSIC_RAMP, b - f + MUSIC_RAMP) / MUSIC_RAMP));
    const duck = Math.min(1, near);
    const edge = Math.min(1, (f + 1) / MUSIC_IN, Math.max(0, durationInFrames - f) / MUSIC_OUT);
    return (MUSIC_OPEN + (MUSIC_UNDER - MUSIC_OPEN) * duck) * edge;
  };
  return (
    <AbsoluteFill style={{backgroundColor: color.bg}}>
      <Background />
      {timeline.blocks.map((block) => {
        const from = msToFrame(block.start_ms, fps);
        const frames = Math.max(1, msToFrame(block.end_ms, fps) - from);
        return (
          <Sequence key={block.id} from={from} durationInFrames={frames}>
            <BlockView block={block} />
          </Sequence>
        );
      })}
      {timeline.blocks.map((block, i) => {
        const prev = timeline.blocks[i - 1];
        if (!prev || !block.chapter || block.chapter === prev.chapter) return null;
        const cut = msToFrame(block.start_ms, fps);
        return (
          <Sequence key={`leak${block.id}`} from={Math.max(0, cut - LEAK_FRAMES / 2)} durationInFrames={LEAK_FRAMES}>
            <LightLeak frames={LEAK_FRAMES} seed={block.id} />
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
      {timeline.audio.music && <Audio src={staticFile(timeline.audio.music)} volume={musicVolume} loop />}
    </AbsoluteFill>
  );
};
