import React from 'react';
import {DotCount} from './DotCount';
import {GillCut} from './GillCut';
import {KineticHeadline} from './KineticHeadline';
import {LineageMemory} from './LineageMemory';

// A scene is an explanation drawn in code for one episode or idea.
// `steps` are the frames (relative to the block) of the block's `reveal` cues, in order.
export interface SceneProps {
  frames: number;
  steps: number[];
  caption: string;
  // Only for scenes with a parameter schema in schemas/scenes/<key>.json; validated in Python.
  params?: Record<string, unknown>;
}

// Keys are the names used in script.json (visual.type "scene", visual.target "<key>").
export const scenes: Record<string, React.FC<SceneProps>> = {
  dot_count: DotCount,
  gill_cut: GillCut,
  kinetic_headline: KineticHeadline,
  lineage_memory: LineageMemory,
};
