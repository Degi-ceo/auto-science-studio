import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {Captions} from '../components/Captions';
import {useFonts} from '../fonts';
import {color, font, layout, msToFrame} from '../theme';
import {Block, CaptionWord, Timeline} from '../types';
import {animatedScenes} from './scenes';

// Experimental 2D story-animation version of an episode, built from the same timeline.json as
// Episode: same voice, captions, block timing and sound effects; the pictures are drawn scenes.
export interface AnimatedSceneProps {
  frames: number;
  // Frame (relative to the block) where the phrase is spoken; `frac` of the block if not found.
  at: (phrase: string, frac?: number) => number;
}

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9éèàç']/g, '');

const makeAt = (block: Block, words: CaptionWord[], fps: number, frames: number) => (phrase: string, frac = 0.5) => {
  const want = phrase.split(/\s+/).map(norm).filter(Boolean);
  const toks = words.map((w) => norm(w.text));
  for (let i = 0; i + want.length <= toks.length; i++) {
    // exact word, or a prefix for longer words ("Duméril" matches "Duméril's", "So" never matches "some")
    if (want.every((t, k) => toks[i + k] === t || (t.length >= 4 && toks[i + k].startsWith(t)))) {
      return Math.max(0, msToFrame(words[i].start_ms - block.start_ms, fps));
    }
  }
  return Math.round(frames * frac);
};

const SFX_VOLUME = 0.13;

export const EpisodeAnimated: React.FC<{timeline: Timeline}> = ({timeline}) => {
  useFonts();
  const {fps} = useVideoConfig();
  const words = timeline.captions.flatMap((p) => p.words);
  const scenes = animatedScenes(timeline);
  return (
    <AbsoluteFill style={{backgroundColor: color.bg}}>
      {timeline.blocks.map((block) => {
        const from = msToFrame(block.start_ms, fps);
        const frames = Math.max(1, msToFrame(block.end_ms, fps) - from);
        const own = words.filter((w) => w.start_ms >= block.start_ms && w.start_ms < block.end_ms);
        const Scene = scenes[block.id];
        const rel = (ms: number) => Math.max(0, msToFrame(ms - block.start_ms, fps));
        return (
          <Sequence key={block.id} from={from} durationInFrames={frames}>
            {Scene ? (
              <Scene frames={frames} at={makeAt(block, own, fps, frames)} />
            ) : (
              <AbsoluteFill style={{background: '#000', color: '#fff', fontSize: 60, padding: 80}}>no scene for block {block.id}</AbsoluteFill>
            )}
            {block.events
              .filter((e) => e.action === 'sfx' && e.src)
              .map((e, i) => (
                <Sequence key={i} from={rel(e.at_ms)} layout="none">
                  <Audio src={staticFile(e.src!)} volume={SFX_VOLUME} />
                </Sequence>
              ))}
          </Sequence>
        );
      })}
      <Captions pages={timeline.captions} />
      <div style={{position: 'absolute', left: layout.margin, right: layout.margin, top: 1470, textAlign: 'center',
        fontFamily: font.body, fontWeight: 500, fontSize: 24, color: '#FFFFFF', opacity: 0.75, textShadow: '0 2px 6px rgba(0,0,0,0.8)'}}>
        Illustrated retelling · sources in the description
      </div>
      {timeline.draft && (
        <div style={{position: 'absolute', top: layout.safeTop + 10, left: layout.margin, fontFamily: font.body, fontWeight: 800,
          fontSize: 26, letterSpacing: 4, color: '#000', opacity: 0.35}}>
          DRAFT
        </div>
      )}
      {timeline.audio.voice && <Audio src={staticFile(timeline.audio.voice)} />}
      {timeline.audio.music && <Audio src={staticFile(timeline.audio.music)} volume={0.1} loop />}
    </AbsoluteFill>
  );
};
