"""Nano Banana 3 generation and independent layer decomposition jobs."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import time

import numpy as np
from PIL import Image
import torch

from .auth import _load_api_key
from .credits import _log_remaining_credits
from .images import _download_image, _image_bytes_to_tensor_and_mask
from .jobs import _create_task, _poll_task_until_complete
from .log import _log
from .nanobanana3_media import collect_layer_results, inspect_image
from .nanobanana3_options import MAX_IMAGE_BYTES, build_generation_payload, build_layer_payload
from .results import _extract_result_urls
from .upload import _image_tensor_to_png_bytes, _upload_image
from .validation import _mask_plane, _validate_image_tensor_batch


def _validate_images(images, *, maximum):
    images = _validate_image_tensor_batch(images)
    if images.shape[0] > maximum or images.shape[1] < 1 or images.shape[2] < 1:
        raise RuntimeError(f"Connect 1–{maximum} nonempty RGB images; extra images are never truncated.")
    for image in images:
        if not image.is_floating_point() or not torch.isfinite(image).all() or (image < 0).any() or (image > 1).any():
            raise RuntimeError("images must contain finite floating-point values from 0 to 1.")
    return images


def _check_png_size(data):
    if len(data) > MAX_IMAGE_BYTES:
        raise RuntimeError("Encoded input PNG exceeds 50 MB. Resize before connecting it.")
    return data


def _encode_png(pixels):
    return _check_png_size(_image_tensor_to_png_bytes(pixels))


def _prepare_mask(mask, images):
    plane = _mask_plane(mask, images.shape[1], images.shape[2], "mask")
    output = BytesIO()
    Image.fromarray(np.rint(plane * 255).astype(np.uint8), "L").save(output, format="PNG")
    return _check_png_size(output.getvalue())


def _upload_sources(images, mask_bytes, directory):
    """Encode/check every source before authentication or uploading the first file."""
    paths = []
    if images is not None:
        for index, image in enumerate(images):
            path = Path(directory) / f"image_{index}.png"
            path.write_bytes(_encode_png(image))
            paths.append(path)
    if mask_bytes is not None:
        mask_path = Path(directory) / "mask.png"
        mask_path.write_bytes(mask_bytes)
    api_key = _load_api_key()
    urls = [_upload_image(api_key, path.read_bytes()) for path in paths]
    mask_url = _upload_image(api_key, mask_path.read_bytes()) if mask_bytes is not None else None
    return api_key, urls, mask_url


def _completed_task(api_key, payload, log, poll_interval_s, timeout_s):
    """Submit exactly once; never wrap createTask in a whole-job retry loop."""
    _log(log, f"Creating {payload['model']} task (single submission)...")
    started = time.time()
    task_id, _ = _create_task(api_key, payload)
    _log(log, f"Task created: {task_id}. Polling for completion...")
    try:
        record = _poll_task_until_complete(api_key, task_id, poll_interval_s, timeout_s, log, started)
        urls = _extract_result_urls(record)
        if any(not isinstance(url, str) or not url.strip() for url in urls):
            raise RuntimeError("Provider returned an invalid result URL.")
    except Exception as exc:
        raise RuntimeError(f"Task {task_id} was submitted; status retrieval failed. Check this task before requeueing (another run may charge again). {exc}") from exc
    _log_remaining_credits(log, record, api_key, _log)
    return task_id, urls


def _download_result(url):
    """Only retry artifact retrieval, never the paid job."""
    for attempt in range(3):
        try:
            return _download_image(url)
        except RuntimeError:
            if attempt == 2:
                raise
            time.sleep(1)


def run_nanobanana3_image_job(*, prompt, images=None, mask=None, video_url="", aspect_ratio="auto",
                            resolution="1K", background="auto", output_format="auto", log=True,
                            poll_interval_s=10.0, timeout_s=2000):
    if images is not None:
        images = _validate_images(images, maximum=13 if mask is not None else 14)
    payload = build_generation_payload(prompt=prompt, image_count=0 if images is None else images.shape[0],
        has_mask=mask is not None, video_url=video_url, aspect_ratio=aspect_ratio,
        resolution=resolution, background=background, output_format=output_format)
    mask_bytes = _prepare_mask(mask, images) if mask is not None else None
    with TemporaryDirectory(prefix="kie_nb3_inputs_") as directory:
        api_key, urls, mask_url = _upload_sources(images, mask_bytes, directory)
    payload["input"]["image_input"] = urls
    if mask_url:
        payload["input"]["mask_url"] = mask_url
    task_id, result_urls = _completed_task(api_key, payload, log, poll_interval_s, timeout_s)
    try:
        if len(result_urls) != 1:
            raise RuntimeError("Expected exactly one generated image.")
        data = _download_result(result_urls[0])
        metadata = inspect_image(data)
        if background == "transparent" and not metadata["has_alpha"]:
            raise RuntimeError("Provider output has no alpha channel despite transparent background request.")
        image, result_mask = _image_bytes_to_tensor_and_mask(data)
        return image, result_mask, task_id
    except Exception as exc:
        raise RuntimeError(f"Task {task_id} completed, but image retrieval failed. Do not regenerate to retry a download. {exc}") from exc


def run_nanobanana3_layer_job(*, image, prompt="", save_originals=True, advanced=False,
                            layer_mode="Automatic", num_layers=3, layer_prompts="", aspect_ratio="auto",
                            resolution="1K", log=True, poll_interval_s=10.0, timeout_s=2000):
    image = _validate_images(image, maximum=1)
    if type(save_originals) is not bool:
        raise RuntimeError("save_originals must be a boolean.")
    payload = build_layer_payload(prompt=prompt, advanced=advanced, layer_mode=layer_mode,
        num_layers=num_layers, layer_prompts=layer_prompts, aspect_ratio=aspect_ratio, resolution=resolution)
    requested = dict(payload["input"])
    expected = len(requested["layer_prompts"]) if "layer_prompts" in requested else requested.get("num_layers")
    _log(log, f"Layer billing includes background: expected {expected} layers." if expected else
         "Layer billing includes background: automatic count and total cost are variable.")
    if advanced:
        _log(log, "Advanced layer controls are unverified against completed jobs.")
    with TemporaryDirectory(prefix="kie_nb3_inputs_") as directory:
        api_key, urls, _ = _upload_sources(image, None, directory)
    payload["input"]["image_url"] = urls[0]
    task_id, result_urls = _completed_task(api_key, payload, log, poll_interval_s, timeout_s)
    output_dir = None
    try:
        import folder_paths

        output_dir = folder_paths.get_output_directory()
        return collect_layer_results(result_urls, download=_download_result, task_id=task_id,
            output_dir=output_dir, save_originals=save_originals, requested=requested)
    except Exception as exc:
        recovery = ""
        if save_originals and output_dir is not None:
            directory = Path(output_dir) / "kie" / "nano_banana_3" / task_id
            recovery = f" Any originals/manifest already saved are under {directory}; files may be incomplete."
        elif not save_originals:
            recovery = " Original export was disabled; no persistent originals were saved."
        raise RuntimeError(
            f"Task {task_id} completed, but layer retrieval/export failed. "
            "Retrieve this existing task before requeueing; another run may charge again."
            f"{recovery} {exc}"
        ) from exc
