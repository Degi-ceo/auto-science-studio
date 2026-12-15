// Mirrors timeline.json (PLAN.md 4.2). Change both together.
export type Motion = 'push_in' | 'pull_out' | 'pan_left' | 'pan_right' | 'static' | 'punch';
export type Job = 'identify' | 'prove' | 'consequence' | 'question' | 'mood';

export interface Focus {
  x: number;
  y: number;
  zoom?: number;
}

export interface ChartPoint {
  label: string;
  value: number;
  display?: string;
}

export interface Visual {
  type: 'commons_photo' | 'cutout' | 'paper_figure' | 'video' | 'scene' | 'quote_card' | 'chart' | 'title_card' | 'manual';
  src?: string;
  width?: number;
  height?: number;
  focus?: Focus;
  motion?: Motion;
  job?: Job;
  credit?: string;
  label?: string | null;
  segments?: {at_ms: number; from_ms: number; rate: number}[];
  scene?: string;
  caption?: string;
  params?: Record<string, unknown>;
  figure?: {citation: string; license: string};
  quote?: {text: string; highlight?: string | null; citation: string};
  chart?: {
    kind: 'bar' | 'line' | 'stat';
    title?: string | null;
    unit?: string | null;
    points: ChartPoint[];
    source: string;
  };
}

export interface TimelineEvent {
  at_ms: number;
  action: 'show_text' | 'sfx' | 'annotate' | 'reveal' | 'stamp';
  src?: string;
  shape?: 'arrow' | 'circle' | 'underline';
  x?: number;
  y?: number;
  label?: string | null;
}

export interface Shot {
  start_ms: number;
  end_ms: number;
  visual: Visual;
  why?: string | null;
}

export interface Block {
  id: number;
  chapter: string | null;
  start_ms: number;
  end_ms: number;
  shots: Shot[];
  on_screen_text: string | null;
  events: TimelineEvent[];
}

export interface CaptionWord {
  text: string;
  start_ms: number;
  end_ms: number;
}

export interface CaptionPage {
  start_ms: number;
  end_ms: number;
  words: CaptionWord[];
}

export interface Timeline {
  version: number;
  format: 'short';
  fps: number;
  width: number;
  height: number;
  duration_ms: number;
  draft: boolean;
  audio: {voice: string | null; music: string | null; speech: [number, number][]};
  blocks: Block[];
  captions: CaptionPage[];
}
