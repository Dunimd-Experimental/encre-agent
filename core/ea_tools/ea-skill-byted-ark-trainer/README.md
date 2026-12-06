# Byted Ark Trainer

Automates model training with `ark_sdk` — SFT, RFT+GRPO, and direct GRPO — plus validation and evaluation.

## What it does

A training-automation skill for the Ark (Volcano Engine) SDK. It guides the training, status-tracking, and evaluation loop:

- **Training types** — SFT with user data, RFT+GRPO, and direct GRPO.
- **Model discovery** — `arktrainerhelper.py` queries all LLM foundation models with a fuzzy name match (contains "doubao").
- **Dataset validation** — every JSONL line must be valid JSON, the file path must be absolute with no `*?[]`, the sample structure must match the model type, and required fields must exist with correct types. Multimodal resource paths / TOS / base64 formats are checked per the appendix; reasoning_content, thinking, and Function Calling are allowed only where the model type permits.

## How to use

Trigger it when the user wants to fine-tune or train a model on Ark. Run each command with `--help` to see options, validate the dataset, then launch and monitor the training run.

## Configuration

Requires `ark_sdk` credentials (Ark API key) and a valid dataset for the target model.

## Requirements

Bundled with Encre Agent; requires the `ark_sdk` package and an Ark account.
