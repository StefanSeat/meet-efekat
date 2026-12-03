# Video CV (Remotion)

Vox-style animated video CV, about 53 seconds, 1920x1080 at 30 fps.

## Run

```bash
npm install
npx remotion studio        # preview
npx remotion render VideoCV out/video-cv.mp4 --crf=18
```

## Music

The music file is not in the repo (copyright). Put an mp3 in `public/` and set
`MUSIC.file` in `src/Video.tsx`, or set `MUSIC.enabled` to `false`.

## Structure

- `src/scenes/`: one file per segment (Intro, Rome2Rio, GlovoCRM, GlovoStore, Africa, NIQ, Outro)
- `src/Video.tsx`: scene order, lengths, transitions, music
- `src/vox.tsx`: collage components (torn photos, cutouts, brush titles, labels, arrows)
- `src/maps.tsx`: maps (d3-geo + world-atlas)
- `public/pd/`: public domain images (Wikimedia Commons, incl. Monet, Manet, Caillebotte, Massys)
- `tools/`: Python scripts used to make cutouts and torn-paper assets
