// Generated from schemas/timeline.v5.schema.json by `npm run gen:types` (studio/gen_types.py).
// Do not edit: change the schema and regenerate. pytest fails when the two disagree.

export interface CaptionWord {
  text: string;
  start_ms: number;
  end_ms: number;
}

/** 1-3 words shown together (studio/captions.py). */
export interface CaptionPage {
  start_ms: number;
  end_ms: number;
  words: CaptionWord[];
  /** Centre of the page in frame pixels, when the default height (theme layout.captionY) would cover a subject (studio/storyboard.py place_captions). */
  y?: number;
}

export interface WorldSet {
  surface: string;
  surface_edge: string;
  ink: string;
  ink_soft: string;
  grain: number;
}

/** The world file as loaded (schemas/world.schema.json). */
export interface World {
  id: string;
  description: string;
  sets: Record<string, WorldSet>;
  accent: string;
  stamp: string;
  print: {
    border: number;
    border_color: string;
    shadow: string;
    max_rotate: number;
  };
  label: {
    font: 'serif' | 'sans';
    size: number;
    case: 'upper' | 'as_written';
  };
  source_strip: {
    size: number;
  };
  light_from: 'left' | 'right' | 'top';
}

/** Centre and width as fractions of the frame width and height (resolved by studio/layout.py). */
export interface Place {
  x: number;
  y: number;
  w: number;
}

/** Fractions of an element's box. */
export interface Point {
  x: number;
  y: number;
}

export type Kind = 'print' | 'footage' | 'drawing' | 'tally' | 'route' | 'chain' | 'label' | 'map_route' | 'timeline_bar' | 'quote_card' | 'chart';

/** Footage plays [from_ms, to_ms] of its file from at_ms, then holds its last frame until the next clip. */
export interface Clip {
  at_ms: number;
  from_ms: number;
  to_ms: number;
}

export interface CastMember {
  id: string;
  kind: Kind;
  home: Place;
  aspect: number;
  hero?: boolean;
  src?: string;
  width?: number;
  height?: number;
  /** short credit; the licence is the last part after ' · ' */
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
  clips?: Clip[];
  /** map_route: SVG path data of the land, in box units (0..1000 wide) */
  land?: string;
  /** map_route: SVG path data of the journey, in box units */
  route?: string;
  stops?: ({
    place: string;
    x: number;
    y: number;
    /** where the name goes (studio/geo.py place_labels) */
    side: 'above' | 'below' | 'right' | 'left';
  })[];
  dates?: {
    year: number;
    text: string;
    /** 0..1 along the bar */
    at: number;
  }[];
  quote?: string;
  citation?: string;
  chart?: {
    type: 'bar' | 'line';
    unit?: string;
    points: {
      label: string;
      value: number;
      /** value / the largest value */
      share: number;
    }[];
  };
}

export type Do = 'enter' | 'exit' | 'move' | 'state' | 'draw' | 'stamp' | 'mark' | 'label' | 'count' | 'push' | 'pull' | 'punch' | 'still';

export interface StageEvent {
  at_ms: number;
  dur_ms: number;
  do: Do;
  beat: string;
  on?: string;
  /** move: a resolved place; state: a figure state; count: a number */
  to?: string | number | Place;
  text?: string;
  shape?: 'circle' | 'arrow' | 'underline' | 'cross';
  point?: Point;
  focus?: Point;
  zoom?: number;
  highlight?: number;
  from?: 'left' | 'right' | 'top' | 'bottom' | 'fade';
  why?: string;
  sound?: string;
}

/** Where the camera looks (table pixels) and how close; a move starts from wherever it is. */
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
  job: 'identify' | 'prove' | 'consequence' | 'question' | 'mood';
  question: string;
  cut: string | null;
  camera_drift: 'subtle' | 'glide' | 'none';
}

export interface Sfx {
  at_ms: number;
  src: string;
  /** Level of this effect; absent: the loud default (mix.SFX_DB). */
  gain_db?: number;
  /** A quiet sound of the world (paper, pencil, stamp) laid by the compiler; not an accent. */
  foley?: boolean;
}

/** The one contract between studio/storyboard.py and remotion/src/stage/. Python output is validated against it in pytest; remotion/src/stage/types.ts is generated from it (npm run gen:types). */
export interface StageTimeline {
  version: 5;
  format: 'short_9x16' | 'long_16x9';
  fps: number;
  width: number;
  height: number;
  /** left, top, right, bottom of the safe frame in pixels */
  safe: [number, number, number, number];
  captions_mode: 'burned' | 'srt_only';
  duration_ms: number;
  draft: boolean;
  world: World;
  audio: {
    voice: string | null;
    music: string | null;
    speech: [number, number][];
    drops: [number, number][];
  };
  sets: {
    at_ms: number;
    set: string;
  }[];
  camera: CameraKey[];
  cast: CastMember[];
  beats: Beat[];
  events: StageEvent[];
  sfx: Sfx[];
  captions: CaptionPage[];
  /** SHA256 of everything this chapter's render depends on (studio/episode.py input_hash); the render is reused while it matches. */
  input_hash?: string;
}
