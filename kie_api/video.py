# kie_api/video.py

from io import BytesIO
from pathlib import Path

from tempfile import TemporaryDirectory
from comfy_api.latest import InputImpl

from .http import requests


def _download_video(url: str) -> bytes:
    """Download video bytes from a result URL."""
    try:
        response = requests.get(url, timeout=180)
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to download result video: {exc}") from exc

    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to download result video (status code {response.status_code})."
        )

    return response.content


def _coerce_video_to_mp4_bytes(video) -> tuple[bytes, str]:
    """Coerce ComfyUI VIDEO input into MP4 bytes for upload."""
    if isinstance(video, (bytes, bytearray)):
        if not video:
            raise RuntimeError("video bytes must be non-empty.")
        return bytes(video), "bytes"

    # Serialize only native-style VIDEO objects, never resolve caller-supplied paths.
    if not isinstance(video, (str, dict, Path)):
        for method in ("save_to", "save"):
            save = getattr(video, method, None)
            if callable(save):
                try:
                    with TemporaryDirectory(prefix="kie_video_") as directory:
                        path = Path(directory) / "video.mp4"
                        save(str(path))
                        if path.is_symlink() or not path.is_file():
                            raise RuntimeError("VIDEO serializer must produce a regular file.")
                        data = path.read_bytes()
                        if not data:
                            raise RuntimeError("VIDEO serializer produced an empty file.")
                        return data, method
                except Exception as exc:
                    raise RuntimeError(f"Failed to serialize Comfy VIDEO input: {exc}") from exc

    raise RuntimeError("video input must be non-empty bytes or a Comfy VIDEO object; local paths are not accepted.")


def _video_bytes_to_comfy_video(video_bytes: bytes):
    """
    Convert MP4 bytes into a ComfyUI VIDEO object that the official SaveVideo node accepts.
    """
    buf = BytesIO(video_bytes)
    buf.seek(0)
    return InputImpl.VideoFromFile(buf)
