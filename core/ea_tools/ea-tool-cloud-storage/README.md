# Cloud Storage

Provides cloud object-storage operations for AWS S3, Google Cloud Storage (GCS), and Azure Blob Storage behind a single tool interface.

## What it does

A single `cloud_storage` tool with an `action` selector for the provider (`s3`, `gcs`, `azure`) that performs object-storage operations — upload, download, list, delete, and metadata — across the three major clouds behind one schema.

- **s3** — AWS S3 objects (via the AWS SDK).
- **gcs** — Google Cloud Storage buckets/objects.
- **azure** — Azure Blob Storage containers/blobs.

## How to use

Call `cloud_storage` with the provider action plus the operation, bucket/container, and object key. Credentials come from the configured cloud provider (env vars or the gateway config), not from chat.

## Configuration

Provider credentials via the standard cloud SDK environment variables or gateway config (`aws`, `gcp`, `azure` sections). Optional dependency group `all`: `azure-storage-blob>=12.19`, `google-cloud-storage>=2.10`.

## Requirements

Bundled with Encre Agent; the target cloud's SDK is installed on demand when the tool is first used.
