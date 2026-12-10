import React from 'react';
import {Composition} from 'remotion';
import exemplo from './exemplo.json';
import {totalDuration, type Timeline, type Word} from './types';
import {Video} from './Video';

type Props = {timeline: Timeline; words?: Word[]};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Video"
    component={Video as React.FC<Props>}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{timeline: exemplo as unknown as Timeline} as Props}
    calculateMetadata={({props}) => {
      const t = props.timeline;
      const fps = t.meta?.fps ?? 30;
      return {fps, width: t.meta?.width ?? 1080, height: t.meta?.height ?? 1920, durationInFrames: Math.max(1, Math.round(totalDuration(t) * fps))};
    }}
  />
);
