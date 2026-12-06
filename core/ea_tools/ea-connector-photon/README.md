# Photon

Connects Encre Agent to the Photon Spectrum (iMessage) platform for messaging and interaction.

## What it does

A Photon Spectrum iMessage platform adapter. Both directions of traffic flow through a small supervised Node sidecar (`sidecar/index.mjs`) that runs the `spectrum-ts` SDK.

- The `spectrum-ts` SDK speaks to the Photon service.
- The adapter maps inbound messages from the sidecar onto the shared message model.
- Agent replies are relayed back through the sidecar.

## How to use

Enable the Photon connector in the gateway config and supply the project ID and project secret. The sidecar connects to Photon Spectrum and the adapter handles the message relay.

## Configuration

Required environment variables: `PHOTON_PROJECT_ID`, `PHOTON_PROJECT_SECRET`. Optional dependency group `all`: `httpx>=0.27`.

## Requirements

Bundled with Encre Agent; requires a Node.js runtime for the `spectrum-ts` sidecar and Photon Spectrum credentials.
