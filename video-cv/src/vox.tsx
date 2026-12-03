import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, clamp, hand, sans, serif} from './theme';

const ease = Easing.bezier(0.16, 1, 0.3, 1);

// Crumpled grid paper with faint newspaper print and slow drift
export const VoxBg: React.FC<{children?: React.ReactNode; drift?: number}> = ({children, drift = 1}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.paper, overflow: 'hidden'}}>
      <Img src={staticFile('bg_grid.jpg')} style={{position: 'absolute', left: -140 + frame * 0.25 * drift, top: -80, width: 2200, height: 1240}} />
      <Img src={staticFile('news.png')} style={{position: 'absolute', left: -200 - frame * 0.4 * drift, top: -60, width: 2200, height: 1240}} />
      <AbsoluteFill style={{transform: `scale(${1 + frame * 0.00025})`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <Img src={staticFile('paper.jpg')} style={{position: 'absolute', left: -((frame * 37) % 200), top: -((frame * 53) % 120), width: 2200, height: 1240, mixBlendMode: 'multiply', opacity: 0.22}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(30,20,10,0.22) 100%)'}} />
    </AbsoluteFill>
  );
};

export const Blob: React.FC<{x: number; y: number; r: number; delay: number; color?: string}> = ({x, y, r, delay, color = C.blue}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - delay, fps, config: {damping: 15}});
  const wob = Math.sin(frame / 18) * 0.015;
  return <div style={{position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', background: color, transform: `scale(${s * (1 + wob)})`}} />;
};

// Rough brush stroke shape (deterministic)
const brushPath = (w: number, h: number, seed: string) => {
  const n = 26;
  const top: string[] = [];
  const bot: string[] = [];
  for (let i = 0; i <= n; i++) {
    const x = (w * i) / n;
    top.push(`${x},${h * 0.08 + random(seed + 't' + i) * h * 0.12}`);
    bot.push(`${w - x},${h * 0.92 - random(seed + 'b' + i) * h * 0.12}`);
  }
  return `M${-8},${h * 0.2} L${top.join(' L')} L${w + 10},${h * 0.5} L${bot.join(' L')} L${-12},${h * 0.75} Z`;
};

export const BrushTitle: React.FC<{text: React.ReactNode; x: number; y: number; size: number; delay: number; width: number; color?: string; brush?: boolean; brushColor?: string}> = ({text, x, y, size, delay, width, color, brush = true, brushColor = C.blue}) => {
  const textColor = color ?? (brush ? '#fbf7ee' : C.ink);
  const frame = useCurrentFrame();
  const reveal = interpolate(frame, [delay, delay + 14], [0, 100], {...clamp, easing: ease});
  const textIn = interpolate(frame, [delay + 4, delay + 16], [0, 1], clamp);
  const h = size * 1.25;
  return (
    <div style={{position: 'absolute', left: x, top: y, height: h}}>
      {brush ? (
        <svg width={width} height={h} style={{position: 'absolute', left: -size * 0.25, top: size * 0.06, overflow: 'visible', clipPath: `inset(0 ${100 - reveal}% 0 0)`}}>
          <path d={brushPath(width, h, String(text))} fill={brushColor} />
        </svg>
      ) : null}
      <div style={{position: 'relative', fontFamily: serif, fontSize: size, lineHeight: 1.25, color: textColor, whiteSpace: 'nowrap', opacity: textIn, transform: `translateY(${(1 - textIn) * 20}px)`}}>{text}</div>
    </div>
  );
};

export const Txt: React.FC<{children: React.ReactNode; x: number; y: number; delay: number; size?: number; w?: number; font?: 'serif' | 'sans' | 'hand'; color?: string; weight?: number; rot?: number; align?: 'left' | 'center' | 'right'}> = ({children, x, y, delay, size = 44, w, font = 'sans', color = C.ink, weight = 700, rot = 0, align = 'left'}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + 12], [0, 1], {...clamp, easing: ease});
  const fam = font === 'serif' ? serif : font === 'hand' ? hand : sans;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, fontFamily: fam, fontSize: size, fontWeight: font === 'serif' ? 400 : weight, lineHeight: 1.15, color, opacity: p, transform: `translateY(${(1 - p) * 24}px) rotate(${rot}deg)`, textAlign: align}}>{children}</div>
  );
};

