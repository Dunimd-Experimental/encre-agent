# HyperFrames Animation

All animation knowledge for HyperFrames — atomic motion rules, multi-phase scene blueprints, scene transitions, broader motion-design techniques, and the seven runtime adapters.

## What it does

The skill is the single source for motion knowledge: **rules** (atomic recipes), **blueprints** (multi-phase scene templates), **transitions** (scene-to-scene), **techniques** (broader motion-design patterns), and **adapters** (per-runtime APIs — GSAP default, plus Lottie, Three.js, Anime.js, CSS keyframes, Web Animations API, TypeGPU). It also covers auditing an existing composition's choreography (animation map) and 24 named text-animation effects. Everything is HyperFrames-native: a single paused timeline, seek-safe, deterministic.

## How to use

Trigger it for any motion or animation task. Pick 2–4 rules from `rules-index.md` and glue them with a single paused GSAP timeline — this is faster and produces less code than starting from a blueprint; load a blueprint when you need a multi-phase scene template. Look up the runtime-specific API (GSAP eases / Lottie player / Three.js mixer) via the adapters.

## Configuration

None required; the chosen animation runtime (GSAP by default) must be available.

## Requirements

Bundled with Encre Agent; a HyperFrames checkout with the chosen runtime.
