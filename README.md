# ComfyUI KIE API Nodes

Create images, animate stills, compose music and write prompts in ComfyUI using your Kie.ai account. You can connect the nodes together or use them with images and video you already have.

## Recent updates

**0.1.21** changes how media files are handled. For Gemini, Seedance and Kling, connect the outputs of ComfyUI’s **Load Audio** or **Load Video** nodes. If a custom workflow passes a filename or path directly, switch it to a media connection. Nano Banana 3 now decodes layers from private temporary storage and checks where it saves originals.

### New in 0.1.18

- **[Nano Banana 3](web/docs/KIE_NanoBanana3_Image.md)** generates images up to 8K from a prompt and up to 14 reference images. Use a mask to edit one area, add a video link for inspiration, or choose a transparent background for a cutout.
- **[Nano Banana 3 Layer Decomposition](web/docs/KIE_NanoBanana3_LayerDecomposition.md)** splits one image into a clean background and transparent foreground layers. Each piece stays in place so you can swap the background or edit one object. The node saves the original files and a list of layers by default.
- **[GPT Image 2.6](web/docs/KIE_GPTImage_Native.md)** adds Flare, Sunburst and Economy to the GPT Image nodes. Choose an image, SVG or animated GIF where supported. With Flare and Sunburst, you can guide edits with a mask or mark up the image.

**Try it in ComfyUI.** Search for `Nano Banana 3 Layer Decomposition` and connect **Load Image** to **image**. Start with automatic splitting at 1K. Kie.ai charges for each returned layer, including the background.

Advanced layer settings let you request 3–6 layers or describe each layer separately. They’re off by default. Windows ComfyUI and live Kie.ai testing are still pending for Nano Banana 3 and GPT Image 2.6.

