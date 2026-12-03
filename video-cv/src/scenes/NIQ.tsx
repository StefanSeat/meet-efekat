import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Circle} from '@remotion/rough-notation';
import {BrushTitle, Clip, Label, Panel, Txt, VoxBg} from '../vox';
import {InkMap, makeProjection} from '../maps';
import {C, clamp, hand, sans, serif} from '../theme';

const proj = makeProjection([[13.3, 40.8], [23.1, 46.9]], [[1300, 60], [1840, 470]]);
const ADRIA = {Serbia: C.sky, Kosovo: C.sky, Croatia: C.sky, Slovenia: C.sky, 'Bosnia and Herz.': C.sky, Montenegro: C.sky, Macedonia: C.sky};
const LETTERS = [['M', 'Metrics'], ['E', 'Economic buyer'], ['D', 'Decision criteria'], ['D', 'Decision process'], ['I', 'Identify pain'], ['C', 'Champion'], ['C', 'Competition']];
const PRODUCTS = [{t: 'SaaS platforms', c: C.blue}, {t: 'Consumer Studies', c: C.red}, {t: 'Advanced Analytics', c: C.ink}];
const CYCLE = [
  {s: 'Prospect', k: ['cold calls', 'outbound sequences', 'LinkedIn & events']},
  {s: 'Discover', k: ['inbound leads', 'discovery calls', 'MEDDICC qualifying']},
  {s: 'Propose', k: ['retail & panel data', 'tailored proposals', 'live demos']},
  {s: 'Negotiate', k: ['commercial terms', 'contracts & annexes', 'stakeholder buy-in']},
  {s: 'Close', k: ['new deals', 'renewals', 'upsell']},
];

export const NIQ: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <VoxBg>
      <div style={{position: 'absolute', inset: 0, opacity: interpolate(frame, [6, 20], [0, 1], clamp), clipPath: 'inset(40px 60px 590px 1260px round 24px)'}}>
        <InkMap proj={proj} fills={ADRIA} strokeW={2.5} />
      </div>
      <Txt x={1330} y={440} delay={22} font="hand" size={46} rot={-2}>the Adria region, 7 markets</Txt>
      <Panel src="pd/moneylender.png" x={1580} y={510} w={290} rot={5} delay={60} from="right" />
      <Clip name="niq_ws" x={1240} y={590} w={560} rot={-3} delay={50} />
      <Clip name="p49" x={1640} y={860} w={250} rot={4} delay={78} />

      <Label x={110} y={80} delay={2}>2024 – 2026 · NielsenIQ</Label>
      <BrushTitle text="Analytics & sales" x={110} y={140} size={100} delay={6} width={800} />
      <Txt x={115} y={292} delay={16} size={29} w={1140}>Strategic Analytics &amp; Insights Business Partner · Adria region · 100+ B2B clients</Txt>
      {/* What I sold */}
      <Txt x={115} y={360} delay={24} size={22} weight={900} color={C.muted}>WHAT I SOLD</Txt>
      <div style={{position: 'absolute', left: 115, top: 395, display: 'flex', gap: 18}}>
        {PRODUCTS.map((p, i) => {
          const d = 26 + i * 6;
          const s = interpolate(frame, [d, d + 10], [0, 1], {...clamp, easing: Easing.out(Easing.back(2.2))});
          return <div key={p.t} style={{background: p.c, color: '#fff', fontFamily: serif, fontSize: 40, padding: '4px 22px', transform: `scale(${s}) rotate(${i % 2 ? 1.5 : -1.5}deg)`, boxShadow: '0 6px 12px rgba(0,0,0,0.18)', whiteSpace: 'nowrap'}}>{p.t}</div>;
        })}
      </div>
      {/* MEDDICC */}
      <div style={{position: 'absolute', left: 115, top: 495, display: 'flex', gap: 10, alignItems: 'flex-start'}}>
        {LETTERS.map(([l, t], i) => {
          const d = 44 + i * 4;
          const p = interpolate(frame, [d, d + 8], [0, 1], {...clamp, easing: Easing.out(Easing.back(2.5))});
          return (
            <div key={i} style={{width: 78, transform: `scale(${p}) rotate(${(i % 2 ? 1 : -1) * 3}deg)`, textAlign: 'center'}}>
              <div style={{background: i % 2 ? C.ink : i % 3 ? C.red : C.blue, color: '#fff', fontFamily: serif, fontSize: 58, lineHeight: '76px', height: 76, border: `4px solid ${C.ink}`}}>{l}</div>
              <div style={{fontFamily: sans, fontWeight: 700, fontSize: 14, marginTop: 6, color: C.muted, lineHeight: 1.1}}>{t}</div>
            </div>
          );
        })}
        <div style={{fontFamily: hand, fontWeight: 700, fontSize: 44, color: C.ink, marginLeft: 16, marginTop: 14, opacity: interpolate(frame, [76, 86], [0, 1], clamp), transform: 'rotate(-3deg)'}}>← every deal qualified</div>
      </div>
      {/* Full sales cycle with keywords */}
      <Txt x={115} y={640} delay={84} size={22} weight={900} color={C.muted}>FULL SALES CYCLE</Txt>
      <div style={{position: 'absolute', left: 115, top: 675, display: 'flex', gap: 14}}>
        {CYCLE.map((c, i) => {
          const d = 90 + i * 10;
          const p = interpolate(frame, [d, d + 10], [0, 1], {...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1)});
          return (
            <div key={c.s} style={{width: 196, opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
              <div style={{display: 'flex', alignItems: 'baseline', gap: 6}}>
                <span style={{fontFamily: hand, fontWeight: 700, fontSize: 46, color: i === CYCLE.length - 1 ? C.red : C.ink, borderBottom: `4px solid ${i === CYCLE.length - 1 ? C.red : C.ink}`}}>{c.s}</span>
                {i < CYCLE.length - 1 ? <span style={{fontFamily: sans, fontWeight: 900, fontSize: 30, color: C.red}}>→</span> : null}
              </div>
              {c.k.map((k) => <div key={k} style={{fontFamily: sans, fontWeight: 700, fontSize: 19, color: C.muted, marginTop: 8, lineHeight: 1.1}}>· {k}</div>)}
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 150, top: 900, fontFamily: serif, fontSize: 120, lineHeight: 1, color: C.ink, opacity: interpolate(frame, [150, 158], [0, 1], clamp), transform: `scale(${interpolate(frame, [150, 162], [1.3, 1], {...clamp, easing: Easing.out(Easing.back(2))})})`, transformOrigin: 'left center'}}>
        <Circle color={C.red} strokeWidth={6} padding={{left: 14, right: 14, top: 8, bottom: 8}} progress={interpolate(frame, [164, 184], [0, 1], clamp)}>€1.2M</Circle>
      </div>
      <Txt x={560} y={930} delay={172} font="hand" size={52} rot={-3}>delivered against target in 2025</Txt>
    </VoxBg>
  );
};
