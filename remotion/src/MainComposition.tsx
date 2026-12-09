import React from 'react';
import { AbsoluteFill, Audio, Sequence, Video, staticFile, useVideoConfig } from 'remotion';
import { TimelineData } from './types';
import { BlurredMotionBg } from './components/BlurredMotionBg';
import { FramedCard } from './components/FramedCard';
import { StickerCutout } from './components/StickerCutout';
import { DataChart } from './components/DataChart';
import { ShortCaptions } from './components/ShortCaptions';
import { TalkingHeadPiP } from './components/TalkingHeadPiP';

interface Props {
  timeline?: TimelineData;
}

export const MainComposition: React.FC<Props> = ({ timeline }) => {
  const { fps } = useVideoConfig();

  if (!timeline || !timeline.blocks || timeline.blocks.length === 0) {
    return <BlurredMotionBg />;
  }

  const isShort = timeline.format === 'short';

  return (
    <AbsoluteFill style={{ backgroundColor: '#0B151E' }}>
      <BlurredMotionBg />

      {timeline.blocks.map((block) => {
        const startFrame = Math.floor((block.start_ms / 1000) * fps);
        const durationFrames = Math.max(15, Math.ceil(((block.end_ms - block.start_ms) / 1000) * fps));

        return (
          <Sequence key={block.block_id} from={startFrame} durationInFrames={durationFrames}>
            {block.visual_source === 'cutout_png' ? (
              <StickerCutout assetPath={block.asset_path} caption={block.on_screen_text} isShort={isShort} />
            ) : block.visual_source === 'remotion_chart' ? (
              <DataChart spec={block.source_target} headline={block.on_screen_text} isShort={isShort} />
            ) : block.visual_source === 'stock_broll' && block.asset_path.endsWith('.mp4') ? (
              <AbsoluteFill>
                <Video
                  src={staticFile(block.asset_path)}
                  muted
                  style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                />
              </AbsoluteFill>
            ) : block.visual_source === 'talking_head' ? (
              <TalkingHeadPiP src={block.asset_path} isShort={isShort} />
            ) : (
              <FramedCard assetPath={block.asset_path} caption={block.on_screen_text} isShort={isShort} />
            )}

            {block.sfx_cue && (
              <Audio src={staticFile(`assets/sfx/${block.sfx_cue}.wav`)} volume={0.45} />
            )}
          </Sequence>
        );
      })}

      {isShort && <ShortCaptions words={timeline.words} />}

      {timeline.has_voiceover && <Audio src={staticFile('input/voiceover.mp3')} volume={1.0} />}
    </AbsoluteFill>
  );
};
