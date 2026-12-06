# GSAP Plugins

Official GSAP skill for GSAP plugins — registration, ScrollToPlugin, ScrollSmoother, Flip, Draggable, Inertia, Observer, SplitText, ScrambleText, SVG and physics plugins, CustomEase, EasePack, CustomWiggle, CustomBounce, and GSDevTools.

## What it does

The skill covers the full plugin surface and how to register it. Every GSAP plugin is **free**, including for commercial use — since Webflow's acquisition of GSAP, no plugin requires a membership, license key, or auth token (this includes formerly Club-only plugins like SplitText and MorphSVG). Register each plugin once with `gsap.registerPlugin()` so GSAP (and bundlers) include it. ScrollTrigger has its own skill (`gsap-scrolltrigger`).

## How to use

Trigger it when using or reviewing code that uses GSAP plugins: registering plugins, scroll-to, flip/FLIP animations, draggable elements, SVG (DrawSVG, MorphSVG, MotionPath), text (SplitText, ScrambleText), physics, easing plugins (CustomEase, EasePack, CustomWiggle, CustomBounce), or GSDevTools. Consult the relevant section for the plugin's usage.

## Configuration

None required; GSAP plugins are installed as npm packages.

## Requirements

Bundled with Encre Agent; the specific GSAP plugin packages must be installed.
