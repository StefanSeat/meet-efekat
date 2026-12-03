import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Circle} from '@remotion/rough-notation';
import {Arrow, BrushTitle, Panel, Clip, Count, Label, Stamp, Txt, VoxBg} from '../vox';
import {C, clamp, sans, serif} from '../theme';

const Stat: React.FC<{x: number; y: number; w?: number; delay: number; big: React.ReactNode; small: string; rot?: number}> = ({x, y, w = 330, delay, big, small, rot = 0}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + 12], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.8))});
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, background: '#fff', padding: '26px 28px', boxSizing: 'border-box', boxShadow: '0 10px 24px rgba(0,0,0,0.15)', transform: `rotate(${rot}deg) scale(${p})`, borderTop: `14px solid ${C.blue}`}}>
      <div style={{fontFamily: serif, fontSize: 76, lineHeight: 1, color: C.ink, whiteSpace: 'nowrap'}}>{big}</div>
      <div style={{fontFamily: sans, fontWeight: 700, fontSize: 26, color: C.muted, marginTop: 10, letterSpacing: 1}}>{small}</div>
    </div>
  );
};

export const GlovoStore: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <VoxBg>
      <Panel src="pd/fruit.png" x={930} y={20} w={560} rot={-5} delay={2} from="right" />
      <Clip name="p25" x={1420} y={110} w={440} rot={5} delay={10} />
      <Clip name="p28" x={1440} y={520} w={400} rot={-4} delay={20} />
      <Label x={130} y={110} delay={2}>2021 – 2023 · Category Manager</Label>
      <BrushTitle text="Glovo Store" x={130} y={180} size={130} delay={6} width={700} />
      <Txt x={135} y={360} delay={18} size={44} w={900}>Launched Serbia's first e-commerce grocery service, with 3 micro-fulfilment centres in Belgrade</Txt>
      <Stamp x={760} y={250} delay={34} size={36} rot={-10}>First in Serbia</Stamp>
      <Stat x={120} y={540} w={270} delay={50} rot={-2} big={<Count to={3000} start={50} suffix="+" />} small="SKUs IN ASSORTMENT" />
      <Stat x={410} y={560} w={270} delay={58} rot={1.5} big={<Count to={200} start={60} prefix="€" suffix="K" />} small="SALES PER MONTH" />
      <Stat x={700} y={540} w={385} delay={66} rot={-1} big={<><span style={{color: C.muted}}>€8</span>→<Count to={19.5} from={8} start={74} decimals={1} prefix="€" /></>} small="AVERAGE ORDER VALUE" />
      <Stat x={1105} y={565} w={290} delay={76} rot={2} big={<Count to={100} start={76} suffix="+" />} small="DIRECT SUPPLIERS SIGNED" />
      <div style={{position: 'absolute', left: 160, top: 850, fontFamily: serif, fontSize: 92, color: C.ink, lineHeight: 1, opacity: interpolate(frame, [110, 120], [0, 1], clamp)}}>
        <Circle color={C.red} strokeWidth={6} padding={{left: 14, right: 14, top: 14, bottom: 14}} progress={interpolate(frame, [124, 144], [0, 1], clamp)}>#1 globally</Circle>
      </div>
      <Txt x={640} y={860} delay={128} font="hand" size={52} w={560} rot={-2}>top KPI score of any Glovo category manager, 2022/23</Txt>
      <Arrow d="M 1180 880 C 1240 840, 1270 800, 1290 760" delay={150} color={C.ink} />
    </VoxBg>
  );
};
