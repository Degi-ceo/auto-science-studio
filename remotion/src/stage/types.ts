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
  /** wash (fill) of drawn figures on this set */
  wash: string;
  /** second wash of drawn figures (gills, petals) on this set */
  gill: string;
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
    /** ink of text printed on paper (quote cards), whatever the set */
    ink: string;
    /** softer ink on paper (citations) */
    ink_soft: string;
  };
  label: {
    font: Font;
    size: number;
    case: 'upper' | 'as_written';
  };
  source_strip: {
    size: number;
  };
  light_from: 'left' | 'right' | 'top';
  /** One paper-and-grain layer over the whole scene that ties photos, cutouts and type into one medium. It changes step_fps times a second, decided by the frame number (no randomness). The set's own `grain` sets the fine grain; `opacity` the coarse paper fibre. */
  texture: {
    opacity: number;
    step_fps: number;
    blend: 'multiply' | 'overlay' | 'soft-light' | 'screen';
    vignette: number;
  };
  /** Burned-in captions (9:16). Text in the set's ink with a soft halo in the set's surface colour and a soft drop shadow, no hard outline; the spoken word sits in a pill or on an underline. */
  captions: {
    font: Font;
    weight: number;
    size: number;
    case: 'upper' | 'as_written';
    halo_px: number;
    shadow: string;
    active: 'pill' | 'underline';
    active_fill: string;
    active_text: string;
  };
  /** How a cutout (a subject cut from its photo) lies on the table: a paper edge around its shape, a shadow away from the light, and an optional stop-motion boil. */
  cutout: {
    outline_px: number;
    outline_color: string;
    /** how torn the paper edge is, as a share of outline_px */
    roughness: number;
    shadow: string;
    /** null: still; otherwise the cutout jitters fps times a second, by at most these */
    boil: null | {
      fps: number;
      rotate_deg: number;
      shift_px: number;
    };
  };
  /** How an element in the background looks when something else takes the eye (timeline focus). */
  depth: {
    blur_px: number;
    brightness: number;
    opacity: number;
    ms: number;
  };
  /** A full-frame card of a few words over the table: a break in rhythm in 9:16, a chapter card in 16:9. */
  title_card: {
    font: Font;
    weight: number;
    case: 'upper' | 'as_written';
    /** opacity of the set's surface_edge laid over the table */
    scrim: number;
    /** how long the card stays when the storyboard does not take it off */
    hold_ms: {
      portrait: number;
      landscape: number;
    };
  };
  motion: {
    /** How every change on the table and every camera move eases (state.ts, storyboard.camera_at). smooth_cubic: eases in and out; editorial_snap: leaves at once and settles quickly. */
    easing: 'smooth_cubic' | 'editorial_snap';
  };
  /** Depth under every print and cutout, by default: a pool of lamp light on the desk under the object (pool: its opacity, pool_color: the light) and a tight contact shadow where it touches (CSS box-shadow). On a dark desk a plain drop shadow does not show; the light pool does. */
  lift?: {
    pool: number;
    pool_color: string;
    contact: string;
  };
  /** Discreet case-file metadata in a corner of the frame: the chapter's number and title (timeline `slate`) and the number of the exhibit on the table. */
  slate?: {
    corner: 'top_left' | 'top_right' | 'bottom_left';
    size: number;
    opacity: number;
  };
  /** Where a stamp lands on its element, as shares of the element: x the stamp's centre, y its top, w the widest it may be. Default {x: 0.5, y: 0.12, w: 0.62}: the middle of the top. A dossier stamps the corner, off the object's central detail. */
  stamp_place?: {
    x: number;
    y: number;
    w: number;
  };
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

export type Kind = 'print' | 'footage' | 'drawing' | 'tally' | 'route' | 'chain' | 'label' | 'map_route' | 'timeline_bar' | 'quote_card' | 'chart' | 'cutout' | 'title_card';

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
  /** title_card: the words on the card */
  title?: string;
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
  /** mark: its width as a fraction of the element's width; absent = the default size */
  size?: number;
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

/** serif: Source Serif 4; sans: Inter; display: Inter Tight */
export type Font = 'serif' | 'sans' | 'display';

/** Where the eye goes (studio/storyboard.py focus_track): from at_ms the element eases to this state over the world's depth.ms. Before its first entry an element is normal. */
export interface Focus {
  at_ms: number;
  on: string;
  state: 'active' | 'normal' | 'background';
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
    /** Spans [from, to] in ms where the music goes silent (storyboard 'hush'); the picture goes on. Optional: older timelines have none. */
    hushes?: [number, number][];
  };
  sets: {
    at_ms: number;
    set: string;
  }[];
  camera: CameraKey[];
  cast: CastMember[];
  beats: Beat[];
  events: StageEvent[];
  focus: Focus[];
  sfx: Sfx[];
  captions: CaptionPage[];
  /** SHA256 of everything this chapter's render depends on (studio/episode.py input_hash); the render is reused while it matches. */
  input_hash?: string;
  /** The chapter's number and title for the world's slate (build_video.py), e.g. '03 · The line goes dead'. */
  slate?: string;
}