export const Label: React.FC<{children: React.ReactNode; x: number; y: number; delay: number; size?: number; bg?: string; color?: string; rot?: number}> = ({children, x, y, delay, size = 30, bg = C.ink, color = '#fff', rot = -1.5}) => {
  const frame = useCurrentFrame();
  const w = interpolate(frame, [delay, delay + 10], [0, 100], {...clamp, easing: ease});
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `rotate(${rot}deg)`, clipPath: `inset(-10px ${100 - w}% -10px 0)`}}>
      <div style={{background: bg, color, fontFamily: sans, fontWeight: 900, fontSize: size, padding: `${size * 0.22}px ${size * 0.5}px`, letterSpacing: 2.5, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{children}</div>
    </div>
  );
};

// Torn B&W newspaper-style clipping
export const Clip: React.FC<{name: string; x: number; y: number; w: number; rot: number; delay: number; z?: number}> = ({name, x, y, w, rot, delay}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - delay, fps, config: {damping: 13, stiffness: 150}});
  if (frame < delay) return null;
  return (
    <Img src={staticFile(`clip/${name}.png`)} style={{
      position: 'absolute', left: x, top: y, width: w,
      filter: `drop-shadow(0 ${interpolate(s, [0, 1], [30, 8])}px ${interpolate(s, [0, 1], [30, 10])}px rgba(20,15,10,0.35))`,
      transform: `translateY(${(1 - s) * -50}px) scale(${interpolate(s, [0, 1], [1.2, 1])}) rotate(${interpolate(s, [0, 1], [rot * 3, rot])}deg)`,
      opacity: interpolate(s, [0, 0.2], [0, 1], clamp),
    }} />
  );
};

// Cut-out person (grayscale + yellow outline) sliding in with a slight float
export const Cutout: React.FC<{name: string; x: number; y: number; h: number; delay: number; from?: 'left' | 'right' | 'bottom'}> = ({name, x, y, h, delay, from = 'bottom'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - delay, fps, config: {damping: 16, stiffness: 110}});
  const dx = from === 'left' ? -700 : from === 'right' ? 700 : 0;
  const dy = from === 'bottom' ? 700 : 0;
  const float = Math.sin(frame / 30) * 6;
  return (
    <Img src={staticFile(`cut/${name}.png`)} style={{position: 'absolute', left: x, top: y, height: h, filter: 'drop-shadow(0 12px 18px rgba(27,26,24,0.28))', transform: `translate(${(1 - s) * dx}px, ${(1 - s) * dy + float}px)`}} />
  );
};

// Hand-drawn arrow, drawn on over time
export const Arrow: React.FC<{d: string; delay: number; dur?: number; color?: string; dashed?: boolean; width?: number; head?: boolean}> = ({d, delay, dur = 18, color = C.ink, dashed = false, width = 5, head = true}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + dur], [0, 1], {...clamp, easing: Easing.bezier(0.33, 1, 0.68, 1)});
  const id = 'm' + Math.abs(d.length * 31 + delay);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible', pointerEvents: 'none'}}>
      <defs>
        <mask id={id}>
          <path d={d} fill="none" stroke="#fff" strokeWidth={width + 8} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - p} strokeLinecap="round" />
        </mask>
        <marker id={id + 'h'} viewBox="0 0 20 20" refX="10" refY="10" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M2,3 L12,10 L2,17" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
        </marker>
      </defs>
      <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray={dashed ? '14 12' : undefined} mask={`url(#${id})`} />
      {head && p > 0.97 ? <path d={d} fill="none" stroke="none" markerEnd={`url(#${id}h)`} /> : null}
    </svg>
  );
};

// Red rubber stamp that slams in
export const Stamp: React.FC<{children: React.ReactNode; x: number; y: number; delay: number; size?: number; rot?: number; color?: string}> = ({children, x, y, delay, size = 40, rot = -8, color = C.red}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame < delay) return null;
  const s = spring({frame: frame - delay, fps, config: {damping: 9, stiffness: 220}});
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `rotate(${rot}deg) scale(${interpolate(s, [0, 1], [2.4, 1])})`, opacity: interpolate(s, [0, 0.3], [0, 0.92], clamp)}}>
      <div style={{border: `${size * 0.12}px solid ${color}`, borderRadius: 8, padding: `${size * 0.2}px ${size * 0.45}px`, color, fontFamily: sans, fontWeight: 900, fontSize: size, letterSpacing: 3, textTransform: 'uppercase', whiteSpace: 'nowrap', mixBlendMode: 'multiply'}}>{children}</div>
    </div>
  );
};

