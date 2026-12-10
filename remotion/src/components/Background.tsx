import React from 'react';
import {AbsoluteFill} from 'remotion';
import {color} from '../theme';

export const Background: React.FC = () => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(120% 70% at 50% 38%, #13283A 0%, ${color.bg} 62%)`,
    }}
  />
);
