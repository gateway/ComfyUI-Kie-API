# Nano Banana 3 Layer Decomposition

Split one image into a reconstructed background and aligned transparent element layers using `nano-banana-3-layer-decomposition`. Connect a generated image or any existing RGB IMAGE. A new split does not regenerate the source artwork.

## Inputs and cost

**image** requires exactly one RGB IMAGE, uploaded as PNG up to 50 MB. **prompt** is optional multiline text, at most 2,000 characters; use it to name elements to separate. **save_originals** defaults on. **log** defaults on.

With **advanced** off (default), only `image_url` and a nonblank optional `prompt` are sent. The provider decides layer count; cost is variable. Billing counts **every returned layer including the background**.

Advanced fields are documented on the current provider guide/playground but **unverified against completed jobs in this integration**. Enable **advanced** to send ratio/resolution and activate one of these modes:

| layer_mode | Request | Expected billed count |
|---|---|---|
| Automatic | Omit `num_layers` and `layer_prompts`. | Variable. |
| Fixed count (unverified) | Integer `num_layers`, 3–6 including background. | The selected count; actual returned count determines billing. |
| Describe layers (unverified) | 3–6 nonblank lines converted to `layer_prompts`, at most 500 characters each, background first. Count is omitted. | Number of description lines; actual returned count determines billing. |

**aspect_ratio** supports the same options as [generation](KIE_NanoBanana3_Image.md); **resolution** supports `1K`, `2K`, `4K`, `8K`. These two widgets only take effect with advanced enabled. Defaults are `auto` and `1K`. Inactive mode fields, including stale saved values, are ignored. Expected count or variable cost is logged when logging is enabled. A returned count that differs from an explicit request retains the files and reports an error before associating descriptions with output files.

## Outputs and export

| Output | Meaning |
|---|---|
| background | One RGB IMAGE with the elements removed. |
| layers | Foreground RGB IMAGE batch in provider order, preserving full canvas positions. |
| masks | Matching MASK batch, **1 − alpha**. Select the same index from both batches to isolate an object. Use **1 − mask** as opacity in a compositor. |
| layer_count | Total returned images including background. |
| manifest_path | Absolute manifest path, or empty string when saving is disabled. |
| task_id | Provider task ID. |

By default originals save under `ComfyUI/output/kie/nano_banana_3/<task_id>/`: `00_background.jpg` or `.png`, then `01_element.png`, `02_element.png`, etc. Extensions come from decoded bytes. `manifest.json` records provider index, role, path, format, dimensions, alpha, byte count, requested controls and matching requested labels. It excludes result URLs, including signed URLs.

Every result URL is downloaded in order. The first result must be opaque; foregrounds must be transparent PNGs, and all canvas sizes must match. Opaque RGBA PNG backgrounds and the older RGB JPEG sample background are both accepted. The current guide says PNG backgrounds, while its earlier public sample used JPEG. Ambiguous order, missing alpha, mismatched sizes, bad images or missing downloads retain all available original files and report the manifest path. Invalid files use `.bin`. Positions are never cropped, resized or rearranged.

Layer decoding uses private job-owned temporary files, independent of exported paths. Existing task directories, symlinked export directories and filename collisions are rejected to protect existing files; export failures include the provider task ID for recovery.

Saving disabled uses temporary files and returns an empty path; no files remain after the run. Keep saving enabled when diagnosing provider results. The export is a set of original images and JSON, not a PSD. Saving the RGB foreground output alone loses alpha: use **Join Image with Alpha** with the corresponding ComfyUI mask before saving a cutout.

Downloads are streamed to disk before tensor allocation. Foreground batches are allocated once and filled one layer at a time. Large resolutions still need substantial RAM: six 8192×8192 float32 RGB+mask pairs are about **6 GiB** before decoder buffers. Start at 1K; disk-only output and PSD export are not implemented.

## Verification

Only downloads retry; createTask is submitted once per run. A failure never resubmits a paid job automatically. Retrieve the existing task before requeueing.

Mac checks cover payloads, inactive fields, counts, schemas, upload order, retry boundaries and mocked download/manifest handling without importing torch or ComfyUI. Real alpha decoding and tensor tests are supplied in `tests/test_nanobanana3_runtime.py` for the Windows ComfyUI environment and remain unrun. Native Windows export locking and reparse checks have dependency-free tests that are skipped on Mac. Windows wiring, recomposition and paid-provider behavior remain pending. No paid calls were made.

Before relying on advanced controls, compare automatic, fixed three-layer and described splits at 2K on Windows. Check returned dimensions, order, count, transparency, reconstructed composition and actual billing. [Generation documentation](KIE_NanoBanana3_Image.md) describes video and masks; Upscale and Segment are separate provider jobs and are not part of these two nodes.

Sources checked 2026-12-13: [layer API guide](https://docs.kie.ai/48242908e0), [model card and playground](https://kie.ai/nano-banana-3).
