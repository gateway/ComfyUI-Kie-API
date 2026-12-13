"""Shared validation helpers for KIE API modules."""

import torch


def _mask_plane(mask, height, width, name):
    """Validate one ComfyUI MASK and return a CPU float32 plane without changing polarity."""
    if not isinstance(mask, torch.Tensor):
        raise RuntimeError(f"{name} must be a ComfyUI MASK tensor.")
    if mask.ndim == 2:
        mask = mask.unsqueeze(0)
    if tuple(mask.shape) != (1, height, width):
        raise RuntimeError(f"{name} must contain exactly one mask matching the first image ({width}x{height}).")
    if not torch.isfinite(mask).all() or (mask < 0).any() or (mask > 1).any():
        raise RuntimeError(f"{name} must contain finite values between 0 and 1.")
    return mask[0].detach().cpu().float().numpy()


def _validate_prompt(prompt: str, *, max_length: int) -> None:
    """Ensure prompts are present and below the specified maximum length."""
    if not prompt:
        raise RuntimeError("Prompt is required.")
    if len(prompt) > max_length:
        raise RuntimeError(f"Prompt exceeds the maximum length of {max_length} characters.")


def _validate_image_tensor_batch(images: torch.Tensor | None) -> torch.Tensor:
    """Ensure images are a non-empty [B, H, W, 3] tensor batch."""
    if images is None:
        raise RuntimeError("images input is required.")
    if not isinstance(images, torch.Tensor):
        raise RuntimeError("images input must be a tensor batch.")
    if images.dim() != 4 or images.shape[-1] != 3:
        raise RuntimeError("images input must have shape [B, H, W, 3].")
    if images.shape[0] < 1:
        raise RuntimeError("images input batch is empty.")
    return images
