# Slideshow

Authors a HyperFrames slideshow — a navigable deck with discrete slides, fragment reveals, branching hotspots, speaker notes, and presenter mode. The output is a running deck, not an MP4.

## What it does

A HyperFrames slideshow is a normal HyperFrames composition (scenes, clips, GSAP timelines) plus one extra ingredient: a **JSON island** that declares which scenes are slides and how they connect. The player's `SlideshowController` reads the island and turns the continuous timeline into a discrete, navigable deck.

The two pieces are the composition and the slideshow island. The full authoring contract, schema tables, and a complete worked example live in `references/authoring-contract.md` — read that before authoring anything non-trivial. It covers slide writing rules, fragments and branching, validation, and handoff.

## How to use

Trigger when the user wants a runnable deck with discrete slides, built-in navigation, presenter mode, editable speaker notes, or shared media handling. For page conversions, preserve the original page's design, motion, and media behavior while translating page movement into slide-to-slide transitions — do **not** implement until the user says yes.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires a HyperFrames environment.
