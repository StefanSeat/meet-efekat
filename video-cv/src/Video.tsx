import React from 'react';
import {AbsoluteFill, interpolate, staticFile, useVideoConfig} from 'remotion';
import {Audio} from '@remotion/media';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {slide} from '@remotion/transitions/slide';
import {Intro} from './scenes/Intro';
import {Rome2Rio} from './scenes/Rome2Rio';
import {GlovoCRM} from './scenes/GlovoCRM';
import {GlovoStore} from './scenes/GlovoStore';
import {Africa} from './scenes/Africa';
import {NIQ} from './scenes/NIQ';
import {Outro} from './scenes/Outro';
import {Grain} from './vox';

export const SCENES = [
  {id: 'Intro', C: Intro, d: 210},
  {id: 'Rome2Rio', C: Rome2Rio, d: 165},
  {id: 'GlovoCRM', C: GlovoCRM, d: 200},
  {id: 'GlovoStore', C: GlovoStore, d: 290},
  {id: 'Africa', C: Africa, d: 230},
  {id: 'NIQ', C: NIQ, d: 330},
  {id: 'Outro', C: Outro, d: 210},
];
const T = 10;
const DIRS = ['from-right', 'from-bottom', 'from-right', 'from-left', 'from-right', 'from-bottom'] as const;

// Set to true once public/music.mp3 exists. musicStart = second of the song where the video begins.
export const MUSIC = {enabled: true, file: 'music-cokeroom.mp3', musicStart: 0, volume: 0.9};

const Music: React.FC = () => {
  const {durationInFrames, fps} = useVideoConfig();
  if (!MUSIC.enabled) return null;
  return (
    <Audio
      src={staticFile(MUSIC.file)}
      trimBefore={Math.round(MUSIC.musicStart * fps)}
      volume={(f) => MUSIC.volume * interpolate(f, [0, 15, durationInFrames - 75, durationInFrames - 1], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}
    />
  );
};

export const VideoCV: React.FC = () => (
  <AbsoluteFill>
    <Music />
    <TransitionSeries>
      {SCENES.flatMap((s, i) => {
        const seq = <TransitionSeries.Sequence key={s.id} name={s.id} durationInFrames={s.d}><s.C /></TransitionSeries.Sequence>;
        return i === 0 ? [seq] : [<TransitionSeries.Transition key={s.id + 't'} presentation={slide({direction: DIRS[i - 1]})} timing={linearTiming({durationInFrames: T})} />, seq];
      })}
    </TransitionSeries>
    <Grain />
  </AbsoluteFill>
);
export const TOTAL = SCENES.reduce((a, s) => a + s.d, 0) - T * (SCENES.length - 1);
