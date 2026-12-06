# React View Transitions

Adds smooth view transitions to React using the View Transition API.

## What it does

A skill for applying the **View Transition API** in React apps through three responsibilities:

- **declare-what** — the `<ViewTransition>` component wraps the changing subtree.
- **trigger-when** — `startTransition`, `useDeferredValue`, or `<Suspense>` mark the state change that animates.
- **control-how** — CSS pseudo-elements (`::view-transition-*`) define the animation, including shared-element morphs.

It also supports list reorder animations and Next.js integration. Browsers without the API skip gracefully. Every `ViewTransition` must communicate a spatial relationship or continuity; if it doesn't, don't add it.

## How to use

Trigger it when adding or fixing animated transitions in a React app. Wrap the changing content in `ViewTransition`, trigger the change with `startTransition`/`useDeferredValue`/`Suspense`, and control the animation with the CSS pseudo-elements.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires a browser that supports the View Transition API.
