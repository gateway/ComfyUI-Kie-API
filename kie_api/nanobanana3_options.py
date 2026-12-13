"""Dependency-free Nano Banana 3 request validation (provider docs, 2026-12-13)."""

from urllib.parse import urlparse

MODEL_NAME = "nano-banana-3"
LAYER_MODEL_NAME = "nano-banana-3-layer-decomposition"
ASPECT_RATIO_OPTIONS = ["auto", "1:1", "2:3", "3:2", "1:4", "4:1", "3:4", "4:3",
                        "4:5", "5:4", "1:8", "8:1", "9:16", "16:9", "21:9"]
RESOLUTION_OPTIONS = ["1K", "2K", "4K", "8K"]
BACKGROUND_OPTIONS = ["auto", "transparent", "opaque"]
OUTPUT_FORMAT_OPTIONS = ["auto", "png", "jpeg", "webp"]
LAYER_MODE_OPTIONS = ["Automatic", "Fixed count (unverified)", "Describe layers (unverified)"]
MAX_IMAGE_BYTES = 50 * 1024 * 1024


def _text(value, name, limit, required=False):
    if not isinstance(value, str) or (required and not value.strip()):
        raise RuntimeError(f"{name} must be {'nonblank ' if required else ''}text.")
    if len(value) > limit:
        raise RuntimeError(f"{name} exceeds {limit} characters.")
    return value


def _enum(value, options, name):
    if value not in options:
        raise RuntimeError(f"Invalid {name}; choose one of {', '.join(options)}.")
    return value


def validate_video_url(value):
    """Validate URL shape; provider checks public access, byte size and duration."""
    if not isinstance(value, str):
        raise RuntimeError("video_url must be text.")
    value = value.strip()
    if not value:
        return ""
    try:
        parsed = urlparse(value)
        host = (parsed.hostname or "").lower()
        valid = (parsed.scheme in ("http", "https") and host and not parsed.username
                 and not parsed.password and not any(c.isspace() for c in value))
        youtube = host in ("youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be")
        if not valid or not (youtube or parsed.path.lower().endswith((".mp4", ".mov", ".webm"))):
            raise ValueError()
    except ValueError as exc:
        raise RuntimeError("video_url must be a public YouTube URL or an HTTP(S) MP4, MOV or WebM URL.") from exc
    return value


def build_generation_payload(*, prompt, image_count=0, has_mask=False, video_url="",
                             aspect_ratio="auto", resolution="1K", background="auto", output_format="auto"):
    _text(prompt, "prompt", 20000, required=True)
    _enum(aspect_ratio, ASPECT_RATIO_OPTIONS, "aspect_ratio")
    _enum(resolution, RESOLUTION_OPTIONS, "resolution")
    _enum(background, BACKGROUND_OPTIONS, "background")
    output_format = "jpeg" if output_format == "jpg" else output_format
    _enum(output_format, OUTPUT_FORMAT_OPTIONS, "output_format")
    video_url = validate_video_url(video_url)
    limit = 13 if has_mask else 14
    if type(image_count) is not int or not 0 <= image_count <= limit:
        raise RuntimeError(f"Connect at most {limit} images; extra images are never truncated.")
    if has_mask and (not image_count or video_url or aspect_ratio != "auto" or background != "auto"):
        raise RuntimeError("mask requires 1–13 images, aspect_ratio=auto, background=auto and no video_url.")
    if background == "transparent" and output_format == "jpeg":
        raise RuntimeError("Transparent output requires auto, png or webp; JPEG cannot preserve alpha.")
    inputs = dict(prompt=prompt, aspect_ratio=aspect_ratio, resolution=resolution,
                  background=background, output_format=output_format, image_input=[])
    if video_url:
        inputs["video_url"] = video_url
    return {"model": MODEL_NAME, "input": inputs}


def build_layer_payload(*, prompt="", advanced=False, layer_mode="Automatic", num_layers=3,
                        layer_prompts="", aspect_ratio="auto", resolution="1K"):
    _text(prompt, "prompt", 2000)
    if type(advanced) is not bool:
        raise RuntimeError("advanced must be a boolean.")
    inputs = {}
    if prompt.strip():
        inputs["prompt"] = prompt
    if advanced:
        _enum(layer_mode, LAYER_MODE_OPTIONS, "layer_mode")
        inputs["aspect_ratio"] = _enum(aspect_ratio, ASPECT_RATIO_OPTIONS, "aspect_ratio")
        inputs["resolution"] = _enum(resolution, RESOLUTION_OPTIONS, "resolution")
        if layer_mode == "Fixed count (unverified)":
            if type(num_layers) is not int or num_layers not in (3, 4, 5, 6):
                raise RuntimeError("num_layers must be an integer from 3 to 6, including background.")
            inputs["num_layers"] = num_layers
        elif layer_mode == "Describe layers (unverified)":
            _text(layer_prompts, "layer_prompts", 4000)
            labels = [line.strip() for line in layer_prompts.splitlines() if line.strip()]
            if not 3 <= len(labels) <= 6 or any(len(label) > 500 for label in labels):
                raise RuntimeError("Describe 3–6 nonblank lines, background first, at most 500 characters each.")
            inputs["layer_prompts"] = labels
    # Ignore inactive widgets, including stale values in saved workflows.
    return {"model": LAYER_MODEL_NAME, "input": inputs}
