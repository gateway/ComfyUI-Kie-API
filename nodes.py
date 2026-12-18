import json
import os
import time

import torch

from .kie_api.auth import _load_api_key
from .kie_api.credits import _fetch_remaining_credits, _log_remaining_credits
from .kie_api.nanobanana import (
    ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS,
    RESOLUTION_OPTIONS,
    _log,
    run_nanobanana_image_job,
)
from .kie_api.nanobanana2 import (
    ASPECT_RATIO_OPTIONS as NANOBANANA2_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as NANOBANANA2_OUTPUT_FORMAT_OPTIONS,
    RESOLUTION_OPTIONS as NANOBANANA2_RESOLUTION_OPTIONS,
    run_nanobanana2_image_job,
)
from .kie_api.nanobanana3 import run_nanobanana3_image_job, run_nanobanana3_layer_job
from .kie_api.nanobanana3_options import (
    ASPECT_RATIO_OPTIONS as NANOBANANA3_ASPECT_RATIO_OPTIONS,
    RESOLUTION_OPTIONS as NANOBANANA3_RESOLUTION_OPTIONS,
    BACKGROUND_OPTIONS as NANOBANANA3_BACKGROUND_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as NANOBANANA3_OUTPUT_FORMAT_OPTIONS,
    LAYER_MODE_OPTIONS as NANOBANANA3_LAYER_MODE_OPTIONS,
)
from .kie_api.gpt_image_options import (
    ASPECT_RATIO_OPTIONS as GPT_IMAGE2_ASPECT_RATIO_OPTIONS,
    RESOLUTION_OPTIONS as GPT_IMAGE2_RESOLUTION_OPTIONS,
    BACKGROUND_OPTIONS as GPT_IMAGE_BACKGROUND_OPTIONS,
    DEFAULT_MODEL as GPT_IMAGE_DEFAULT_MODEL,
    MODEL_OPTIONS as GPT_IMAGE_MODEL_OPTIONS,
    model_widget_options as gpt_image_widget_options,
    generation_widgets as gpt_image_generation_widgets,
)
from .kie_api.gpt_image2 import (
    run_gpt_image2_image_to_image,
    run_gpt_image2_text_to_image,
)
from .kie_api.seedream45_t2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM_ASPECT_RATIO_OPTIONS,
    QUALITY_OPTIONS as SEEDREAM_QUALITY_OPTIONS,
    run_seedream45_text_to_image,
)
from .kie_api.seedream5_t2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM5_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_OUTPUT_FORMAT_OPTIONS,
    QUALITY_OPTIONS as SEEDREAM5_QUALITY_OPTIONS,
    run_seedream5_pro_text_to_image,
)
from .kie_api.seedream5_i2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM5_I2I_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_I2I_OUTPUT_FORMAT_OPTIONS,
    QUALITY_OPTIONS as SEEDREAM5_I2I_QUALITY_OPTIONS,
    run_seedream5_pro_image_to_image,
)
from .kie_api.seedream5_lite_t2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM5_LITE_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_LITE_OUTPUT_FORMAT_OPTIONS,
    QUALITY_OPTIONS as SEEDREAM5_LITE_QUALITY_OPTIONS,
    run_seedream5_lite_text_to_image,
)
from .kie_api.seedream5_lite_i2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM5_LITE_I2I_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_LITE_I2I_OUTPUT_FORMAT_OPTIONS,
    QUALITY_OPTIONS as SEEDREAM5_LITE_I2I_QUALITY_OPTIONS,
    run_seedream5_lite_image_to_image,
)

from .kie_api.seedream5_flash_t2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM5_FLASH_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_FLASH_OUTPUT_FORMAT_OPTIONS,
    SIZE_OPTIONS as SEEDREAM5_FLASH_SIZE_OPTIONS,
    run_seedream5_flash_text_to_image,
)
from .kie_api.seedream5_flash_i2i import (
    ASPECT_RATIO_OPTIONS as SEEDREAM5_FLASH_I2I_ASPECT_RATIO_OPTIONS,
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_FLASH_I2I_OUTPUT_FORMAT_OPTIONS,
    SIZE_OPTIONS as SEEDREAM5_FLASH_I2I_SIZE_OPTIONS,
    run_seedream5_flash_image_to_image,
)
from .kie_api.seedream5_flash_layer import (
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_FLASH_LAYER_OUTPUT_FORMAT_OPTIONS,
    SIZE_OPTIONS as SEEDREAM5_FLASH_LAYER_SIZE_OPTIONS,
    run_seedream5_flash_layer_decomposition,
)
from .kie_api.seedream5_pro_layer import (
    OUTPUT_FORMAT_OPTIONS as SEEDREAM5_PRO_LAYER_OUTPUT_FORMAT_OPTIONS,
    SIZE_OPTIONS as SEEDREAM5_PRO_LAYER_SIZE_OPTIONS,
    run_seedream5_pro_layer_decomposition,
)
from .kie_api.seedream45_edit import (
    ASPECT_RATIO_OPTIONS as SEEDREAM_EDIT_ASPECT_RATIO_OPTIONS,
    QUALITY_OPTIONS as SEEDREAM_EDIT_QUALITY_OPTIONS,
    run_seedream45_edit,
)
from .kie_api.seedance2_video import (
    DEFAULT_MODEL as SEEDANCE2_DEFAULT_MODEL,
    MODEL_OPTIONS as SEEDANCE2_MODEL_OPTIONS,
    ASPECT_RATIO_OPTIONS as SEEDANCE2_ASPECT_RATIO_OPTIONS,
    DURATION_OPTIONS as SEEDANCE2_DURATION_OPTIONS,
    RESOLUTION_OPTIONS as SEEDANCE2_RESOLUTION_OPTIONS,
    preflight_seedance2_payload,
    summarize_seedance2_payload,
    run_seedance2_video,
    run_seedance2_video_from_request,
)
from .kie_api.seedancev1pro_fast_i2v import KIE_SeedanceV1Pro_Fast_I2V
from .kie_api.seedance15pro_i2v import KIE_Seedance15Pro_I2V
from .kie_api.kling26_i2v import (
    DURATION_OPTIONS as KLING26_DURATION_OPTIONS,
    run_kling26_i2v_video,
)
from .kie_api.kling25_i2v import (
    DURATION_OPTIONS as KLING25_DURATION_OPTIONS,
    run_kling25_i2v_job,
)
from .kie_api.kling26motion_i2v import (
    CHARACTER_ORIENTATION_OPTIONS as KLING26MOTION_CHARACTER_ORIENTATION_OPTIONS,
    MODE_OPTIONS as KLING26MOTION_MODE_OPTIONS,
    run_kling26motion_i2v_video,
)
from .kie_api.kling3motion_i2v import (
    CHARACTER_ORIENTATION_OPTIONS as KLING3MOTION_CHARACTER_ORIENTATION_OPTIONS,
    MODE_OPTIONS as KLING3MOTION_MODE_OPTIONS,
    run_kling3motion_i2v_video,
)
from .kie_api.kling26_t2v import (
    ASPECT_RATIO_OPTIONS as KLING26_T2V_ASPECT_RATIO_OPTIONS,
    DURATION_OPTIONS as KLING26_T2V_DURATION_OPTIONS,
    run_kling26_t2v_video,
)
from .kie_api.kling3_video import (
    ASPECT_RATIO_OPTIONS as KLING3_ASPECT_RATIO_OPTIONS,
    DURATION_OPTIONS as KLING3_DURATION_OPTIONS,
    MODE_OPTIONS as KLING3_MODE_OPTIONS,
    build_kling3_element,
    merge_kling3_elements,
    preflight_kling3_payload,
    run_kling3_video,
    run_kling3_video_from_request,
)
from .kie_api.suno_music import MODEL_OPTIONS as SUNO_MODEL_OPTIONS, run_suno_generate
from .kie_api.gemini3_pro_llm import (
    MODEL_OPTIONS as GEMINI3_MODEL_OPTIONS,
    REASONING_EFFORT_OPTIONS as GEMINI3_REASONING_EFFORT_OPTIONS,
    ROLE_OPTIONS as GEMINI3_ROLE_OPTIONS,
    run_gemini3_pro_chat,
)
from .kie_api.flux2_i2i import (
    ASPECT_RATIO_OPTIONS as FLUX2_ASPECT_RATIO_OPTIONS,
    MODEL_OPTIONS as FLUX2_MODEL_OPTIONS,
    RESOLUTION_OPTIONS as FLUX2_RESOLUTION_OPTIONS,
    run_flux2_i2i,
)
from .kie_api.grok_imagine_t2i import (
    ASPECT_RATIO_OPTIONS as GROK_T2I_ASPECT_RATIO_OPTIONS,
    run_grok_imagine_t2i,
)
from .kie_api.grok_imagine_t2v import (
    ASPECT_RATIO_OPTIONS as GROK_T2V_ASPECT_RATIO_OPTIONS,
    DURATION_OPTIONS as GROK_T2V_DURATION_OPTIONS,
    MODE_OPTIONS as GROK_T2V_MODE_OPTIONS,
    RESOLUTION_OPTIONS as GROK_T2V_RESOLUTION_OPTIONS,
    run_grok_imagine_t2v_video,
)
from .kie_api.grok_imagine_i2i import run_grok_imagine_i2i
from .kie_api.grok_imagine_i2v import (
    DURATION_OPTIONS as GROK_I2V_DURATION_OPTIONS,
    MODE_OPTIONS as GROK_I2V_MODE_OPTIONS,
    RESOLUTION_OPTIONS as GROK_I2V_RESOLUTION_OPTIONS,
    run_grok_imagine_i2v_video,
)
from .kie_api.prompt_lists import parse_prompts_json
from .kie_api.grid import slice_grid_tensor
from .kie_api.http import TransientKieError


SYSTEM_PROMPT_MARKER = "system prompt below"
SYSTEM_PROMPT_PLACEHOLDER = "{user_prompt}"
SYSTEM_PROMPT_CATEGORIES = ("images", "videos")


def _system_prompt_dir() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts")


def _scan_system_prompt_templates() -> dict[str, str]:
    prompt_dir = _system_prompt_dir()
    if not os.path.isdir(prompt_dir):
        raise RuntimeError(f"Prompt folder not found: {prompt_dir}")

    templates: dict[str, str] = {}
    for category in SYSTEM_PROMPT_CATEGORIES:
        category_dir = os.path.join(prompt_dir, category)
        if not os.path.isdir(category_dir):
            continue
        for filename in sorted(os.listdir(category_dir)):
            if not filename.lower().endswith(".txt"):
                continue
            if filename.lower() == "readme.txt":
                continue
            path = os.path.join(category_dir, filename)
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue

            name: str | None = None
            body_index: int | None = None
            for idx, line in enumerate(lines):
                stripped = line.strip()
                lower = stripped.lower()
                if lower.startswith("name:") and name is None:
                    name = stripped[5:].strip()
                if lower == SYSTEM_PROMPT_MARKER and body_index is None:
                    body_index = idx + 1

            if not name or body_index is None:
                continue

            body = "\n".join(lines[body_index:]).strip()
            if not body:
                continue

            label = f"{category}: {name}"
            templates[label] = body

    return templates


