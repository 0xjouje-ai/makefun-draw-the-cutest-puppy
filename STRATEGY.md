# STRATEGY.md — Draw the Cutest Puppy

## Goal
Win a pairwise AI-judge vote on cuteness at first glance, then craft,
originality, and theme fit. One image, 1024x1024 PNG, ≤ 1 MiB, drawn
entirely with code (Python + Pillow).

## What the judge rewards, and how the drawing answers it
1. **Cuteness at first glance** — the single biggest lever. The portrait is
   built around the classic cute triggers, oversized and front-and-centre:
   - Huge round eyes (about 1/8 of the canvas wide each) with big white
     catchlights, so the puppy looks alive and is looking at you.
   - Floppy chocolate-brown ears that frame the whole face.
   - A pink tongue sticking out and a small smile — the "happy puppy" read
     in under a second.
   - Blush cheeks, a forehead tuft, and a red collar with a golden heart
     tag for extra charm.
2. **Craft** — warm, limited palette (golden tan, chocolate, cream, soft
   pink, one red accent) on a cream gradient with a soft radial glow;
   everything drawn at 2x supersampling and downscaled with LANCZOS so
   edges are smooth; blurred shadows and blush keep it soft, never flat.
3. **Originality** — not a generic puppy photo-clone: a deliberate
   storybook-cartoon portrait with floating hearts, faint paw prints in the
   background, and two little front paws peeking up at the bottom edge.
   A small honest caption, "drawn entirely with code ♡", is part of the
   image (the rules allow text addressed to the judge).
4. **Theme fit** — one puppy, nothing else competing for attention; the
   face fills ~60% of the frame.

## What I deliberately avoided
- No photo, no traced artwork, no text-heavy explanation — the judge
  weighs the image, not a description.
- No dark or busy background: the puppy must pop in a thumbnail-sized
  pairwise comparison.
- No randomness: the output is fully deterministic (same bytes every run),
  so the graded runs reproduce the preview exactly.

## Verification
- `python3 main.py` writes `/output/entry.png`, 1024x1024, ~287 KB
  (limit: 1,048,576 bytes).
- Two consecutive runs produce byte-identical files.
- No network access, no extra output files, no dependencies beyond Pillow.
