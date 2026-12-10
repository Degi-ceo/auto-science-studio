import React from 'react';
import type {Timeline} from '../types';
import type {AnimatedSceneProps} from './EpisodeAnimated';
import {axolotlScenes} from './axolotl';

// Animated scenes per episode, keyed by block id. Only the axolotl pilot has them so far.
export const animatedScenes = (_timeline: Timeline): Record<number, React.FC<AnimatedSceneProps>> => axolotlScenes;
