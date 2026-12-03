import React from 'react';
import {Composition, Folder} from 'remotion';
import {SCENES, TOTAL, VideoCV} from './Video';

const base = {width: 1920, height: 1080, fps: 30} as const;
export const RemotionRoot: React.FC = () => (
  <>
    <Folder name="Scenes">
      {SCENES.map((s) => <Composition key={s.id} id={s.id} component={s.C} durationInFrames={s.d} {...base} />)}
    </Folder>
    <Composition id="VideoCV" component={VideoCV} durationInFrames={TOTAL} {...base} />
  </>
);
