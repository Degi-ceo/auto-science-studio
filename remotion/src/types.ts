export interface ScriptBlock {
  block_id: number;
  chapter: string;
  narration: string;
  tone_note: string;
  visual_source:
    | 'wikimedia_photo'
    | 'pubmed_highlight'
    | 'remotion_chart'
    | 'stock_broll'
    | 'cutout_png'
    | 'nasa_svs'
    | 'talking_head';
  source_target: string;
  highlight_quote: string | null;
  on_screen_text: string | null;
  sfx_cue: 'whoosh' | 'pop' | 'bass_hit' | null;
  asset_path: string;
  start_ms: number;
  end_ms: number;
}

export interface WordTiming {
  word: string;
  start_ms: number;
  end_ms: number;
}

export interface TimelineData {
  format: 'short' | 'long';
  has_voiceover: boolean;
  total_duration_ms: number;
  blocks: ScriptBlock[];
  words: WordTiming[];
}
