# Nano Banana 3 for ComfyUI

Research and implementation notes, 2026-12-13. No paid jobs or Windows runtime tests.

## Workflow

Connect Load Image or an image batch to Nano Banana 3. Leave images disconnected for text-only generation. Route its result or any existing image into Nano Banana 3 Layer Decomposition. Users can run a new split without regenerating the artwork.

The [KIE card](https://kie.ai/nano-banana-3) also lists Upscale and Segment. Segment is useful for named or marked cutouts without a reconstructed background. Keep those separate. Neither primary job documents chat history, reasoning settings or a text reply. For iterative edits, pass the prior image into a fresh job. Omit Nano Banana 2's google_search toggle.

## Nano Banana 3

Use [nano-banana-3](https://docs.kie.ai/48214922e0) through the pack's createTask and polling helpers. Proposed defaults are auto where available and 1K for resolution.

| Widget or socket | Request and validation |
|---|---|
| prompt | Required multiline text, nonblank, up to 20,000 characters |
| images | Optional IMAGE batch to image_input in order, up to 14 images, 50 MB each. Upload as PNG. Reject overflow before upload. |
| mask | Optional MASK to mask_url. Encode a grayscale PNG matching image 1, white editable, black protected. Require 1–13 total images including the target. Lock aspect_ratio and background to auto. Reject video. |
| video_url | Optional public YouTube link or hosted MP4, MOV or WebM with duration metadata, at most 100 MB and 10 minutes. Can accompany images. |
| aspect_ratio | auto, 1:1, 2:3, 3:2, 1:4, 4:1, 3:4, 4:3, 4:5, 5:4, 1:8, 8:1, 9:16, 16:9, 21:9 |
| resolution | 1K, 2K, 4K, 8K |
| background | auto, transparent, opaque. Explicit backgrounds require PNG or JPEG inputs. |
| output_format | auto, png, jpeg, webp. Normalize jpg to jpeg. Reject explicit JPEG with transparency. |
| log | Local boolean following existing nodes |

Return image (IMAGE), mask (MASK, inverse alpha, zero for opaque), task_id (STRING). Detect format from bytes. Join image and mask into RGBA before saving a transparent image.

## Nano Banana 3 Layer Decomposition

Use [nano-banana-3-layer-decomposition](https://docs.kie.ai/48242908e0). Require exactly one IMAGE to image_url, PNG or JPEG up to 50 MB. Optional multiline prompt up to 2,000 characters.

**Documentation update.** The [updated API guide](https://docs.kie.ai/48242908e0) now agrees with the [playground](https://kie.ai/nano-banana-3?model=nano-banana-3-layer-decomposition) on aspect_ratio, resolution, num_layers and layer_prompts. The default request uses image_url and optional prompt. Keep advanced options opt-in pending live verification.

| Local mode | Provider fields |
|---|---|
| Automatic | Omit count and descriptions |
| Fixed count | Integer num_layers of 3, 4, 5 or 6 including background. |
| Describe layers | Convert lines to 3–6 nonblank layer_prompts, each up to 500 characters, background first. Disable count. Verify omission versus explicit auto. |

The card lists billing per returned image including the background. Show expected count for explicit modes and indicate variable cost for automatic mode.

### Output and export

Checked the [sample background](https://static.aiquickdraw.com/tools/example/1796802462603_VAe4Uu6y.jpeg) and all four accompanying PNGs. All five files were 1024 × 1024. The background was RGB JPEG and the elements were 8-bit RGBA PNGs.

The updated API guide specifies an opaque PNG background. Support both formats and check actual transparency when identifying the background.

- Return background (IMAGE), layers (foreground IMAGE batch), masks (matching MASK batch), layer_count (INT including background), manifest_path and task_id (STRING). Select the same index in both batches to isolate an object. Use 1 − mask as opacity when compositing.
- Download every resultJson.resultUrls entry in order. Check format, alpha and dimensions before stacking. Preserve canvas positions. If background identification or sizes are ambiguous, retain files and report the issue.
- Propose save_originals enabled by default under ComfyUI output/kie/nano_banana_3/<task_id>/. Write original bytes as 00_background.jpg, 01_element.png and so on with actual extensions. Record provider index, role, local path, dimensions and requested labels in manifest.json. Exclude signed URLs. Return an empty path if disabled.
- Consider disk-only export for large jobs. Six 8192 × 8192 float32 RGB and mask pairs require 6 GiB before intermediate copies. A future viewer or PSD writer can read the manifest offline.

## Implementation and verification

Add kie_api/nanobanana3.py following kie_api/nanobanana2.py for uploads, polling and credits. Replace first-result-only handling with complete iteration. Reuse _image_bytes_to_tensor_and_mask from kie_api/images.py and follow kie_api/gpt_image_media.py for storage. Register both classes in nodes.py and update web/docs and README.

Check payloads for ordered references, mask polarity and limits, incompatible controls, inactive defaults and prompt counts. Test mocked downloads for alpha, missing files, mismatched dimensions and order. Retry downloads without resubmitting paid jobs. Use static checks on Mac. On Windows verify wiring, transparency and recomposition. Compare automatic output with an explicit three-layer request and a described split at 2K. Check dimensions, order, count and billing before advertising advanced controls.
