import React from 'react';
import {GillCut} from './GillCut';
import {LineageMemory} from './LineageMemory';

// A scene is an explanation drawn in code for one episode or idea.
// `steps` are the frames (relative to the block) of the block's `reveal` cues, in order.
export interface SceneProps {
  frames: number;
  steps: number[];
  caption: string;
}

// Keys are the names used in script.json (visual.type "scene", visual.target "<key>").
export const scenes: Record<string, React.FC<SceneProps>> = {
  gill_cut: GillCut,
  lineage_memory: LineageMemory,
};