[Setup](#setup) · [Supported models](#supported-models) · [Node guides](web/docs/README.md) · [Example workflows](#included-example-workflows) · [Changelog](#changelog)

## Setup

1. Copy [config/kie_key.example.txt](config/kie_key.example.txt) to `config/kie_key.txt`.
2. Paste your Kie.ai API key into the copy and save it. Keep this file private.
3. Run **KIE Get Remaining Credits** in ComfyUI to check your connection and balance.

## Supported models

### Images

| Model | What you can do |
| --- | --- |
| [Nano Banana Pro](web/docs/KIE_NanoBananaPro_Image.md) | Create an image with up to eight references. |
| [Nano Banana 2](web/docs/KIE_NanoBanana2_Image.md) | Combine up to 14 references and optionally use Google Search. |
| [Nano Banana 3](web/docs/KIE_NanoBanana3_Image.md) | Generate or edit at 1K, 2K, 4K or 8K. Use up to 14 images, or up to 13 with a mask. Video references work without a mask. |
| [Nano Banana 3 Layer Decomposition](web/docs/KIE_NanoBanana3_LayerDecomposition.md) | Get a background, matching batches of foreground images and masks, the layer count and a file list. |
| [GPT Image 2, 2.5 and 2.6](web/docs/KIE_GPTImage_Native.md) | Generate from text or edit with up to 16 images. Choose Flare or Sunburst for 2.5 and 2.6, or Economy for 2.6. |
| Seedream 4.5 | [Generate from text](web/docs/KIE_Seedream45_TextToImage.md) or [edit with up to 14 images](web/docs/KIE_Seedream45_Edit.md). |
| [Flux 2 Pro and Flex](web/docs/KIE_Flux2_I2I.md) | Transform one to eight input images. |
| Grok Imagine | [Generate from text](web/docs/KIE_GrokImagine_T2I.md) or [edit a single image](web/docs/KIE_GrokImagine_I2I.md). Pass the task ID to Grok Imagine video to animate a result. |

GPT Image shows settings for the selected model and format on recent versions of ComfyUI. Existing workflows can keep using the [legacy generation](web/docs/KIE_GPTImage2_TextToImage.md) and [editing](web/docs/KIE_GPTImage2_ImageToImage.md) nodes.

### Video

| Model | What you can do |
| --- | --- |
| [Kling 2.5 Turbo Pro](web/docs/KIE_Kling25_I2V_Pro.md) | Animate a starting image and optionally supply an ending frame. |
| Kling 2.6 | Start with [text](web/docs/kie_kling26_t2v.md) or [an image](web/docs/KIE_Kling26_I2V.md), or transfer movement from a [motion reference](web/docs/KIE_Kling26Motion_I2V.md). |
| Kling 3.0 | [Transfer motion](web/docs/KIE_Kling3_Motion_I2V.md) from video to a still. The experimental [Video node](web/docs/KIE_Kling3_Video.md) supports single shots and multi-shot sequences up to 15 seconds. |
| Grok Imagine | Animate [an uploaded image or a Grok result](web/docs/KIE_GrokImagine_I2V.md), or [start with text](web/docs/KIE_GrokImagine_T2V.md). |
| [Seedance V1 Pro Fast](web/docs/KIE_SeedanceV1Pro_Fast_I2V.md) | Turn a still into a video. |
| [Seedance 1.5 Pro](web/docs/KIE_Seedance15Pro_I2V.md) | Start with a prompt or an image. |
| [Seedance 2.0 and 2.0 Fast](web/docs/KIE_Seedance2_Video.md) (experimental) | Combine prompts, first and last frames, and media references. |

### Text and music

| Model | What you can do |
| --- | --- |
| [Gemini 2.5 and 3](web/docs/KIE_Gemini3Pro_LLM.md) (experimental) | Choose Pro or Flash to write prompts or ask about images, video and audio. Google Search and reasoning options vary by model. |
| Suno V4, V4.5, V4.5 Plus, V4.5 All and V5 | Use [Basic](web/docs/KIE_Suno_Music_Basic.md) to create two songs and cover images, or [Advanced](web/docs/KIE_Suno_Music_Advanced.md) to adjust style and creativity. |

### Workflow helpers

- Check your balance with [Get Remaining Credits](web/docs/KIE_GetRemainingCredits.md).
- Split a contact sheet with [Grid Slice](web/docs/KIE_GridSlice.md), extract prompts with [Parse Prompt Grid JSON](web/docs/kie_prompt_grid.md) or reuse [prompt templates](prompts/README.md) with [System Prompt Selector](web/docs/KIE_SystemPrompt_Selector.md).
- Give references names with [Kling Elements](web/docs/KIE_Kling_Elements.md) and combine them with [Kling Elements Batch](web/docs/KIE_Kling_Elements_Batch.md).
- Check inputs before generating with [Kling 3.0 Preflight](web/docs/KIE_Kling3_Preflight.md) or [Seedance 2.0 Preflight](web/docs/KIE_Seedance2_Preflight.md). Connect the Kling preflight output to `kling_data` on the Video node.

## Included Example Workflows

Open a file from [example_workflows](example_workflows/) in ComfyUI. Some examples predate the newest nodes.

---

### 1) Node Pack Test & Reference Workflow
[Kie-AI-Nodes.json](example_workflows/Kie-AI-Nodes.json)

Use the inline notes to explore the sample nodes and their connections.

**Recommended first step:**  
Always start by running the **Credits / Account Check** node. This confirms:
- Your Kie.ai API key is installed correctly
- Your account has available credits
- The API is reachable

Once credits are confirmed, you can unmute individual node groups and test them incrementally. This workflow is designed to be a safe environment for validation, learning, and debugging before building custom graphs.

---

### 2) Nano Banana Pro Grid Workflow (Advanced Example)
[Kie-AI-Banana-Pro-Grid.json](example_workflows/Kie-AI-Banana-Pro-Grid.json)

This workflow demonstrates a more advanced use case built around **Nano Banana Pro** and grid-based image generation.

**Overview:**
- An optional *face reference image* and a required *source image* are provided
- A language model analyzes the inputs and generates structured prompts
- These prompts are used to generate a **2×2 or 3×3 grid of images**
- The resulting grid is then sliced into individual images using the Grid Slice node

**About the LLM step:**
- This workflow uses an OpenAI Chat LLM node provided by ComfyUI (not part of this node pack)
- This step incurs its own API cost
- You are free to replace this LLM with any compatible model or remove it entirely

**Why this workflow exists:**
This pattern is useful for:
- Generating multiple prompt variations from a single concept
- Creating image sets for downstream video generation
- Breaking large composite images into reusable individual assets

---

These workflows are meant as **examples**, not strict requirements.  
Feel free to adapt, simplify, or remix them to fit your own pipelines.

---

### 3) Nano Banana Pro + Nano Banana 2 Comparison Workflow
[KIE-AI-Banana-Pro-Banana-Pro.json](example_workflows/KIE-AI-Banana-Pro-Banana-Pro.json)

This workflow is focused on direct comparison between **Nano Banana Pro** and **Nano Banana 2** in a single graph.

**Overview:**
- Uses matching prompt structure to compare output behavior side by side
- Includes Nano Banana 2 runs with optional web-search grounding
- Supports reference-image driven comparisons for iterative testing

This is useful for quickly evaluating model preference by prompt type, fidelity, and cost/performance tradeoffs.

---

### 4) Kling 3.0 Motion-Control Workflow
[Kie AI - Kling 3.0 Motion.json](example_workflows/Kie%20AI%20-%20Kling%203.0%20Motion.json)

This workflow is focused on **Kling 3.0 Motion-Control** using:
- one reference image
- one motion-driver video
- an optional prompt for extra control

**Overview:**
- Transfers motion from a driver video onto the subject from a still image
- Exposes Kling 3.0 motion settings such as `character_orientation` and resolution mode
- Useful for directed image-to-video tests where identity comes from the image and movement comes from the video

Related docs:
- [`web/docs/KIE_Kling3_Motion_I2V.md`](web/docs/KIE_Kling3_Motion_I2V.md)
- [`web/docs/KIE_Kling3_Motion_I2V_Spec.md`](web/docs/KIE_Kling3_Motion_I2V_Spec.md)

## Changelog

- **0.1.21 (2026-12-19)** prevents direct file reads from audio and video path inputs, protects layer exports and adds media checks before publication. Registry checks now report which files were flagged.
- **0.1.20 (2026-12-18)** trims the install package and adds automated package and registry status checks. No node changes.
- **0.1.19 (2026-12-13)** updates the registry description to list newer models first. No node changes.
- **0.1.18 (2026-12-13)** adds Nano Banana 3 generation and layer decomposition, plus GPT Image 2.6 with controls that adapt to your chosen output format.
- 2026-10-06 (0.1.17): Added GPT Image 2.5 Flare/Sunburst selection to both GPT Image nodes, model-aware dropdowns/validation, and transparency MASK output. Existing GPT Image 2 workflow IDs are preserved. Windows ComfyUI/live verification remains pending.
- 2026-05-08: Bumped package version to 0.1.15 to trigger the ComfyUI build after GPT Image 2 verification.
- 2026-05-04: Bumped package version to 0.1.14 and added GPT Image 2 text-to-image and image-to-image nodes, including 16-image I2I upload support and KIE resolution compatibility validation.
- 2026-04-17: Bumped package version to 0.1.13, added a Seedance 2.0 model selector (`seedance-2-fast` / `seedance-2`), and marked Seedance 2.0 as experimental in the README.
- 2026-03-12: Bumped package version to 0.1.12 and fixed stale media upload caching risk by forcing unique upload filenames per run.
- 2026-03-12: Added README coverage for the Kling 3.0 Motion-Control workflow and bumped package version to 0.1.11.
- 2026-03-12: Added the Kling 3.0 Motion-Control node and synced docs/spec coverage.
- 2026-03-12: Added the Kling 3.0 Motion-Control API spec doc.
- 2026-03-07: Synced README/docs coverage for Grok Imagine T2I, I2I, T2V, and I2V, and bumped version to 0.1.10.
- 2026-03-07: Added the Grok Imagine text-to-video node and synced docs/spec references.
- 2026-03-07: Added the Grok Imagine image-to-video node and synced docs/spec references.
- 2026-03-07: Added the Grok Imagine text-to-image node and synced docs/spec references.
- 2026-03-07: Added the Grok Imagine image-to-image node and synced docs/spec references.
- 2026-03-07: Added Grok Imagine text-to-image and image-to-image API spec docs.
- 2026-02-28: Added new example workflow `KIE-AI-Banana-Pro-Banana-Pro.json` to repository docs.
- 2026-02-28: Documentation clarified Nano Banana Pro (up to 8 images) and Nano Banana 2 (up to 14 images + optional Google web search). Bumped version to 0.1.8.
- 2026-02-28: Updated Nano Banana Pro + Nano Banana 2 payload behavior to always send `image_input` (empty list when no images are connected).
- 2026-02-28: Added Nano Banana 2 image node with Google search toggle.
- 2026-01-30: Added Flux 2 Image-to-Image node (Pro/Flex) with model dropdown.
- 2026-01-30: Added Gemini 3 Pro LLM node (phase 1, experimental).
- 2026-01-30: Gemini 3 Pro LLM updated with role dropdown and media inputs (phase 1.5).
- 2026-01-30: Gemini 3 Pro LLM updated with audio input support.
- 2026-02-01: Added Suno Music nodes (Basic and Advanced), returning two songs and two cover images.
- 2026-02-11: Added Kling 3.0 video node and helper nodes for Kling elements + element batching.
- 2026-02-11: Added Kling 3.0 preflight node to validate and preview request payloads before generation.
- 2026-02-11: Standardized Kling 3 preflight/task chaining on `kling_data`.
- 2026-02-11: Updated Kling 3 payload compatibility (aspect ratio + multi-shot sound handling).
- 2026-02-11: Cleaned up README structure and added docs index coverage for all public nodes.
- 2026-02-11: Increased default async video polling timeout from 1000s to 2000s.

## About Kie.ai
Kie.ai is a unified API and model marketplace for image, video, and audio generation. This project is community-maintained and not affiliated with Kie.ai. Learn more at [https://kie.ai](https://kie.ai?ref=e7565cf24a7fad4586341a87eaf21e42).

## Credits and usage
Kie.ai uses a credit-based model for requests. There is no subscription requirement, and pay-as-you-go usage is supported.

## Debugging and job visibility
You can review request history and results at [https://kie.ai/logs](https://kie.ai/logs). Some models can take longer to finish; the default async timeout is set to 2000s to reduce false failures.

## Supporting Development

This project is built for the ComfyUI community and maintained in personal time.

If you find the nodes useful and are already planning to use **Kie.ai**, using the link below is one way to support continued development and improvements. There is no obligation, and everything works the same regardless.

👉 [https://kie.ai](https://kie.ai?ref=e7565cf24a7fad4586341a87eaf21e42)

## Sponsorship / Development

This project is developed and maintained with support from **Dreaming Computers**  
[https://dreamingcomputers.com](https://dreamingcomputers.com)

Dreaming Computers is an independent studio exploring AI, creative tooling, and automation-driven workflows. The nodes in this pack are built from practical use cases and ongoing experimentation, and are shared with the community as they evolve.

## Disclaimer
This software is provided as-is. You are responsible for managing your own API usage and credits.

## License
MIT License

Copyright (c) 2025 ComfyUI-Kie-API contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
