"""Stream original layer files to disk; validate before allocating output batches."""

from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from typing import Any


def inspect_image(data):
    from PIL import Image

    with Image.open(BytesIO(data)) as image:
        actual = (image.format or "").lower()
        if actual not in ("png", "jpeg", "webp") or getattr(image, "n_frames", 1) != 1:
            raise RuntimeError("Expected one PNG, JPEG or WebP image, not animation.")
        image.load()
        has_alpha = "A" in image.getbands() or "transparency" in image.info
        transparent = has_alpha and image.convert("RGBA").getchannel("A").getextrema()[0] < 255
        return dict(format=actual, width=image.width, height=image.height,
                    has_alpha=has_alpha, transparent=bool(transparent))


def collect_layer_results(urls, *, download, task_id, output_dir, save_originals=True, requested=None):
    """Retain every download, fail on ambiguous order; never infer/reorder objects."""
    if type(save_originals) is not bool:
        raise RuntimeError("save_originals must be a boolean.")
    if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", task_id):
        raise RuntimeError("Provider returned an unsafe task ID for layer export.")
    if not urls:
        raise RuntimeError("Provider returned no layer URLs.")
    with TemporaryDirectory(prefix="kie_nb3_layers_") as temporary:
        directory = Path(output_dir) / "kie" / "nano_banana_3" / task_id if save_originals else Path(temporary)
        directory.mkdir(parents=True, exist_ok=True)
        records: list[dict[str, Any]] = []
        issues: list[str] = []
        manifest = {"task_id": task_id, "model": "nano-banana-3-layer-decomposition",
                    "requested": requested or {}, "layer_count": len(urls), "outputs": [], "issues": []}
        manifest.update(outputs=records, issues=issues)
        labels = (requested or {}).get("layer_prompts", [])
        expected = len(labels) if labels else (requested or {}).get("num_layers")
        if expected is not None and len(urls) != expected:
            issues.append(f"Requested {expected} layers but provider returned {len(urls)}; label association is ambiguous.")
        manifest_path = directory / "manifest.json"

        def write_manifest():
            if save_originals:
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        # Save one compressed file at a time, before tensor decoding. No signed URLs in manifest.
        for index, url in enumerate(urls):
            record: dict[str, Any] = {"provider_index": index, "role": "background" if index == 0 else "element"}
            if len(labels) == len(urls) and index < len(labels):
                record["requested_label"] = labels[index]
            records.append(record)
            try:
                data = download(url)
            except Exception:
                issues.append(f"Download failed at provider index {index}.")
                record["error"] = "download failed"
                write_manifest()
                continue
            # Even malformed files remain available for diagnosis.
            path = directory / f"{index:02d}_{record['role']}.bin"
            path.write_bytes(data)
            record.update(path=str(path.resolve()), bytes=len(data))
            try:
                metadata = inspect_image(data)
                actual_path = path.with_suffix(".jpg" if metadata["format"] == "jpeg" else "." + metadata["format"])
                path.replace(actual_path)
                record.update(metadata, path=str(actual_path.resolve()))
            except Exception:
                issues.append(f"Invalid image at provider index {index}.")
                record["error"] = "invalid image"
            del data
            write_manifest()

        if len(records) < 2:
            issues.append("Expected an opaque background plus at least one foreground layer.")
        valid = [record for record in records if "format" in record]
        dimensions = None
        if valid:
            dimensions = (valid[0]["width"], valid[0]["height"])
            for record in valid:
                if (record["width"], record["height"]) != dimensions:
                    issues.append(f"Canvas dimensions differ at provider index {record['provider_index']}.")
                if record["provider_index"] == 0:
                    if record["transparent"]:
                        issues.append("First result is transparent; background order is ambiguous.")
                elif record["format"] != "png" or not record["has_alpha"] or not record["transparent"]:
                    issues.append(f"Foreground index {record['provider_index']} is not a transparent PNG; order/alpha is ambiguous.")
        write_manifest()
        if issues or dimensions is None:
            location = f" Originals and manifest retained at {manifest_path}." if save_originals else " Enable save_originals to retain files."
            raise RuntimeError(f"Layer task {task_id}: {' '.join(issues)}{location}")

        # Allocate once and fill in order, avoiding cat(list_of_full_size_float_tensors).
        import torch
        from .images import _image_bytes_to_tensor_and_mask

        width, height = dimensions
        layers = torch.empty((len(records) - 1, height, width, 3), dtype=torch.float32)
        masks = torch.empty((len(records) - 1, height, width), dtype=torch.float32)
        background, _ = _image_bytes_to_tensor_and_mask(Path(records[0]["path"]).read_bytes())
        for index, record in enumerate(records[1:]):
            image, mask = _image_bytes_to_tensor_and_mask(Path(record["path"]).read_bytes())
            layers[index].copy_(image[0])
            masks[index].copy_(mask[0])
            del image, mask
        return background, layers, masks, len(records), str(manifest_path.resolve()) if save_originals else "", task_id