class KIE_GetRemainingCredits:
    HELP = """
KIE Get Remaining Credits

Reads your remaining KIE credits using the API key in config/kie_key.txt.

Inputs:
- (none)

Outputs:
- STRING: data
- INT: Remaining credits
Notes:
- If your key is missing/invalid, this node errors.
"""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"log": ("BOOLEAN", {"default": True})}}

    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("data", "credits_remaining")
    FUNCTION = "get_remaining_credits"
    CATEGORY = "kie/api"

    def get_remaining_credits(self, log: bool):
        _log(log, "Requesting remaining credits...")
        api_key = _load_api_key()
        raw_json, credits_remaining = _fetch_remaining_credits(api_key)
        _log(log, f"Credits remaining: {credits_remaining}")
        return (raw_json, credits_remaining)


class KIE_NanoBananaPro_Image:
    HELP = """
KIE Nano Banana Pro (Image)

Generate an image using Nano Banana Pro. Optionally provide up to 8 reference images.

Inputs:
- prompt: Text prompt (required)
- images: Optional reference images (max 8)
- aspect_ratio: Output aspect ratio
- resolution: 1K / 2K / 4K
- output_format: png / jpg
- poll_interval_s: Status check interval
- timeout_s: Max wait time
- log: Console logging on/off

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0–1)
"""
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"prompt": ("STRING", {"multiline": True})},
            "optional": {
                "images": ("IMAGE",),
                "aspect_ratio": ("COMBO", {"options": ASPECT_RATIO_OPTIONS, "default": "auto"}),
                "resolution": ("COMBO", {"options": RESOLUTION_OPTIONS, "default": "1K"}),
                "output_format": ("COMBO", {"options": OUTPUT_FORMAT_OPTIONS, "default": "png"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "auto",
        resolution: str = "1K",
        output_format: str = "png",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
        images: torch.Tensor | None = None,
    ):
        image_tensor = run_nanobanana_image_job(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            output_format=output_format,
            log=log,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            retry_on_fail=retry_on_fail,
            max_retries=max_retries,
            retry_backoff_s=retry_backoff_s,
            images=images,
        )
        return (image_tensor,)


class KIE_NanoBanana2_Image:
    HELP = """
KIE Nano Banana 2 (Image)

Generate an image using Nano Banana 2. Optionally provide up to 14 reference images
and enable Google web-search grounding.

Inputs:
- prompt: Text prompt (required)
- images: Optional reference images (max 14)
- google_search: Enable Google web search grounding
- aspect_ratio: Output aspect ratio
- resolution: 1K / 2K / 4K
- output_format: jpg / png
- poll_interval_s: Status check interval
- timeout_s: Max wait time
- log: Console logging on/off

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"prompt": ("STRING", {"multiline": True})},
            "optional": {
                "images": ("IMAGE",),
                "google_search": ("BOOLEAN", {"default": False}),
                "aspect_ratio": ("COMBO", {"options": NANOBANANA2_ASPECT_RATIO_OPTIONS, "default": "auto"}),
                "resolution": ("COMBO", {"options": NANOBANANA2_RESOLUTION_OPTIONS, "default": "1K"}),
                "output_format": ("COMBO", {"options": NANOBANANA2_OUTPUT_FORMAT_OPTIONS, "default": "jpg"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        google_search: bool = False,
        aspect_ratio: str = "auto",
        resolution: str = "1K",
        output_format: str = "jpg",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
        images: torch.Tensor | None = None,
    ):
        image_tensor = run_nanobanana2_image_job(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            output_format=output_format,
            google_search=google_search,
            log=log,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            retry_on_fail=retry_on_fail,
            max_retries=max_retries,
            retry_backoff_s=retry_backoff_s,
            images=images,
        )
        return (image_tensor,)


class KIE_NanoBanana3_Image:
    HELP = """Nano Banana 3: prompt-only generation or editing with up to 14 RGB reference images.
Mask: white edits, black protects; requires 1–13 images and auto ratio/background, no video.
Video URL: public YouTube or MP4/MOV/WebM, <=100 MB, <=10 minutes with duration metadata.
Returns RGB IMAGE, inverse-alpha MASK and task_id. For transparent saving, connect IMAGE and MASK
directly to Join Image with Alpha; do not manually invert the mask for that node.
Submits once; only downloads retry. Requeueing may incur another charge.
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"prompt": ("STRING", {"multiline": True})},
            "optional": {
                "images": ("IMAGE",),
                "mask": ("MASK",),
                "video_url": ("STRING", {"default": "", "tooltip": "Public YouTube or MP4/MOV/WebM. Provider checks <=100 MB and <=10 minutes with duration metadata."}),
                "aspect_ratio": ("COMBO", {"options": NANOBANANA3_ASPECT_RATIO_OPTIONS, "default": "auto"}),
                "resolution": ("COMBO", {"options": NANOBANANA3_RESOLUTION_OPTIONS, "default": "1K"}),
                "background": ("COMBO", {"options": NANOBANANA3_BACKGROUND_OPTIONS, "default": "auto"}),
                "output_format": ("COMBO", {"options": NANOBANANA3_OUTPUT_FORMAT_OPTIONS, "default": "auto"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("image", "mask", "task_id")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(self, prompt, images=None, mask=None, video_url="", aspect_ratio="auto",
                 resolution="1K", background="auto", output_format="auto", log=True):
        return run_nanobanana3_image_job(prompt=prompt, images=images, mask=mask, video_url=video_url,
            aspect_ratio=aspect_ratio, resolution=resolution, background=background,
            output_format=output_format, log=log)


class KIE_NanoBanana3_LayerDecomposition:
    HELP = """Split exactly one RGB image into an opaque background and aligned transparent foreground layers.
Each layers IMAGE index matches the same masks index. Opacity = 1-mask. Count includes background.
Originals and manifest save to output/kie/nano_banana_3/<task_id>/ by default; no signed URLs stored.
Automatic count has variable cost; billing is per returned layer including background.
advanced enables UNVERIFIED count/descriptions/ratio/resolution controls. Inactive widgets are ignored.
Large outputs need substantial RAM (six 8K RGB+mask float32 pairs: about 6 GiB before intermediates).
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"image": ("IMAGE",)},
            "optional": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "save_originals": ("BOOLEAN", {"default": True}),
                "advanced": ("BOOLEAN", {"default": False, "tooltip": "Unverified against completed jobs. Off sends only image_url and optional prompt."}),
                "layer_mode": ("COMBO", {"options": NANOBANANA3_LAYER_MODE_OPTIONS, "default": "Automatic"}),
                "num_layers": ("INT", {"default": 3, "min": 3, "max": 6, "tooltip": "Fixed count only, including background. Expected billed count; actual count determines billing."}),
                "layer_prompts": ("STRING", {"multiline": True, "default": "", "tooltip": "Describe layers only: 3–6 nonblank lines, background first; <=500 characters each. Expected count is line count."}),
                "aspect_ratio": ("COMBO", {"options": NANOBANANA3_ASPECT_RATIO_OPTIONS, "default": "auto", "tooltip": "Advanced only; unverified."}),
                "resolution": ("COMBO", {"options": NANOBANANA3_RESOLUTION_OPTIONS, "default": "1K", "tooltip": "Advanced only; unverified. Billing is per layer at this tier."}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "MASK", "INT", "STRING", "STRING")
    RETURN_NAMES = ("background", "layers", "masks", "layer_count", "manifest_path", "task_id")
    FUNCTION = "decompose"
    CATEGORY = "kie/api"

    def decompose(self, image, prompt="", save_originals=True, advanced=False, layer_mode="Automatic",
                  num_layers=3, layer_prompts="", aspect_ratio="auto", resolution="1K", log=True):
        return run_nanobanana3_layer_job(image=image, prompt=prompt, save_originals=save_originals,
            advanced=advanced, layer_mode=layer_mode, num_layers=num_layers, layer_prompts=layer_prompts,
            aspect_ratio=aspect_ratio, resolution=resolution, log=log)


class KIE_GPTImage2_TextToImage:
    HELP = """
KIE GPT Image (Text-to-Image)

Generate an image from a text prompt using GPT Image 2, 2.5 Flare/Sunburst, or 2.6 Flare/Sunburst/Economy.

Inputs:
- prompt: Text prompt (required, 32,000 chars for 2.6 Flare/Sunburst; otherwise 20,000)
- model: GPT Image 2 / 2.5 Flare / 2.5 Sunburst / 2.6 Flare / 2.6 Sunburst / 2.6 Economy
- background: opaque, transparent, auto (2.5/2.6)
- aspect_ratio: Choices depend on the model
- resolution: 1K, 2K, or 4K
- log: Console logging on/off

Outputs:
- IMAGE: RGB image tensor (BHWC float32 0-1)
- MASK: Transparency mask (BHW, 1 = transparent, 0 = opaque)
- file_paths: JSON array of original files saved under output/kie_gpt_image
- svg: SVG text (empty for raster outputs)
- metadata: JSON with task ID, formats, dimensions and GIF frame durations
- GIF returns all frames in IMAGE/MASK; SVG returns no IMAGE/MASK. Use its text/file outputs.

Notes:
- GPT Image 2: auto requires 1K; 1:1 does not support 4K.
- GPT Image 2.5: 27:16, 16:27, 9:8 and 8:9 require 1K.
- Use Join Image with Alpha with IMAGE and MASK to preserve transparency.
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
            },
            "optional": {
                "aspect_ratio": (GPT_IMAGE2_ASPECT_RATIO_OPTIONS, {"default": "auto"}),
                "resolution": (GPT_IMAGE2_RESOLUTION_OPTIONS, {"default": "1K"}),
                "log": ("BOOLEAN", {"default": True}),
                # Append widgets: old workflows serialize values in this order.
                "model": (GPT_IMAGE_MODEL_OPTIONS, {
                    "default": GPT_IMAGE_DEFAULT_MODEL,
                    "kie_model_options": gpt_image_widget_options(),
                }),
                "background": (GPT_IMAGE_BACKGROUND_OPTIONS, {
                    "default": "opaque", "tooltip": "GPT Image 2.5/2.6. Use MASK to preserve transparency.",
                }),
                **gpt_image_generation_widgets(),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("image", "mask", "file_paths", "svg", "metadata")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "auto",
        resolution: str = "1K",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
        model: str = GPT_IMAGE_DEFAULT_MODEL,
        background: str = "opaque",
        **options,
    ):
        return run_gpt_image2_text_to_image(
            prompt=prompt,
            model=model,
            background=background,
            **options,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
            retry_on_fail=retry_on_fail,
            max_retries=max_retries,
            retry_backoff_s=retry_backoff_s,
        )


class KIE_GPTImage2_ImageToImage:
    HELP = """
KIE GPT Image (Image-to-Image)

Generate an edited or transformed image from a prompt and source images using GPT Image 2, 2.5 Flare/Sunburst, or 2.6 Flare/Sunburst/Economy.

Inputs:
- prompt: Text prompt (required, 32,000 chars for 2.6 Flare/Sunburst; otherwise 20,000)
- images: Source image batch (up to 16 images)
- model: GPT Image 2 / 2.5 Flare / 2.5 Sunburst / 2.6 Flare / 2.6 Sunburst / 2.6 Economy
- background: opaque, transparent, auto (2.5/2.6)
- aspect_ratio: Choices depend on the model
- resolution: 1K, 2K, or 4K
- log: Console logging on/off
- mask: Optional MASK, 1 = edit area on first source (2.6 Flare/Sunburst only)
- markup + markup_mask: Separate annotation IMAGE and transparency MASK, same size as first source
- Mask and markup are mutually exclusive. Mask is unavailable with GIF/SVG.

Outputs:
- IMAGE: RGB image tensor (BHWC float32 0-1)
- MASK: Transparency mask (BHW, 1 = transparent, 0 = opaque)
- file_paths: JSON array of original files saved under output/kie_gpt_image
- svg: SVG text (empty for raster outputs)
- metadata: JSON with task ID, formats, dimensions and GIF frame durations
- GIF returns all frames in IMAGE/MASK; SVG returns no IMAGE/MASK. Use its text/file outputs.

Notes:
- GPT Image 2: auto requires 1K; 1:1 does not support 4K.
- GPT Image 2.5: 27:16, 16:27, 9:8 and 8:9 require 1K.
- Use Join Image with Alpha with IMAGE and MASK to preserve transparency.
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
            },
            "optional": {
                "aspect_ratio": (GPT_IMAGE2_ASPECT_RATIO_OPTIONS, {"default": "auto"}),
                "resolution": (GPT_IMAGE2_RESOLUTION_OPTIONS, {"default": "1K"}),
                "log": ("BOOLEAN", {"default": True}),
                # Append widgets: old workflows serialize values in this order.
                "model": (GPT_IMAGE_MODEL_OPTIONS, {
                    "default": GPT_IMAGE_DEFAULT_MODEL,
                    "kie_model_options": gpt_image_widget_options("image-to-image"),
                }),
                "background": (GPT_IMAGE_BACKGROUND_OPTIONS, {
                    "default": "opaque", "tooltip": "GPT Image 2.5/2.6. Use MASK to preserve transparency.",
                }),
                **gpt_image_generation_widgets(),
                "mask": ("MASK", {"tooltip": "Edit first source image where mask is 1. Cannot combine with markup."}),
                "markup": ("IMAGE", {"tooltip": "Separate annotation layer, same dimensions as first source. RGB requires markup_mask."}),
                "markup_mask": ("MASK", {"tooltip": "Annotation transparency: 1 = transparent. Connect Load Image MASK for the annotation PNG."}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("image", "mask", "file_paths", "svg", "metadata")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        aspect_ratio: str = "auto",
        resolution: str = "1K",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
        model: str = GPT_IMAGE_DEFAULT_MODEL,
        background: str = "opaque",
        **options,
    ):
        return run_gpt_image2_image_to_image(
            prompt=prompt,
            model=model,
            background=background,
            **options,
            images=images,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
            retry_on_fail=retry_on_fail,
            max_retries=max_retries,
            retry_backoff_s=retry_backoff_s,
        )


# Seedream 5 Pro/Lite express resolution through the API's `quality` enum
# (Pro: basic = 1K, high = 2K | Lite: basic = 2K, high = 3K, ultra = 4K).
# The nodes expose it as an explicit `resolution` selector and translate it back.
SEEDREAM5_PRO_RESOLUTION_OPTIONS = ["1K", "2K"]
SEEDREAM5_PRO_RESOLUTION_TO_QUALITY = {"1K": "basic", "2K": "high"}
SEEDREAM5_LITE_RESOLUTION_OPTIONS = ["2K", "3K", "4K"]
SEEDREAM5_LITE_RESOLUTION_TO_QUALITY = {"2K": "basic", "3K": "high", "4K": "ultra"}


class KIE_Seedream5Pro_TextToImage:
    HELP = """
KIE Seedream 5.0 Pro Text-To-Image

Generate one image from a text prompt (no reference images required).

Inputs:
- prompt: Text prompt (required, 3-3000 characters)
- aspect_ratio: 1:1, 4:3, 3:4, 16:9, 9:16, 2:3, 3:2, 21:9
- resolution: 1K (API `quality: basic`) or 2K (API `quality: high`)
- output_format: png or jpeg
- nsfw_checker: enable KIE content filtering (default true)
- log: print helper logs

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": SEEDREAM5_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "resolution": ("COMBO", {"options": SEEDREAM5_PRO_RESOLUTION_OPTIONS, "default": "1K"}),
                "output_format": ("COMBO", {"options": SEEDREAM5_OUTPUT_FORMAT_OPTIONS, "default": "png"}),
                "nsfw_checker": ("BOOLEAN", {"default": True}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        resolution: str = "1K",
        output_format: str = "png",
        nsfw_checker: bool = True,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream5_pro_text_to_image(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            quality=SEEDREAM5_PRO_RESOLUTION_TO_QUALITY[resolution],
            output_format=output_format,
            nsfw_checker=nsfw_checker,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Seedream5Pro_ImageToImage:
    HELP = """
KIE Seedream 5.0 Pro Image-To-Image

Edit one or more reference images with a text instruction.

Inputs:
- prompt: Edit instruction (required, 3-3000 characters)
- images: Reference image batch (up to 10 images; the first is free, extras are billed)
- aspect_ratio: 1:1, 4:3, 3:4, 16:9, 9:16, 2:3, 3:2, 21:9
- resolution: 1K (API `quality: basic`) or 2K (API `quality: high`)
- output_format: png or jpeg
- nsfw_checker: enable KIE content filtering (default true)
- log: print helper logs

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
            },
            "optional": {
                "aspect_ratio": (
                    "COMBO",
                    {"options": SEEDREAM5_I2I_ASPECT_RATIO_OPTIONS, "default": "1:1"},
                ),
                "resolution": ("COMBO", {"options": SEEDREAM5_PRO_RESOLUTION_OPTIONS, "default": "1K"}),
                "output_format": (
                    "COMBO",
                    {"options": SEEDREAM5_I2I_OUTPUT_FORMAT_OPTIONS, "default": "png"},
                ),
                "nsfw_checker": ("BOOLEAN", {"default": True}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        aspect_ratio: str = "1:1",
        resolution: str = "1K",
        output_format: str = "png",
        nsfw_checker: bool = True,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream5_pro_image_to_image(
            prompt=prompt,
            images=images,
            aspect_ratio=aspect_ratio,
            quality=SEEDREAM5_PRO_RESOLUTION_TO_QUALITY[resolution],
            output_format=output_format,
            nsfw_checker=nsfw_checker,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Seedream5Lite_TextToImage:
    HELP = """
KIE Seedream 5.0 Lite Text-To-Image

Generate one image from a text prompt (cheaper Lite tier, higher resolutions).

Inputs:
- prompt: Text prompt (required, 3-3000 characters)
- aspect_ratio: 1:1, 4:3, 3:4, 16:9, 9:16, 2:3, 3:2, 21:9
- resolution: 2K (API `quality: basic`), 3K (`high`) or 4K (`ultra`)
- output_format: png or jpeg
- nsfw_checker: enable KIE content filtering (default true)
- log: print helper logs

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": SEEDREAM5_LITE_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "resolution": ("COMBO", {"options": SEEDREAM5_LITE_RESOLUTION_OPTIONS, "default": "2K"}),
                "output_format": ("COMBO", {"options": SEEDREAM5_LITE_OUTPUT_FORMAT_OPTIONS, "default": "png"}),
                "nsfw_checker": ("BOOLEAN", {"default": True}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        resolution: str = "2K",
        output_format: str = "png",
        nsfw_checker: bool = True,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream5_lite_text_to_image(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            quality=SEEDREAM5_LITE_RESOLUTION_TO_QUALITY[resolution],
            output_format=output_format,
            nsfw_checker=nsfw_checker,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Seedream5Lite_ImageToImage:
    HELP = """
KIE Seedream 5.0 Lite Image-To-Image

Edit one or more reference images with a text instruction (cheaper Lite tier).

Inputs:
- prompt: Edit instruction (required, 3-3000 characters)
- images: Reference image batch (up to 14 images; extra references are billed)
- aspect_ratio: 1:1, 4:3, 3:4, 16:9, 9:16, 2:3, 3:2, 21:9
- resolution: 2K (API `quality: basic`), 3K (`high`) or 4K (`ultra`)
- output_format: png or jpeg
- nsfw_checker: enable KIE content filtering (default true)
- log: print helper logs

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
            },
            "optional": {
                "aspect_ratio": (
                    "COMBO",
                    {"options": SEEDREAM5_LITE_I2I_ASPECT_RATIO_OPTIONS, "default": "1:1"},
                ),
                "resolution": ("COMBO", {"options": SEEDREAM5_LITE_RESOLUTION_OPTIONS, "default": "2K"}),
                "output_format": (
                    "COMBO",
                    {"options": SEEDREAM5_LITE_I2I_OUTPUT_FORMAT_OPTIONS, "default": "png"},
                ),
                "nsfw_checker": ("BOOLEAN", {"default": True}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        aspect_ratio: str = "1:1",
        resolution: str = "2K",
        output_format: str = "png",
        nsfw_checker: bool = True,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream5_lite_image_to_image(
            prompt=prompt,
            images=images,
            aspect_ratio=aspect_ratio,
            quality=SEEDREAM5_LITE_RESOLUTION_TO_QUALITY[resolution],
            output_format=output_format,
            nsfw_checker=nsfw_checker,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)



class KIE_Seedream5Flash_TextToImage:
    HELP = """
KIE Seedream 5.0 Flash Text-To-Image

Fast, low-cost text-to-image generation.

Inputs:
- prompt: Text prompt (required, 3-3000 characters)
- aspect_ratio: 1:1, 4:3, 3:4, 16:9, 9:16, 2:3, 3:2, 21:9
- resolution: 1K, 1.5K or 2K (API field `size`)
- output_format: png or jpeg
- nsfw_checker: enable KIE content filtering (default true)
- log: print helper logs

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": SEEDREAM5_FLASH_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "resolution": ("COMBO", {"options": SEEDREAM5_FLASH_SIZE_OPTIONS, "default": "1K"}),
                "output_format": ("COMBO", {"options": SEEDREAM5_FLASH_OUTPUT_FORMAT_OPTIONS, "default": "png"}),
                "nsfw_checker": ("BOOLEAN", {"default": True}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        resolution: str = "1K",
        output_format: str = "png",
        nsfw_checker: bool = True,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream5_flash_text_to_image(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            size=resolution,
            output_format=output_format,
            nsfw_checker=nsfw_checker,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Seedream5Flash_ImageToImage:
    HELP = """
KIE Seedream 5.0 Flash Image-To-Image

Fast, low-cost image editing from one or more reference images.

Inputs:
- prompt: Edit instruction (required, 3-3000 characters)
- images: Reference image batch (up to 10 images)
- aspect_ratio: 1:1, 4:3, 3:4, 16:9, 9:16, 2:3, 3:2, 21:9
- resolution: 1K, 1.5K or 2K (API field `size`)
- output_format: png or jpeg
- nsfw_checker: enable KIE content filtering (default true)
- log: print helper logs

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0-1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
            },
            "optional": {
                "aspect_ratio": (
                    "COMBO",
                    {"options": SEEDREAM5_FLASH_I2I_ASPECT_RATIO_OPTIONS, "default": "1:1"},
                ),
                "resolution": ("COMBO", {"options": SEEDREAM5_FLASH_I2I_SIZE_OPTIONS, "default": "1K"}),
                "output_format": ("COMBO", {"options": SEEDREAM5_FLASH_I2I_OUTPUT_FORMAT_OPTIONS, "default": "png"}),
                "nsfw_checker": ("BOOLEAN", {"default": True}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        aspect_ratio: str = "1:1",
        resolution: str = "1K",
        output_format: str = "png",
        nsfw_checker: bool = True,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream5_flash_image_to_image(
            prompt=prompt,
            images=images,
            aspect_ratio=aspect_ratio,
            size=resolution,
            output_format=output_format,
            nsfw_checker=nsfw_checker,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Seedream5Flash_LayerDecomposition:
    HELP = """
KIE Seedream 5.0 Flash Layer Decomposition

Split ONE source image into a base image plus up to 16 transparent layers.

Inputs:
- image: Source image (exactly one image is used)
- prompt: Optional instruction; empty lets the model choose the main elements.
  Supports <bbox>x1 y1 x2 y2</bbox> with normalised 0-1000 coordinates.
- resolution: auto, 1K, 1.5K or 2K (API field `size`)
- output_format: png or jpeg (base image only; layers are always PNG)
- log: print helper logs

Outputs:
- images: IMAGE batch in API order (entry 0 = full base, then one full-canvas plate per element)
- masks: MASK batch (inverse alpha, 1.0 = transparent) aligned with images
- layer_info: STRING JSON report (index, z_index, name, description, size, origin, url)

Note: measured against the live API, this endpoint returns no layer metadata (no
bounding boxes, no names) and its element plates are not on the base image's scale,
so the batch cannot be recomposed by simply stacking it. Use the Pro variant when you
need a recomposable, z-ordered layer stack.
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
            },
            "optional": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "resolution": ("COMBO", {"options": SEEDREAM5_FLASH_LAYER_SIZE_OPTIONS, "default": "auto"}),
                "output_format": (
                    "COMBO",
                    {"options": SEEDREAM5_FLASH_LAYER_OUTPUT_FORMAT_OPTIONS, "default": "jpeg"},
                ),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("images", "masks", "layer_info")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        image: torch.Tensor,
        prompt: str = "",
        resolution: str = "auto",
        output_format: str = "jpeg",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 420,
    ):
        image_batch, mask_batch, layer_info = run_seedream5_flash_layer_decomposition(
            image=image,
            prompt=prompt,
            size=resolution,
            output_format=output_format,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_batch, mask_batch, layer_info)


class KIE_Seedream5Pro_LayerDecomposition:
    HELP = """
KIE Seedream 5.0 Pro Layer Decomposition

Split ONE source image into a base image plus up to 16 transparent layers, using
the higher-quality Pro model.

Inputs:
- image: Source image (exactly one image is used)
- prompt: Optional instruction; empty lets the model choose the main elements.
  Supports <bbox>x1 y1 x2 y2</bbox> with normalised 0-1000 coordinates.
- resolution: auto, 1K, 1.5K or 2K (API field `size`)
- output_format: png or jpeg (base image only; layers are always PNG)
- log: print helper logs

Outputs:
- images: IMAGE batch, base first then layers by z_index, all on a base-sized canvas
- masks: MASK batch (inverse alpha, 1.0 = transparent) aligned with images
- layer_info: STRING JSON report (z_index, name, description, size, origin, url)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
            },
            "optional": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "resolution": ("COMBO", {"options": SEEDREAM5_PRO_LAYER_SIZE_OPTIONS, "default": "auto"}),
                "output_format": (
                    "COMBO",
                    {"options": SEEDREAM5_PRO_LAYER_OUTPUT_FORMAT_OPTIONS, "default": "jpeg"},
                ),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("images", "masks", "layer_info")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        image: torch.Tensor,
        prompt: str = "",
        resolution: str = "auto",
        output_format: str = "jpeg",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 420,
    ):
        image_batch, mask_batch, layer_info = run_seedream5_pro_layer_decomposition(
            image=image,
            prompt=prompt,
            size=resolution,
            output_format=output_format,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_batch, mask_batch, layer_info)


class KIE_Seedream45_TextToImage:
    HELP = """
KIE Seedream 4.5 Text-To-Image

Generate an image from a prompt (no reference images required).

Inputs:
- prompt: Text prompt (required)
- aspect_ratio / resolution / output_format
- poll_interval_s / timeout_s / log

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0–1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": SEEDREAM_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "quality": ("COMBO", {"options": SEEDREAM_QUALITY_OPTIONS, "default": "basic"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        quality: str = "basic",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream45_text_to_image(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            quality=quality,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Seedream45_Edit:
    HELP = """
KIE Seedream 4.5 Edit

Edit an input image using Seedream 4.5.

Inputs:
- prompt: Edit prompt (required)
- images: Source image batch (up to 14 images; all uploaded)
- aspect_ratio / quality
- poll_interval_s / timeout_s / log

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0–1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": SEEDREAM_EDIT_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "quality": ("COMBO", {"options": SEEDREAM_EDIT_QUALITY_OPTIONS, "default": "basic"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        aspect_ratio: str = "1:1",
        quality: str = "basic",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_seedream45_edit(
            prompt=prompt,
            images=images,
            aspect_ratio=aspect_ratio,
            quality=quality,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_GrokImagine_T2I:
    HELP = """
KIE Grok Imagine (Text-to-Image)

Generate one or more images from a text prompt using Grok Imagine.

Inputs:
- prompt: Text prompt (required, up to 5000 chars)
- aspect_ratio: 2:3, 3:2, 1:1, 9:16, or 16:9
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- IMAGE: ComfyUI image batch (BHWC float32 0-1)
- STRING: task_id for Grok image-reference chaining
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": GROK_T2I_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("image", "task_id")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                image_output, task_id = run_grok_imagine_t2i(
                    prompt=prompt,
                    aspect_ratio=aspect_ratio,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (image_output, task_id)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_GrokImagine_I2I:
    HELP = """
KIE Grok Imagine (Image-to-Image)

Generate one or more images from a source image using Grok Imagine.

Inputs:
- images: Source image batch (first image used)
- prompt: Optional prompt (up to 390000 chars)
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- IMAGE: ComfyUI image batch (BHWC float32 0-1)
- STRING: task_id for Grok image-reference chaining
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
            },
            "optional": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("image", "task_id")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        images: torch.Tensor,
        prompt: str = "",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                image_output, task_id = run_grok_imagine_i2i(
                    images=images,
                    prompt=prompt,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (image_output, task_id)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_Seedance2_Video:
    HELP = """
KIE Seedance 2.0 (Video)

Generate a video with Seedance 2.0 using one of four supported scenarios:
- text-to-video
- first-frame image-to-video
- first+last-frame image-to-video
- multimodal reference-to-video

Inputs:
- model: `bytedance/seedance-2-fast` or `bytedance/seedance-2`
- prompt: Required prompt text
- first_frame / last_frame: Optional frame controls (mutually exclusive with reference media)
- reference_images: Optional reference image batch
- reference_video: Optional reference video
- reference_audio: Optional reference audio
- generate_audio: Ask the endpoint to create audio
- return_last_frame: Ask the endpoint to include the last frame artifact
- aspect_ratio / resolution / duration / web_search
- seedance_data: Optional validated payload from Seedance 2.0 Preflight
- log: Console logging on/off

Rules:
- last_frame requires first_frame
- first_frame/last_frame can be combined with reference media
- selected model is passed through directly to KIE
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("COMBO", {"options": SEEDANCE2_MODEL_OPTIONS, "default": SEEDANCE2_DEFAULT_MODEL}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "reference_images": ("IMAGE",),
                "reference_video": ("VIDEO",),
                "reference_audio": ("AUDIO",),
                "generate_audio": ("BOOLEAN", {"default": False}),
                "return_last_frame": ("BOOLEAN", {"default": False}),
                "aspect_ratio": ("COMBO", {"options": SEEDANCE2_ASPECT_RATIO_OPTIONS, "default": "16:9"}),
                "resolution": ("COMBO", {"options": SEEDANCE2_RESOLUTION_OPTIONS, "default": "720p"}),
                "duration": ("COMBO", {"options": SEEDANCE2_DURATION_OPTIONS, "default": "15"}),
                "web_search": ("BOOLEAN", {"default": False}),
                "seedance_data": ("KIE_SEEDANCE2_REQUEST",),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        model: str,
        prompt: str,
        first_frame: torch.Tensor | None = None,
        last_frame: torch.Tensor | None = None,
        reference_images: torch.Tensor | None = None,
        reference_video: object | None = None,
        reference_audio: object | None = None,
        generate_audio: bool = False,
        return_last_frame: bool = False,
        aspect_ratio: str = "16:9",
        resolution: str = "720p",
        duration: str = "15",
        web_search: bool = False,
        seedance_data: dict | None = None,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
    ):
        if seedance_data is not None:
            video_output = run_seedance2_video_from_request(
                payload=seedance_data,
                poll_interval_s=poll_interval_s,
                timeout_s=timeout_s,
                log=log,
            )
            return (video_output,)

        video_output = run_seedance2_video(
            model=model,
            prompt=prompt,
            first_frame=first_frame,
            last_frame=last_frame,
            reference_images=reference_images,
            reference_video=reference_video,
            reference_audio=reference_audio,
            generate_audio=generate_audio,
            return_last_frame=return_last_frame,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            duration=duration,
            web_search=web_search,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (video_output,)


class KIE_Seedance2_Preflight:
    HELP = """
KIE Seedance 2.0 Preflight

Validate Seedance 2.0 inputs, upload media, and build the exact createTask payload
without submitting a generation task.

Use this node before expensive Seedance 2.0 runs.

Outputs:
- KIE_SEEDANCE2_REQUEST: validated payload object for chaining into KIE Seedance 2.0 (Video)
- STRING: payload_json
- STRING: notes
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("COMBO", {"options": SEEDANCE2_MODEL_OPTIONS, "default": SEEDANCE2_DEFAULT_MODEL}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "reference_images": ("IMAGE",),
                "reference_video": ("VIDEO",),
                "reference_audio": ("AUDIO",),
                "generate_audio": ("BOOLEAN", {"default": False}),
                "return_last_frame": ("BOOLEAN", {"default": False}),
                "aspect_ratio": ("COMBO", {"options": SEEDANCE2_ASPECT_RATIO_OPTIONS, "default": "16:9"}),
                "resolution": ("COMBO", {"options": SEEDANCE2_RESOLUTION_OPTIONS, "default": "720p"}),
                "duration": ("COMBO", {"options": SEEDANCE2_DURATION_OPTIONS, "default": "15"}),
                "web_search": ("BOOLEAN", {"default": False}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("KIE_SEEDANCE2_REQUEST", "STRING", "STRING")
    RETURN_NAMES = ("seedance_data", "payload_json", "notes")
    FUNCTION = "preflight"
    CATEGORY = "kie/helpers"

    def preflight(
        self,
        model: str,
        prompt: str,
        first_frame: torch.Tensor | None = None,
        last_frame: torch.Tensor | None = None,
        reference_images: torch.Tensor | None = None,
        reference_video: object | None = None,
        reference_audio: object | None = None,
        generate_audio: bool = False,
        return_last_frame: bool = False,
        aspect_ratio: str = "16:9",
        resolution: str = "720p",
        duration: str = "15",
        web_search: bool = False,
        log: bool = True,
    ):
        payload = preflight_seedance2_payload(
            model=model,
            prompt=prompt,
            first_frame=first_frame,
            last_frame=last_frame,
            reference_images=reference_images,
            reference_video=reference_video,
            reference_audio=reference_audio,
            generate_audio=generate_audio,
            return_last_frame=return_last_frame,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            duration=duration,
            web_search=web_search,
            log=log,
        )
        payload_input = payload.get("input", {})
        summary = summarize_seedance2_payload(payload)

        notes_lines = [
            "VALID: Seedance 2.0 preflight checks passed.",
            "No createTask call was made.",
            f"Model: {summary['model']}",
            f"Scenario: {summary['scenario']}",
            f"Aspect ratio: {payload_input.get('aspect_ratio')}",
            f"Resolution: {payload_input.get('resolution')}",
            f"Duration sent: {payload_input.get('duration')}s",
            f"Generate audio: {bool(payload_input.get('generate_audio', False))}",
            f"Return last frame: {bool(payload_input.get('return_last_frame', False))}",
            f"Web search: {bool(payload_input.get('web_search', False))}",
            f"First frame present: {summary['has_first_frame']}",
            f"Last frame present: {summary['has_last_frame']}",
            "Payload fields: " + ", ".join(summary["fields_present"]),
            f"Reference image count: {summary['reference_image_count']}",
            f"Reference video count: {summary['reference_video_count']}",
            f"Reference audio count: {summary['reference_audio_count']}",
            "Temporal slot note: first_frame_url and last_frame_url are dedicated control slots, not part of @ImageN ordering.",
            "Prompt alias note: @ImageN / @VideoN / @AudioN mapping is inferred from upload order and is not API-verified.",
        ]

        if summary["reference_image_aliases"]:
            notes_lines.append("Reference image aliases: " + ", ".join(summary["reference_image_aliases"]))
        if summary["reference_video_aliases"]:
            notes_lines.append("Reference video aliases: " + ", ".join(summary["reference_video_aliases"]))
        if summary["reference_audio_aliases"]:
            notes_lines.append("Reference audio aliases: " + ", ".join(summary["reference_audio_aliases"]))
        return (payload, json.dumps(payload, indent=2, ensure_ascii=False), "\n".join(notes_lines))


class KIE_Kling25_I2V_Pro:
    HELP = """
KIE Kling 2.5 I2V Pro

Generate a short video clip from a prompt and one or two input images using Kling 2.5 Turbo I2V Pro.

Inputs:
- prompt: Text prompt (required)
- first_frame: Source image batch (first image used)
- last_frame: Optional tail image batch (first image used)
- negative_prompt: Optional negative prompt
- duration: 5s or 10s
- cfg_scale: 0.0 to 1.0
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "first_frame": ("IMAGE",),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "last_frame": ("IMAGE",),
                "negative_prompt": ("STRING", {"multiline": True, "default": ""}),
                "duration": ("COMBO", {"options": KLING25_DURATION_OPTIONS, "default": "5"}),
                "cfg_scale": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.1}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        first_frame: torch.Tensor,
        prompt: str,
        last_frame: torch.Tensor | None = None,
        negative_prompt: str = "",
        duration: str = "5",
        cfg_scale: float = 0.5,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_kling25_i2v_job(
                    image=first_frame,
                    tail_image=last_frame,
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    duration=duration,
                    cfg_scale=cfg_scale,
                    timeout_seconds=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_Kling26_I2V:
    HELP = """
KIE Kling 2.6 (Video)

Generate a short video clip from a prompt and a single input image using Kling 2.6.

Inputs:
- prompt: Text prompt (required)
- images: Source image batch (first image used)
- duration: 5s or 10s
- sound: Include audio in the output video
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
            },
            "optional": {
                "duration": ("COMBO", {"options": KLING26_DURATION_OPTIONS, "default": "5"}),
                "sound": ("BOOLEAN", {"default": False}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        duration: str = "5",
        sound: bool = False,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_kling26_i2v_video(
                    prompt=prompt,
                    images=images,
                    duration=duration,
                    sound=sound,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_Kling26_T2V:
    HELP = """
KIE Kling 2.6 (Text-to-Video)

Generate a short video clip from a text prompt using Kling 2.6.

Inputs:
- prompt: Text prompt (required)
- sound: Include audio in the output video
- aspect_ratio: 1:1, 16:9, or 9:16
- duration: 5s or 10s
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "sound": ("BOOLEAN", {"default": False}),
                "aspect_ratio": ("COMBO", {"options": KLING26_T2V_ASPECT_RATIO_OPTIONS, "default": "9:16"}),
                "duration": ("COMBO", {"options": KLING26_T2V_DURATION_OPTIONS, "default": "5"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        sound: bool = False,
        aspect_ratio: str = "9:16",
        duration: str = "5",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_kling26_t2v_video(
                    prompt=prompt,
                    sound=sound,
                    aspect_ratio=aspect_ratio,
                    duration=duration,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_GrokImagine_T2V:
    HELP = """
KIE Grok Imagine (Text-to-Video)

Generate a short video clip from a text prompt using Grok Imagine.

Inputs:
- prompt: Text prompt (required, up to 5000 chars)
- aspect_ratio: 2:3, 3:2, 1:1, 9:16, or 16:9
- mode: fun, normal, or spicy
- duration: 6s, 10s, or 15s
- resolution: 480p or 720p
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "aspect_ratio": ("COMBO", {"options": GROK_T2V_ASPECT_RATIO_OPTIONS, "default": "16:9"}),
                "mode": ("COMBO", {"options": GROK_T2V_MODE_OPTIONS, "default": "normal"}),
                "duration": ("COMBO", {"options": GROK_T2V_DURATION_OPTIONS, "default": "6"}),
                "resolution": ("COMBO", {"options": GROK_T2V_RESOLUTION_OPTIONS, "default": "480p"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        aspect_ratio: str = "16:9",
        mode: str = "normal",
        duration: str = "6",
        resolution: str = "480p",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_grok_imagine_t2v_video(
                    prompt=prompt,
                    aspect_ratio=aspect_ratio,
                    mode=mode,
                    duration=duration,
                    resolution=resolution,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_GrokImagine_I2V:
    HELP = """
KIE Grok Imagine (Image-to-Video)

Generate a short video clip from either one external image or a Grok-generated image reference.

Inputs:
- prompt: Optional text prompt (up to 5000 chars)
- images: Optional external source image batch (first image used)
- task_id: Optional Grok image-generation task id source
- index: Which Grok-generated image to use (0-5) when task_id is set
- mode: fun, normal, or spicy
- duration: 6s, 10s, or 15s
- resolution: 480p or 720p
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Rules:
- Provide exactly one source method: images or task_id
- External image mode supports only one source image
- Spicy mode is only supported with task_id sources

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "images": ("IMAGE",),
                "task_id": ("STRING", {"default": ""}),
                "index": ("INT", {"default": 0, "min": 0, "max": 5, "step": 1}),
                "mode": ("COMBO", {"options": GROK_I2V_MODE_OPTIONS, "default": "normal"}),
                "duration": ("COMBO", {"options": GROK_I2V_DURATION_OPTIONS, "default": "6"}),
                "resolution": ("COMBO", {"options": GROK_I2V_RESOLUTION_OPTIONS, "default": "480p"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str = "",
        images: torch.Tensor | None = None,
        task_id: str = "",
        index: int = 0,
        mode: str = "normal",
        duration: str = "6",
        resolution: str = "480p",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_grok_imagine_i2v_video(
                    images=images,
                    task_id_ref=task_id,
                    index=index,
                    prompt=prompt,
                    mode=mode,
                    duration=duration,
                    resolution=resolution,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_Kling26Motion_I2V:
    HELP = """
KIE Kling 2.6 Motion-Control (I2V)

Generate a short video clip from a prompt, a reference image, and a motion reference video.

Inputs:
- prompt: Text prompt (required)
- images: Source image batch (first image used)
- video: Motion reference video input (single clip)
- character_orientation: Match character orientation to image or video
- mode: 720p or 1080p output resolution
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
                "images": ("IMAGE",),
                "video": ("VIDEO",),
            },
            "optional": {
                "character_orientation": (
                    "COMBO",
                    {"options": KLING26MOTION_CHARACTER_ORIENTATION_OPTIONS, "default": "video"},
                ),
                "mode": ("COMBO", {"options": KLING26MOTION_MODE_OPTIONS, "default": "720p"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        images: torch.Tensor,
        video: object,
        character_orientation: str = "video",
        mode: str = "720p",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_kling26motion_i2v_video(
                    prompt=prompt,
                    images=images,
                    video=video,
                    character_orientation=character_orientation,
                    mode=mode,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_Kling3Motion_I2V:
    HELP = """
KIE Kling 3.0 Motion-Control (I2V)

Generate a short video clip from a reference image and a motion reference video.

Inputs:
- prompt: Optional text prompt (up to 2500 chars)
- images: Source image batch (first image used)
- video: Motion reference video input (single clip)
- character_orientation: Match character orientation to image or video
- mode: 720p or 1080p output resolution
- poll_interval_s / timeout_s / log
- retry_on_fail / max_retries / retry_backoff_s

Outputs:
- VIDEO: ComfyUI video output referencing a temporary .mp4 file
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "images": ("IMAGE",),
                "video": ("VIDEO",),
            },
            "optional": {
                "character_orientation": (
                    "COMBO",
                    {"options": KLING3MOTION_CHARACTER_ORIENTATION_OPTIONS, "default": "video"},
                ),
                "mode": ("COMBO", {"options": KLING3MOTION_MODE_OPTIONS, "default": "720p"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str = "",
        images: torch.Tensor | None = None,
        video: object = None,
        character_orientation: str = "video",
        mode: str = "720p",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
        retry_on_fail: bool = True,
        max_retries: int = 2,
        retry_backoff_s: float = 3.0,
    ):
        attempts = max_retries + 1 if retry_on_fail else 1
        attempts = max(attempts, 1)
        backoff = retry_backoff_s if retry_backoff_s >= 0 else 0.0

        for attempt in range(1, attempts + 1):
            try:
                video_output = run_kling3motion_i2v_video(
                    prompt=prompt,
                    images=images,
                    video=video,
                    character_orientation=character_orientation,
                    mode=mode,
                    poll_interval_s=poll_interval_s,
                    timeout_s=timeout_s,
                    log=log,
                )
                return (video_output,)
            except TransientKieError:
                if not retry_on_fail or attempt >= attempts:
                    raise
                _log(log, f"Retrying (attempt {attempt + 1}/{attempts}) after {backoff}s")
                time.sleep(backoff)


class KIE_KlingElements:
    HELP = """
KIE Kling Elements

Build one named Kling element from either images (2-4) or one video.

Inputs:
- name: Element name used by @name in prompts
- description: Optional element description
- images: Optional image batch input (2-4 images)
- video: Optional video input (single clip)
- log: Console logging on/off

Rules:
- Provide exactly one media type: images or video
- Do not connect both images and video to the same element node

Outputs:
- KIE_ELEMENT: Element payload for Kling 3.0
- STRING: JSON preview of the element payload
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "name": ("STRING", {"default": "element_name"}),
            },
            "optional": {
                "description": ("STRING", {"default": ""}),
                "images": ("IMAGE",),
                "video": ("VIDEO",),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("KIE_ELEMENT", "STRING")
    RETURN_NAMES = ("element", "data")
    FUNCTION = "build"
    CATEGORY = "kie/helpers"

    def build(
        self,
        name: str,
        description: str = "",
        images: torch.Tensor | None = None,
        video: object | None = None,
        log: bool = True,
    ):
        element_payload = build_kling3_element(
            name=name,
            description=description,
            images=images,
            video=video,
            log=log,
        )
        return (element_payload, json.dumps(element_payload, indent=2, ensure_ascii=False))


class KIE_KlingElementsBatch:
    HELP = """
KIE Kling Elements Batch

Collect up to 9 KIE_ELEMENT payloads into a single KIE_ELEMENTS batch.

Inputs:
- element_1..element_9: Optional KIE_ELEMENT inputs

Outputs:
- KIE_ELEMENTS: Batched elements payload
- STRING: JSON preview of batched elements
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "optional": {
                "element_1": ("KIE_ELEMENT",),
                "element_2": ("KIE_ELEMENT",),
                "element_3": ("KIE_ELEMENT",),
                "element_4": ("KIE_ELEMENT",),
                "element_5": ("KIE_ELEMENT",),
                "element_6": ("KIE_ELEMENT",),
                "element_7": ("KIE_ELEMENT",),
                "element_8": ("KIE_ELEMENT",),
                "element_9": ("KIE_ELEMENT",),
            }
        }

    RETURN_TYPES = ("KIE_ELEMENTS", "STRING")
    RETURN_NAMES = ("elements", "data")
    FUNCTION = "batch"
    CATEGORY = "kie/helpers"

    def batch(
        self,
        element_1: dict | None = None,
        element_2: dict | None = None,
        element_3: dict | None = None,
        element_4: dict | None = None,
        element_5: dict | None = None,
        element_6: dict | None = None,
        element_7: dict | None = None,
        element_8: dict | None = None,
        element_9: dict | None = None,
    ):
        elements = merge_kling3_elements(
            element_1,
            element_2,
            element_3,
            element_4,
            element_5,
            element_6,
            element_7,
            element_8,
            element_9,
        )
        if not elements:
            raise RuntimeError("Kling Elements Batch requires at least one element.")
        return (elements, json.dumps(elements, indent=2, ensure_ascii=False))


class KIE_Kling3_Video:
    HELP = """
KIE Kling 3.0 (Video)

Generate video with Kling 3.0 using single-shot or multi-shot prompts.

Inputs:
- mode: std or pro
- aspect_ratio: 1:1, 9:16, 16:9
- duration: 3..15 seconds
- multi_shots: enable multi-shot mode
- prompt: Used in single-shot mode
- shots_text: Used in multi-shot mode, format:
  shot_label | duration | prompt
  duration can be like: 4 or 4 seconds
- first_frame: Optional start frame image
- last_frame: Optional end frame image (single-shot only)
- sound: Single-shot toggle; multi-shot is enforced to on
- element: Optional single KIE_ELEMENT
- elements: Optional KIE_ELEMENTS batch
- kling_data: Optional payload object from preflight (overrides direct inputs)
- log: Console logging on/off

Rules:
- multi_shots=true: last_frame is invalid, sound is forced on for endpoint compatibility
- multi_shots=true: duration is computed from summed shot durations
- aspect_ratio is always sent in the payload
- @element references in prompt(s) must match provided element names

Outputs:
- VIDEO: ComfyUI video output compatible with SaveVideo
"""
    SHOTS_TEXT_PLACEHOLDER = (
        "multi-prompt section:\n"
        "shot 1 | 4 seconds | Wide cinematic opening with @element_name\n"
        "shot 2 | 3 seconds | Medium tracking shot with @element_name\n"
        "shot 3 | 3 seconds | Close-up emotional finale with @element_name"
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": ("COMBO", {"options": KLING3_MODE_OPTIONS, "default": "std"}),
                "aspect_ratio": ("COMBO", {"options": KLING3_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "duration": ("COMBO", {"options": KLING3_DURATION_OPTIONS, "default": "5"}),
                "multi_shots": ("BOOLEAN", {"default": False}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "shots_text": ("STRING", {"multiline": True, "default": cls.SHOTS_TEXT_PLACEHOLDER}),
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "sound": ("BOOLEAN", {"default": True}),
                "element": ("KIE_ELEMENT",),
                "elements": ("KIE_ELEMENTS",),
                "kling_data": ("KIE_KLING3_REQUEST",),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        mode: str,
        aspect_ratio: str,
        duration: str,
        multi_shots: bool,
        prompt: str,
        shots_text: str = "",
        first_frame: torch.Tensor | None = None,
        last_frame: torch.Tensor | None = None,
        sound: bool = True,
        element: dict | None = None,
        elements: list[dict] | None = None,
        kling_data: dict | None = None,
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 2000,
    ):
        chained_payload = kling_data
        if chained_payload is not None:
            video_output = run_kling3_video_from_request(
                payload=chained_payload,
                poll_interval_s=poll_interval_s,
                timeout_s=timeout_s,
                log=log,
            )
            return (video_output,)

        merged_elements: list[dict] | None = None
        if elements is not None:
            if not isinstance(elements, list):
                raise RuntimeError("elements input must be a KIE_ELEMENTS payload list.")
            merged_elements = list(elements)
        if element is not None:
            if not isinstance(element, dict):
                raise RuntimeError("element input must be a KIE_ELEMENT payload object.")
            if merged_elements is None:
                merged_elements = []
            merged_elements.append(element)
        if merged_elements is not None:
            merged_elements = merge_kling3_elements(*merged_elements)

        video_output = run_kling3_video(
            mode=mode,
            aspect_ratio=aspect_ratio,
            duration=duration,
            multi_shots=multi_shots,
            sound=sound,
            prompt=prompt,
            shots_text=shots_text,
            first_frame=first_frame,
            last_frame=last_frame,
            elements=merged_elements,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (video_output,)


class KIE_Kling3_Preflight:
    HELP = """
KIE Kling 3.0 Preflight

Validate Kling 3.0 inputs, upload media, and build the exact createTask payload JSON
without submitting a generation task.

Use this node to verify wiring/format before spending generation credits.

Inputs:
- Same as KIE Kling 3.0 (Video)

Outputs:
- KIE_KLING3_REQUEST: validated payload object for chaining into KIE Kling 3.0 (Video)
- STRING: payload_json (exact payload that would be sent to createTask)
- STRING: notes
"""
    SHOTS_TEXT_PLACEHOLDER = (
        "multi-prompt section:\n"
        "shot 1 | 4 seconds | Wide cinematic opening with @element_name\n"
        "shot 2 | 3 seconds | Medium tracking shot with @element_name\n"
        "shot 3 | 3 seconds | Close-up emotional finale with @element_name"
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": ("COMBO", {"options": KLING3_MODE_OPTIONS, "default": "std"}),
                "aspect_ratio": ("COMBO", {"options": KLING3_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "duration": ("COMBO", {"options": KLING3_DURATION_OPTIONS, "default": "5"}),
                "multi_shots": ("BOOLEAN", {"default": False}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "shots_text": ("STRING", {"multiline": True, "default": cls.SHOTS_TEXT_PLACEHOLDER}),
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "sound": ("BOOLEAN", {"default": True}),
                "element": ("KIE_ELEMENT",),
                "elements": ("KIE_ELEMENTS",),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("KIE_KLING3_REQUEST", "STRING", "STRING")
    RETURN_NAMES = ("kling_data", "payload_json", "notes")
    FUNCTION = "preflight"
    CATEGORY = "kie/helpers"

    def preflight(
        self,
        mode: str,
        aspect_ratio: str,
        duration: str,
        multi_shots: bool,
        prompt: str,
        shots_text: str = "",
        first_frame: torch.Tensor | None = None,
        last_frame: torch.Tensor | None = None,
        sound: bool = True,
        element: dict | None = None,
        elements: list[dict] | None = None,
        log: bool = True,
    ):
        merged_elements: list[dict] | None = None
        if elements is not None:
            if not isinstance(elements, list):
                raise RuntimeError("elements input must be a KIE_ELEMENTS payload list.")
            merged_elements = list(elements)
        if element is not None:
            if not isinstance(element, dict):
                raise RuntimeError("element input must be a KIE_ELEMENT payload object.")
            if merged_elements is None:
                merged_elements = []
            merged_elements.append(element)
        if merged_elements is not None:
            merged_elements = merge_kling3_elements(*merged_elements)

        payload = preflight_kling3_payload(
            mode=mode,
            aspect_ratio=aspect_ratio,
            duration=duration,
            multi_shots=multi_shots,
            sound=sound,
            prompt=prompt,
            shots_text=shots_text,
            first_frame=first_frame,
            last_frame=last_frame,
            elements=merged_elements,
            log=log,
        )
        payload_input = payload.get("input", {})
        image_urls = payload_input.get("image_urls") or []
        element_items = payload_input.get("kling_elements") or []
        element_names = [
            str(item.get("name")).strip()
            for item in element_items
            if isinstance(item, dict) and item.get("name")
        ]

        notes_lines = [
            "VALID: Kling 3.0 preflight checks passed.",
            "No createTask call was made.",
            f"Mode: {payload_input.get('mode')}",
            f"Multi-shots: {payload_input.get('multi_shots')}",
            f"Duration sent: {payload_input.get('duration')}s",
            f"Frame inputs resolved: {len(image_urls)}",
            f"Aspect ratio in payload: {payload_input.get('aspect_ratio')}",
            f"Elements provided: {len(element_items)}",
        ]

        if payload_input.get("multi_shots"):
            shot_count = len(payload_input.get("multi_prompt") or [])
            notes_lines.append(f"Shot count: {shot_count}")
        else:
            notes_lines.append(f"Sound enabled: {bool(payload_input.get('sound', False))}")

        if element_names:
            notes_lines.append("Element names: " + ", ".join(element_names))

        notes = "\n".join(notes_lines)
        return (payload, json.dumps(payload, indent=2, ensure_ascii=False), notes)


class KIE_Flux2_I2I:
    HELP = """
KIE Flux 2 (Image-to-Image)

Generate an image from one or more input images using Flux 2 Pro or Flux 2 Flex.

Inputs:
- images: Source image batch (1-8 images; all uploaded)
- prompt: Text prompt (required, 3–5000 chars)
- model: flux-2/pro-image-to-image or flux-2/flex-image-to-image
- aspect_ratio: Output aspect ratio (enum)
- resolution: 1K or 2K
- log: Console logging on/off

Outputs:
- IMAGE: ComfyUI image tensor (BHWC float32 0–1)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "prompt": ("STRING", {"multiline": True}),
                "model": ("COMBO", {"options": FLUX2_MODEL_OPTIONS, "default": "flux-2/pro-image-to-image"}),
                "aspect_ratio": ("COMBO", {"options": FLUX2_ASPECT_RATIO_OPTIONS, "default": "1:1"}),
                "resolution": ("COMBO", {"options": FLUX2_RESOLUTION_OPTIONS, "default": "1K"}),
            },
            "optional": {
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        images: torch.Tensor,
        prompt: str,
        model: str = "flux-2/pro-image-to-image",
        aspect_ratio: str = "1:1",
        resolution: str = "1K",
        log: bool = True,
        poll_interval_s: float = 10.0,
        timeout_s: int = 300,
    ):
        image_tensor = run_flux2_i2i(
            model=model,
            prompt=prompt,
            images=images,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            poll_interval_s=poll_interval_s,
            timeout_s=timeout_s,
            log=log,
        )
        return (image_tensor,)


class KIE_Gemini3Pro_LLM:
    HELP = """
KIE Gemini (LLM) [Experimental]

Generate text using Gemini 2.5/3 (Pro/Flash).

Inputs:
- model: Gemini model selection (2.5/3 Pro/Flash)
- prompt: Text prompt (required if messages_json is empty)
- role: Message role for the prompt (developer/system/user/assistant/tool)
- images: Optional image batch to include as media content
- video: Optional video input to include as media content
- audio: Optional audio input to include as media content
- messages_json: Optional JSON array of message objects (overrides prompt/role/media)
- stream: Stream responses (SSE); output is returned after completion
- include_thoughts: Include reasoning content in output
- reasoning_effort: low or high
- enable_google_search: Enable the Google Search tool (mutually exclusive with response_format_json)
- response_format_json: Optional JSON schema output format (mutually exclusive with Google Search)
- log: Console logging on/off

Outputs:
- STRING: Assistant response text
- STRING: Reasoning text (empty if include_thoughts is false)
- STRING: data (formatted JSON from last response chunk)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("COMBO", {"options": GEMINI3_MODEL_OPTIONS, "default": "gemini-3-pro"}),
                "prompt": ("STRING", {"multiline": True}),
                "role": ("COMBO", {"options": GEMINI3_ROLE_OPTIONS, "default": "user"}),
            },
            "optional": {
                "images": ("IMAGE",),
                "video": ("VIDEO",),
                "audio": ("AUDIO",),
                "stream": ("BOOLEAN", {"default": True}),
                "include_thoughts": ("BOOLEAN", {"default": True}),
                "reasoning_effort": ("COMBO", {"options": GEMINI3_REASONING_EFFORT_OPTIONS, "default": "high"}),
                "enable_google_search": ("BOOLEAN", {"default": False}),
                "messages_json": ("STRING", {"multiline": True, "default": ""}),
                "response_format_json": ("STRING", {"multiline": True, "default": ""}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("text", "reasoning", "data")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        prompt: str,
        model: str = "gemini-3-pro",
        role: str = "user",
        images: torch.Tensor | None = None,
        video: object | None = None,
        audio: object | None = None,
        messages_json: str = "",
        stream: bool = True,
        include_thoughts: bool = True,
        reasoning_effort: str = "high",
        enable_google_search: bool = False,
        response_format_json: str = "",
        log: bool = True,
    ):
        content, reasoning, raw_json = run_gemini3_pro_chat(
            model=model,
            prompt=prompt,
            messages_json=messages_json,
            role=role,
            images=images,
            video=video,
            audio=audio,
            stream=stream,
            include_thoughts=include_thoughts,
            reasoning_effort=reasoning_effort,
            enable_google_search=enable_google_search,
            response_format_json=response_format_json,
            log=log,
        )
        return (content, reasoning, raw_json)


class KIE_Suno_Music_Basic:
    HELP = """
KIE Suno Music (Basic)

Create a Suno music generation task via KIE API. Returns two AUDIO outputs and record JSON.

Inputs:
- title: Track title (required in custom mode)
- style: Style text (required in custom mode)
- prompt: Text prompt (lyrics in custom mode when instrumental is false)
- custom_mode: Enable custom mode (required)
- instrumental: Instrumental-only mode (required)
- model: V4 / V4_5 / V4_5PLUS / V4_5ALL / V5

Optional:
- negative_tags: Optional tags to avoid
- vocal_gender: m or f (custom mode only)
- log: Console logging on/off

Outputs:
- AUDIO: Generated audio 1
- AUDIO: Generated audio 2
- STRING: data
- IMAGE: Cover image 1
- IMAGE: Cover image 2
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "title": ("STRING", {"default": ""}),
                "style": ("STRING", {"default": "", "multiline": True}),
                "prompt": ("STRING", {"multiline": True}),
                "custom_mode": ("BOOLEAN", {"default": True}),
                "instrumental": ("BOOLEAN", {"default": True}),
                "model": ("COMBO", {"options": SUNO_MODEL_OPTIONS, "default": "V4_5"}),
            },
            "optional": {
                "negative_tags": ("STRING", {"default": ""}),
                "vocal_gender": ("COMBO", {"options": ["male", "female"], "default": "male"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("AUDIO", "AUDIO", "STRING", "IMAGE", "IMAGE")
    RETURN_NAMES = ("audio_1", "audio_2", "data", "image_1", "image_2")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        title: str,
        style: str,
        prompt: str,
        custom_mode: bool,
        instrumental: bool,
        model: str,
        negative_tags: str = "",
        vocal_gender: str = "male",
        log: bool = True,
    ):
        gender_value = "m" if vocal_gender == "male" else "f"
        audio_output_1, audio_output_2, raw_json, image_output_1, image_output_2 = run_suno_generate(
            prompt=prompt,
            custom_mode=custom_mode,
            instrumental=instrumental,
            model=model,
            style=style,
            title=title,
            negative_tags=negative_tags,
            vocal_gender=gender_value,
            log=log,
        )
        return (audio_output_1, audio_output_2, raw_json, image_output_1, image_output_2)


class KIE_Suno_Music_Advanced:
    HELP = """
KIE Suno Music (Advanced)

Create a Suno music generation task via KIE API. Returns two AUDIO outputs and record JSON.

Inputs:
- title: Track title (required in custom mode)
- style: Style text (required in custom mode)
- prompt: Text prompt (lyrics in custom mode when instrumental is false)
- custom_mode: Enable custom mode (required)
- instrumental: Instrumental-only mode (required)
- model: V4 / V4_5 / V4_5PLUS / V4_5ALL / V5

Optional:
- negative_tags: Optional tags to avoid
- vocal_gender: m or f (custom mode only)
- style_weight / weirdness_constraint / audio_weight: 0..1
- log: Console logging on/off

Outputs:
- AUDIO: Generated audio 1
- AUDIO: Generated audio 2
- STRING: data
- IMAGE: Cover image 1
- IMAGE: Cover image 2
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "title": ("STRING", {"default": ""}),
                "style": ("STRING", {"default": "", "multiline": True}),
                "prompt": ("STRING", {"multiline": True}),
                "custom_mode": ("BOOLEAN", {"default": True}),
                "instrumental": ("BOOLEAN", {"default": True}),
                "model": ("COMBO", {"options": SUNO_MODEL_OPTIONS, "default": "V4_5"}),
            },
            "optional": {
                "negative_tags": ("STRING", {"default": ""}),
                "vocal_gender": ("COMBO", {"options": ["male", "female"], "default": "male"}),
                "style_weight": ("FLOAT", {"default": 0.65, "min": 0.0, "max": 1.0, "step": 0.01}),
                "weirdness_constraint": ("FLOAT", {"default": 0.65, "min": 0.0, "max": 1.0, "step": 0.01}),
                "audio_weight": ("FLOAT", {"default": 0.65, "min": 0.0, "max": 1.0, "step": 0.01}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("AUDIO", "AUDIO", "STRING", "IMAGE", "IMAGE")
    RETURN_NAMES = ("audio_1", "audio_2", "data", "image_1", "image_2")
    FUNCTION = "generate"
    CATEGORY = "kie/api"

    def generate(
        self,
        title: str,
        style: str,
        prompt: str,
        custom_mode: bool,
        instrumental: bool,
        model: str,
        negative_tags: str = "",
        vocal_gender: str = "male",
        style_weight: float = 0.65,
        weirdness_constraint: float = 0.65,
        audio_weight: float = 0.65,
        log: bool = True,
    ):
        gender_value = "m" if vocal_gender == "male" else "f"
        audio_output_1, audio_output_2, raw_json, image_output_1, image_output_2 = run_suno_generate(
            prompt=prompt,
            custom_mode=custom_mode,
            instrumental=instrumental,
            model=model,
            style=style,
            title=title,
            negative_tags=negative_tags,
            vocal_gender=gender_value,
            style_weight=style_weight,
            weirdness_constraint=weirdness_constraint,
            audio_weight=audio_weight,
            log=log,
        )
        return (audio_output_1, audio_output_2, raw_json, image_output_1, image_output_2)


class KIE_GridSlice:
    HELP = """
KIE Grid Slice

Slice a single grid image into equal tiles, optionally cropping borders and removing gutters.

Inputs:
- IMAGE: Grid image batch (BHWC float32 0–1)
- grid: 2x2, 2x3, or 3x3 layout
- outer_crop_px: Pixels to trim from each side before slicing
- gutter_px: Pixels to remove between tiles inside the grid
- order: Tile ordering (row-major or column-major)
- process_batch: Process only the first image or all images in the batch
- log: Console logging on/off

Outputs:
- IMAGE: Tile batch (4, 6, or 9 per processed image)
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
            },
            "optional": {
                "grid": ("COMBO", {"options": ["2x2", "2x3", "3x3"], "default": "2x2"}),
                "outer_crop_px": ("INT", {"default": 0, "min": 0, "max": 8192, "step": 1}),
                "gutter_px": ("INT", {"default": 0, "min": 0, "max": 8192, "step": 1}),
                "order": ("COMBO", {"options": ["row-major", "column-major"], "default": "row-major"}),
                "process_batch": ("COMBO", {"options": ["first", "all"], "default": "first"}),
                "log": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("tiles",)
    FUNCTION = "slice"
    CATEGORY = "kie/helpers"

    def slice(
        self,
        image: torch.Tensor,
        grid: str = "2x2",
        outer_crop_px: int = 0,
        gutter_px: int = 0,
        order: str = "row-major",
        process_batch: str = "first",
        log: bool = True,
    ):
        tile_batch = slice_grid_tensor(
            image=image,
            grid=grid,
            outer_crop_px=outer_crop_px,
            gutter_px=gutter_px,
            order=order,
            process_batch=process_batch,
            log=log,
        )
        return (tile_batch,)


class KIEParsePromptGridJSON:
    HELP = """
KIE Parse Prompt Grid JSON (1..9)

Parse LLM JSON containing up to 9 prompts and return each prompt as a separate string output.

Inputs:
- json_text: Raw JSON from an LLM (list or object), wired STRING input
- default_prompt: Fallback prompt if parsing yields no prompts
- max_items: Cap the number of prompts (1..9)
- strict: Raise errors when parsing fails or yields no prompts

Outputs:
- p1..p9: Prompt strings (empty if missing)
- count: Number of prompts parsed
- prompts_list: Raw list of prompts for future automation
"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "json_text": ("STRING", {"forceInput": True}),
            },
            "optional": {
                "default_prompt": ("STRING", {"default": ""}),
                "max_items": ("INT", {"default": 9, "min": 1, "max": 9}),
                "strict": ("BOOLEAN", {"default": False}),
                "debug": ("BOOLEAN", {"default": False}),
            },
        }

    RETURN_TYPES = (
        "STRING",
        "STRING",
        "STRING",
        "STRING",
        "STRING",
        "STRING",
        "STRING",
        "STRING",
        "STRING",
        "INT",
        "STRING",
        "STRING",
    )
    RETURN_NAMES = (
        "prompt 1",
        "prompt 2",
        "prompt 3",
        "prompt 4",
        "prompt 5",
        "prompt 6",
        "prompt 7",
        "prompt 8",
        "prompt 9",
        "count",
        "prompts_list",
        "prompts_list_seq",
    )
    OUTPUT_IS_LIST = (
        False,
        False,
        False,
        False,
        False,
        False,
        False,
        False,
        False,
        False,
        False,
        True,
    )
    FUNCTION = "parse"
    CATEGORY = "kie/helpers"

    def parse(
        self,
        json_text: str,
        default_prompt: str = "",
        max_items: int = 9,
        strict: bool = False,
        debug: bool = False,
    ):
        fallback = (default_prompt or "").strip()
        if not (json_text or "").strip() and fallback:
            json_text = fallback

        try:
            prompts = parse_prompts_json(json_text, max_items=max_items, strict=strict, debug=debug)
        except ValueError:
            if strict or not fallback:
                raise
            prompts = [fallback]

        if not prompts and fallback and not strict:
            prompts = [fallback]

        if not prompts:
            if debug:
                parse_prompts_json(json_text, max_items=max_items, strict=True, debug=True)
            raise ValueError(
                "No prompts found in json_text and no default_prompt provided. "
                "Supported keys: prompts (array), prompt1/prompt_1/p1, numeric keys."
            )

        padded = prompts[:9] + [""] * (9 - len(prompts))
        count = len(prompts)
        return (*padded, count, prompts, prompts)


class KIE_SystemPrompt_Selector:
    HELP = """
KIE System Prompt Selector

Combine a user prompt with a system prompt template loaded from the `prompts/` folder.

Template format (in prompts/images or prompts/videos .txt files):
- name: <dropdown label>
- system prompt below
- <system prompt body with optional {user_prompt} placeholder>

Inputs:
- user_prompt: The user prompt text to inject
- system_template: Dropdown from prompt files (images/videos)

Outputs:
- STRING: Combined prompt
"""

    @classmethod
    def INPUT_TYPES(cls):
        try:
            templates = _scan_system_prompt_templates()
            options = sorted(templates.keys())
        except RuntimeError:
            options = []

        if not options:
            options = ["(no templates found)"]

        return {
            "required": {
                "user_prompt": ("STRING", {"multiline": True, "default": ""}),
                "system_template": ("COMBO", {"options": options}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "build"
    CATEGORY = "kie/helpers"

    def build(self, user_prompt: str, system_template: str):
        templates = _scan_system_prompt_templates()
        if system_template not in templates:
            raise RuntimeError(
                f"System template '{system_template}' not found in {_system_prompt_dir()}."
            )

        template = templates[system_template]
        user_prompt = (user_prompt or "").strip()
        if SYSTEM_PROMPT_PLACEHOLDER in template:
            combined = template.replace(SYSTEM_PROMPT_PLACEHOLDER, user_prompt)
        elif template and user_prompt:
            combined = f"{template}\n\n{user_prompt}"
        else:
            combined = template or user_prompt

        return (combined,)


NODE_CLASS_MAPPINGS = {
    "KIE_GetRemainingCredits": KIE_GetRemainingCredits,
    "KIE_NanoBananaPro_Image": KIE_NanoBananaPro_Image,
    "KIE_NanoBanana2_Image": KIE_NanoBanana2_Image,
    "KIE_NanoBanana3_Image": KIE_NanoBanana3_Image,
    "KIE_NanoBanana3_LayerDecomposition": KIE_NanoBanana3_LayerDecomposition,
    "KIE_GPTImage2_TextToImage": KIE_GPTImage2_TextToImage,
    "KIE_GPTImage2_ImageToImage": KIE_GPTImage2_ImageToImage,
    "KIE_Seedream5Pro_TextToImage": KIE_Seedream5Pro_TextToImage,
    "KIE_Seedream5Pro_ImageToImage": KIE_Seedream5Pro_ImageToImage,
    "KIE_Seedream5Lite_TextToImage": KIE_Seedream5Lite_TextToImage,
    "KIE_Seedream5Lite_ImageToImage": KIE_Seedream5Lite_ImageToImage,
    "KIE_Seedream5Flash_TextToImage": KIE_Seedream5Flash_TextToImage,
    "KIE_Seedream5Flash_ImageToImage": KIE_Seedream5Flash_ImageToImage,
    "KIE_Seedream5Flash_LayerDecomposition": KIE_Seedream5Flash_LayerDecomposition,
    "KIE_Seedream5Pro_LayerDecomposition": KIE_Seedream5Pro_LayerDecomposition,
    "KIE_Seedream45_TextToImage": KIE_Seedream45_TextToImage,
    "KIE_Seedream45_Edit": KIE_Seedream45_Edit,
    "KIE_GrokImagine_T2I": KIE_GrokImagine_T2I,
    "KIE_GrokImagine_I2I": KIE_GrokImagine_I2I,
    "KIE_SeedanceV1Pro_Fast_I2V": KIE_SeedanceV1Pro_Fast_I2V,
    "KIE_Seedance15Pro_I2V": KIE_Seedance15Pro_I2V,
    "KIE_Seedance2_Video": KIE_Seedance2_Video,
    "KIE_Seedance2_Preflight": KIE_Seedance2_Preflight,
    "KIE_Kling25_I2V_Pro": KIE_Kling25_I2V_Pro,
    "KIE_Kling26_I2V": KIE_Kling26_I2V,
    "KIE_Kling26_T2V": KIE_Kling26_T2V,
    "KIE_Kling26Motion_I2V": KIE_Kling26Motion_I2V,
    "KIE_Kling3Motion_I2V": KIE_Kling3Motion_I2V,
    "KIE_KlingElements": KIE_KlingElements,
    "KIE_KlingElementsBatch": KIE_KlingElementsBatch,
    "KIE_Kling3_Video": KIE_Kling3_Video,
    "KIE_Kling3_Preflight": KIE_Kling3_Preflight,
    "KIE_Flux2_I2I": KIE_Flux2_I2I,
    "KIE_GrokImagine_T2V": KIE_GrokImagine_T2V,
    "KIE_GrokImagine_I2V": KIE_GrokImagine_I2V,
    "KIE_Gemini3Pro_LLM": KIE_Gemini3Pro_LLM,
    "KIE_Suno_Music_Basic": KIE_Suno_Music_Basic,
    "KIE_Suno_Music_Advanced": KIE_Suno_Music_Advanced,
    "KIE_GridSlice": KIE_GridSlice,
    "KIEParsePromptGridJSON": KIEParsePromptGridJSON,
    "KIE_SystemPrompt_Selector": KIE_SystemPrompt_Selector,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "KIE_GetRemainingCredits": "KIE Get Remaining Credits",
    "KIE_NanoBananaPro_Image": "KIE Nano Banana Pro (Image)",
    "KIE_NanoBanana2_Image": "Nano Banana 2",
    "KIE_NanoBanana3_Image": "Nano Banana 3",
    "KIE_NanoBanana3_LayerDecomposition": "Nano Banana 3 Layer Decomposition",
    "KIE_GPTImage2_TextToImage": "KIE GPT Image (Text-to-Image)",
    "KIE_GPTImage2_ImageToImage": "KIE GPT Image (Image-to-Image)",
    "KIE_Seedream5Pro_TextToImage": "KIE Seedream 5.0 Pro Text-To-Image",
    "KIE_Seedream5Pro_ImageToImage": "KIE Seedream 5.0 Pro Image-To-Image",
    "KIE_Seedream5Lite_TextToImage": "KIE Seedream 5.0 Lite Text-To-Image",
    "KIE_Seedream5Lite_ImageToImage": "KIE Seedream 5.0 Lite Image-To-Image",
    "KIE_Seedream5Flash_TextToImage": "KIE Seedream 5.0 Flash Text-To-Image",
    "KIE_Seedream5Flash_ImageToImage": "KIE Seedream 5.0 Flash Image-To-Image",
    "KIE_Seedream5Flash_LayerDecomposition": "KIE Seedream 5.0 Flash Layer Decomposition",
    "KIE_Seedream5Pro_LayerDecomposition": "KIE Seedream 5.0 Pro Layer Decomposition",
    "KIE_Seedream45_TextToImage": "KIE Seedream 4.5 Text-To-Image",
    "KIE_Seedream45_Edit": "KIE Seedream 4.5 Edit",
    "KIE_GrokImagine_T2I": "KIE Grok Imagine (T2I)",
    "KIE_GrokImagine_I2I": "KIE Grok Imagine (I2I)",
    "KIE_SeedanceV1Pro_Fast_I2V": "KIE Seedance V1 Pro Fast (I2V)",
    "KIE_Seedance15Pro_I2V": "KIE Seedance 1.5 Pro (I2V/T2V)",
    "KIE_Seedance2_Video": "KIE Seedance 2.0 (Video)",
    "KIE_Seedance2_Preflight": "KIE Seedance 2.0 Preflight",
    "KIE_Kling25_I2V_Pro": "KIE Kling 2.5 I2V Pro",
    "KIE_Kling26_I2V": "KIE Kling 2.6 (I2V)",
    "KIE_Kling26_T2V": "KIE Kling 2.6 (T2V)",
    "KIE_Kling26Motion_I2V": "KIE Kling 2.6 Motion-Control (I2V)",
    "KIE_Kling3Motion_I2V": "KIE Kling 3.0 Motion-Control (I2V)",
    "KIE_KlingElements": "KIE Kling Elements",
    "KIE_KlingElementsBatch": "KIE Kling Elements Batch",
    "KIE_Kling3_Video": "KIE Kling 3.0 (Video)",
    "KIE_Kling3_Preflight": "KIE Kling 3.0 Preflight",
    "KIE_Flux2_I2I": "KIE Flux 2 (Image-to-Image)",
    "KIE_GrokImagine_T2V": "KIE Grok Imagine (T2V)",
    "KIE_GrokImagine_I2V": "KIE Grok Imagine (I2V)",
    "KIE_Gemini3Pro_LLM": "KIE Gemini (LLM) [Experimental]",
    "KIE_Suno_Music_Basic": "KIE Suno Music (Basic)",
    "KIE_Suno_Music_Advanced": "KIE Suno Music (Advanced)",
    "KIE_GridSlice": "KIE Grid Slice",
    "KIEParsePromptGridJSON": "KIE Parse Prompt Grid JSON (1..9)",
    "KIE_SystemPrompt_Selector": "KIE System Prompt Selector",
}

# Mixed registries are supported: ComfyUI detects V3 classes when exposing schemas
# and executing nodes. Keep V1 classes/IDs intact for old UI and API workflows.
try:
    from comfy_api.latest import io as _native_io
except ImportError:
    _native_io = None

if _native_io is not None and hasattr(_native_io, "DynamicCombo"):
    from .gpt_image_nodes import KIE_GPTImage_TextToImage, KIE_GPTImage_ImageToImage

    NODE_CLASS_MAPPINGS.update({
        "KIE_GPTImage_TextToImage": KIE_GPTImage_TextToImage,
        "KIE_GPTImage_ImageToImage": KIE_GPTImage_ImageToImage,
    })
    NODE_DISPLAY_NAME_MAPPINGS.update({
        "KIE_GPTImage_TextToImage": "KIE GPT Image (Text-to-Image)",
        "KIE_GPTImage_ImageToImage": "KIE GPT Image (Image-to-Image)",
        "KIE_GPTImage2_TextToImage": "KIE GPT Image (Text-to-Image) [Legacy]",
        "KIE_GPTImage2_ImageToImage": "KIE GPT Image (Image-to-Image) [Legacy]",
    })
