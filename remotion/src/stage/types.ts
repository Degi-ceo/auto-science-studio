// Mirrors timeline.json version 4 (PLAN.md 4.4, studio/storyboard.py). Change both together.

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

export interface WorldSet {
  surface: string;
  surface_edge: string;
  ink: string;
  ink_soft: string;
  grain: number;
}

export interface World {
  id: string;
  sets: Record<string, WorldSet>;
  accent: string;
  stamp: string;
  print: {border: number; border_color: string; shadow: string; max_rotate: number};
  label: {font: 'serif' | 'sans'; size: number; case: 'upper' | 'as_written'};
  source_strip: {size: number};
  light_from: 'left' | 'right' | 'top';
}

export interface Place {
  x: number;
  y: number;
  w: number;
}

export interface Point {
  x: number;
  y: number;
}

export type Kind = 'print' | 'footage' | 'drawing' | 'tally' | 'route' | 'chain' | 'label';

export interface CastMember {
  id: string;
  kind: Kind;
  home: Place;
  aspect: number;
  hero?: boolean;
  src?: string;
  width?: number;
  height?: number;
  credit?: string;
  caption?: string;
  rotate?: number;
  figure?: string;
  state?: string;
  count?: number;
  from?: string;
  to?: string;
  items?: string[];
  text?: string;
  style?: 'name' | 'tick' | 'source';
  clips?: {at_ms: number; from_ms: number; to_ms: number}[];
}

export type Do = 'enter' | 'exit' | 'move' | 'state' | 'draw' | 'stamp' | 'mark' | 'label' | 'count' | 'push' | 'pull' | 'punch' | 'still';

export interface StageEvent {
  at_ms: number;
  dur_ms: number;
  do: Do;
  beat: string;
  on?: string;
  to?: string | number | Place;
  text?: string;
  shape?: 'circle' | 'arrow' | 'underline' | 'cross';
  point?: Point;
  focus?: Point;
  zoom?: number;
  highlight?: number;
  from?: 'left' | 'right' | 'top' | 'bottom' | 'fade';
}

export interface CameraKey {
  at_ms: number;
  dur_ms: number;
  cut: boolean;
  x: number;
  y: number;
  scale: number;
}

export interface Beat {
  id: string;
  start_ms: number;
  end_ms: number;
  job: string;
  question: string;
  cut: string | null;
}

export interface StageTimeline {
  version: 4;
  format: string;
  fps: number;
  width: number;
  height: number;
  duration_ms: number;
  draft: boolean;
  world: World;
  audio: {voice: string | null; music: string | null; speech: [number, number][]; drops: [number, number][]};
  sets: {at_ms: number; set: string}[];
  camera: CameraKey[];
  cast: CastMember[];
  beats: Beat[];
  events: StageEvent[];
  sfx: {at_ms: number; src: string}[];
  captions: CaptionPage[];
}
