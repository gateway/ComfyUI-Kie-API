# Nano Banana 3

Generate from a prompt, edit an image, or combine references using `nano-banana-3`. Leave **images** disconnected for text-to-image. This is a fresh job each time: to edit a previous result, connect that result as an input image.

## Inputs

| Input | Behavior |
|---|---|
| prompt | Required nonblank text, at most 20,000 characters. |
| images | Optional RGB IMAGE batch, up to 14 images in batch order. Every image is uploaded as PNG, at most 50 MB each. Overflow fails before any upload. |
| mask | Optional single MASK matching image 1. White (`1`) edits; black (`0`) protects. Requires 1–13 images, `aspect_ratio=auto`, `background=auto` and no video. Image 1 is the target; the rest are references. Encoded as grayscale PNG without reversing polarity. |
| video_url | Optional public YouTube URL or hosted MP4, MOV or WebM URL. Can accompany images. Remote file must be at most 100 MB and 10 minutes with duration metadata. Local validation checks URL shape and incompatible inputs; the provider validates remote access, metadata, size and duration. |
| aspect_ratio | `auto`, `1:1`, `2:3`, `3:2`, `1:4`, `4:1`, `3:4`, `4:3`, `4:5`, `5:4`, `1:8`, `8:1`, `9:16`, `16:9`, `21:9`. Default `auto`. |
| resolution | `1K`, `2K`, `4K`, `8K`. Default `1K`. |
| background | `auto`, `transparent`, `opaque`. Default `auto`. References always upload as PNG, meeting the provider's PNG/JPEG restriction for explicit backgrounds. |
| output_format | `auto`, `png`, `jpeg`, `webp`. Default `auto`; API callers may use `jpg`, normalized to `jpeg`. JPEG with transparent background fails before uploads. |
| log | Console progress and remaining credits. Default on. |

All connected image values must be finite floating-point RGB in `[0,1]`. RGBA tensors are rejected rather than silently flattened. Masks and every encoded source size are checked before authentication or upload. There is no Google search toggle, chat history, reasoning control or text response.

## Outputs and transparency

`image` is an RGB IMAGE batch of one; `mask` is a full-size MASK holding **1 − alpha**, and is zero for opaque images. `task_id` is the provider task ID. The returned bytes determine the format; `auto` does not imply PNG.

To save transparency, use ComfyUI **Join Image with Alpha** with `image` and `mask`, then save the RGBA result. That node accepts ComfyUI's inverse-alpha mask and performs the inversion. Other compositors may ask for opacity directly: use **1 − mask**. Saving RGB alone discards transparency.

Send the image into [Nano Banana 3 Layer Decomposition](KIE_NanoBanana3_LayerDecomposition.md) to split artwork independently of generation.

## Task handling and verification

Each run submits `createTask` once. Polling or decoding failures never cause a new paid task automatically. Artifact downloads retry up to three times. Errors after submission include the task ID; inspect/retrieve that task before requeueing, since requeueing can charge again. An uncertain createTask response is not automatically retried either.

Mac verification uses dependency-free payload, schema and mocked orchestration checks, plus compilation. Windows ComfyUI wiring and real tensor/image tests remain pending. No paid provider job was run for this implementation. On Windows run `python -m unittest discover -s tests -p test_nanobanana3_runtime.py` in the ComfyUI environment before live use.

Sources checked 2026-12-13: [generation API guide](https://docs.kie.ai/48214922e0), [model card and playground](https://kie.ai/nano-banana-3).
