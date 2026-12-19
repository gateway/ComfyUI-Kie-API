"""Stream original layer files to disk; validate before allocating output batches."""

from contextlib import ExitStack
from io import BytesIO
import os
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryFile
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


def _pin_windows_directory(stack, path):
    """Hold a non-reparse directory against rename, removal and reparse writes."""
    if sys.platform != "win32":
        raise RuntimeError("Windows directory pinning is unavailable on this platform.")
    import ctypes
    from ctypes import WinDLL, WinError, get_last_error, wintypes

    class AttributeTagInfo(ctypes.Structure):
        _fields_ = [("FileAttributes", wintypes.DWORD), ("ReparseTag", wintypes.DWORD)]

    kernel = WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    inspect = kernel.GetFileInformationByHandleEx
    inspect.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    inspect.restype = wintypes.BOOL
    close = kernel.CloseHandle
    close.argtypes = [wintypes.HANDLE]
    close.restype = wintypes.BOOL

    # FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES participates in share checks;
    # FILE_SHARE_READ only (deny write/delete sharing);
    # OPEN_EXISTING; BACKUP_SEMANTICS | OPEN_REPARSE_POINT.
    handle = create(str(path), 0x81, 0x1, None, 3, 0x02000000 | 0x00200000, None)
    if handle == ctypes.c_void_p(-1).value:
        raise WinError(get_last_error())
    stack.callback(close, handle)
    info = AttributeTagInfo()
    if not inspect(handle, 9, ctypes.byref(info), ctypes.sizeof(info)):
        raise WinError(get_last_error())
    # Query the pinned handle, never a path that could have changed before open.
    if not info.FileAttributes & 0x10 or info.FileAttributes & 0x400:
        raise RuntimeError("Unsafe layer export directory (not a directory or reparse point).")


def _windows_export_directory(stack, root, task_id):
    # Pin every canonical ancestor before using path-based Windows file creation.
    # Parent handles stay live until every exported file has been closed.
    for parent in (*reversed(root.parents), root):
        _pin_windows_directory(stack, parent)
    current = root
    for index, name in enumerate(("kie", "nano_banana_3", task_id)):
        current = current / name
        try:
            current.mkdir(mode=0o700)
        except FileExistsError:
            if index == 2:
                raise RuntimeError("Task export directory already exists; refusing to overwrite it.")
        _pin_windows_directory(stack, current)

    def create(name):
        return (current / name).open("xb")
    return current, create


def _export_directory(stack, output_dir, task_id):
    """Create a fresh task directory, refusing symlinks and existing task exports.

    POSIX traversal/writes use directory descriptors. Windows pins every parent
    without write/delete sharing before exclusively creating any exported file.
    """
    root = Path(output_dir).resolve(strict=True)
    directory = root / "kie" / "nano_banana_3" / task_id
    anchored = os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW")
    if anchored and sys.platform != "win32":
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(root, flags)
        stack.callback(os.close, descriptor)
        for index, name in enumerate(("kie", "nano_banana_3", task_id)):
            try:
                os.mkdir(name, mode=0o700, dir_fd=descriptor)
            except FileExistsError:
                if index == 2:
                    raise RuntimeError("Task export directory already exists; refusing to overwrite it.")
            descriptor = os.open(name, flags, dir_fd=descriptor)
            stack.callback(os.close, descriptor)

        def create(name):
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=descriptor)
            return os.fdopen(fd, "wb")
    elif os.name == "nt":
        return _windows_export_directory(stack, root, task_id)
    else:
        raise RuntimeError("This platform cannot safely anchor layer originals exports.")
    return directory, create


def collect_layer_results(urls, *, download, task_id, output_dir, save_originals=True, requested=None):
    """Retain every download, fail on ambiguous order; never infer/reorder objects."""
    if type(save_originals) is not bool:
        raise RuntimeError("save_originals must be a boolean.")
    if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", task_id):
        raise RuntimeError("Provider returned an unsafe task ID for layer export.")
    if not urls:
        raise RuntimeError("Provider returned no layer URLs.")
    with ExitStack() as stack:
        directory = Path(output_dir)
        def create_export(name):
            raise RuntimeError("Layer originals export is disabled.")
        if save_originals:
            try:
                directory, create_export = _export_directory(stack, output_dir, task_id)
            except (OSError, RuntimeError) as exc:
                raise RuntimeError(f"Layer task {task_id}: cannot safely create originals export: {exc}") from exc
        owned_downloads = []
        records: list[dict[str, Any]] = []
        issues: list[str] = []
        manifest = {"task_id": task_id, "model": "nano-banana-3-layer-decomposition",
                    "requested": requested or {}, "layer_count": len(urls), "outputs": [], "issues": []}
        manifest.update(outputs=records, issues=issues)
        labels = (requested or {}).get("layer_prompts", [])
        expected = len(labels) if labels else (requested or {}).get("num_layers")
        if expected is not None and len(urls) != expected:
            issues.append(f"Requested {expected} layers but provider returned {len(urls)}; label association is ambiguous.")
        manifest_path = directory / "manifest.json" if save_originals else None

        try:
            manifest_file = stack.enter_context(create_export("manifest.json")) if save_originals else None
        except (OSError, RuntimeError) as exc:
            raise RuntimeError(f"Layer task {task_id}: cannot safely create manifest: {exc}") from exc

        def write_manifest():
            if manifest_file is not None:
                manifest_file.seek(0)
                manifest_file.write(json.dumps(manifest, indent=2).encode("utf-8"))
                manifest_file.truncate()
                manifest_file.flush()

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
            # Keep job-owned anonymous descriptors for decoding, independent of exports.
            owned = stack.enter_context(TemporaryFile(mode="w+b"))
            owned.write(data)
            owned.seek(0)
            owned_downloads.append(owned)
            suffix = ".bin"
            record.update(bytes=len(data))
            try:
                metadata = inspect_image(data)
                suffix = ".jpg" if metadata["format"] == "jpeg" else "." + metadata["format"]
                record.update(metadata)
            except Exception:
                issues.append(f"Invalid image at provider index {index}.")
                record["error"] = "invalid image"
            if save_originals:
                filename = f"{index:02d}_{record['role']}{suffix}"
                try:
                    with create_export(filename) as exported:
                        exported.write(data)
                    record["path"] = str(directory / filename)
                except (OSError, RuntimeError) as exc:
                    raise RuntimeError(f"Layer task {task_id}: cannot safely export original: {exc}") from exc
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
        background, _ = _image_bytes_to_tensor_and_mask(owned_downloads[0].read())
        for index, record in enumerate(records[1:]):
            image, mask = _image_bytes_to_tensor_and_mask(owned_downloads[index + 1].read())
            layers[index].copy_(image[0])
            masks[index].copy_(mask[0])
            del image, mask
        return background, layers, masks, len(records), str(manifest_path) if save_originals else "", task_id