export const Count: React.FC<{to: number; from?: number; start: number; dur?: number; prefix?: string; suffix?: string; decimals?: number}> = ({to, from = 0, start, dur = 26, prefix = '', suffix = '', decimals = 0}) => {
  const frame = useCurrentFrame();
  const v = interpolate(frame, [start, start + dur], [from, to], {...clamp, easing: Easing.bezier(0.22, 1, 0.36, 1)});
  return <>{prefix}{v.toLocaleString('en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals})}{suffix}</>;
};

// Map pin
export const Pin: React.FC<{x: number; y: number; delay: number; size?: number; color?: string; label?: string; labelSide?: 'right' | 'left'}> = ({x, y, delay, size = 56, color = C.red, label, labelSide = 'right'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame < delay) return null;
  const s = spring({frame: frame - delay, fps, config: {damping: 10}});
  return (
    <div style={{position: 'absolute', left: x - size / 2, top: y - size * 1.3, transform: `translateY(${(1 - s) * -80}px)`, opacity: interpolate(s, [0, 0.2], [0, 1], clamp)}}>
      <svg width={size} height={size * 1.3} viewBox="0 0 140 182">
        <path d="M70 0C31 0 0 31 0 70c0 49 70 110 70 110s70-61 70-110C140 31 109 0 70 0z" fill={color} stroke={C.ink} strokeWidth="8" />
        <circle cx="70" cy="68" r="26" fill="#fff" stroke={C.ink} strokeWidth="6" />
      </svg>
      {label ? (
        <div style={{position: 'absolute', top: size * 0.15, [labelSide === 'right' ? 'left' : 'right']: size + 8, fontFamily: hand, fontWeight: 700, fontSize: size * 0.75, color: C.ink, whiteSpace: 'nowrap'}}>{label}</div>
      ) : null}
    </div>
  );
};

// Torn collage panel (public-domain artwork or photo) that slaps onto the page
export const Panel: React.FC<{src: string; x: number; y: number; w: number; rot: number; delay: number; from?: 'left' | 'right' | 'top' | 'bottom' | 'drop'; shadow?: boolean}> = ({src, x, y, w, rot, delay, from = 'drop', shadow = true}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame < delay) return null;
  const s = spring({frame: frame - delay, fps, config: {damping: 15, stiffness: 160}});
  const off = {left: [-900, 0], right: [900, 0], top: [0, -800], bottom: [0, 800], drop: [0, -40]}[from];
  return (
    <Img src={staticFile(src)} style={{
      position: 'absolute', left: x, top: y, width: w,
      filter: shadow ? 'drop-shadow(0 10px 14px rgba(20,15,10,0.32))' : undefined,
      transform: `translate(${(1 - s) * off[0]}px, ${(1 - s) * off[1]}px) rotate(${interpolate(s, [0, 1], [rot * 2.2, rot])}deg) scale(${from === 'drop' ? interpolate(s, [0, 1], [1.18, 1]) : 1})`,
      opacity: interpolate(s, [0, 0.15], [0, 1], clamp),
    }} />
  );
};

// Dashed hand-drawn swoosh line (white or colored), drawn on
export const Swoosh: React.FC<{d: string; delay: number; color?: string; width?: number; dur?: number}> = ({d, delay, color = '#fff', width = 4, dur = 20}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + dur], [0, 1], clamp);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible', pointerEvents: 'none'}}>
      <defs><clipPath id={'sw' + delay + d.length}><rect x={0} y={0} width={1920 * p} height={1080} /></clipPath></defs>
      <path d={d} fill="none" stroke={color} strokeWidth={width} strokeDasharray="10 9" strokeLinecap="round" clipPath={`url(#sw${delay}${d.length})`} />
    </svg>
  );
};
