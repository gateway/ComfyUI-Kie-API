"""Run on Windows in the ComfyUI Python environment. Provider calls are mocked."""

from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch
from PIL import Image

from kie_api import nanobanana3 as runtime
from kie_api.nanobanana3_media import collect_layer_results, inspect_image
from kie_api.upload import _image_tensor_to_png_bytes


def png(pixels, *, mode="RGBA", size=(3, 1), format="PNG"):
    image = Image.new(mode, size)
    image.putdata(pixels)
    output = BytesIO()
    image.save(output, format=format)
    return output.getvalue()


class NanoBanana3RuntimeTests(unittest.TestCase):
    def test_mask_is_grayscale_with_provider_white_edits_polarity(self):
        data = runtime._prepare_mask(torch.tensor([[[0., .5, 1.]]]), torch.zeros((1, 1, 3, 3)))
        with Image.open(BytesIO(data)) as image:
            self.assertEqual(image.mode, "L")
            self.assertEqual(list(image.getdata()), [0, 128, 255])

    def test_shared_rgb_encoder_preserves_legacy_bytes(self):
        for source in (torch.tensor([[[0., .5, 1.], [-1., 2., .25]]]),
                       torch.tensor([[[0, 128, 255], [14, 25, 34]]], dtype=torch.uint8)):
            old = source.detach().cpu() if source.dtype == torch.uint8 else (source.detach().cpu().clamp(0, 1) * 255).round().to(torch.uint8)
            expected = bytes(old.contiguous().view(-1).tolist())
            with Image.open(BytesIO(_image_tensor_to_png_bytes(source))) as result:
                self.assertEqual(result.mode, "RGB")
                self.assertEqual(result.tobytes(), expected)

    def test_validation_before_auth_for_images_masks_and_controls(self):
        cases = [dict(images=torch.zeros((15, 1, 1, 3))), dict(images=torch.zeros((1, 1, 1, 4))),
                 dict(images=torch.full((1, 1, 1, 3), float("nan"))),
                 dict(images=torch.full((1, 1, 1, 3), 2.)), dict(mask=torch.ones((1, 1, 1))),
                 dict(images=torch.zeros((1, 1, 1, 3)), mask=torch.ones((1, 2, 1))),
                 dict(images=torch.zeros((14, 1, 1, 3)), mask=torch.ones((1, 1, 1))),
                 dict(images=torch.zeros((1, 1, 1, 3)), mask=torch.ones((1, 1, 1)), background="opaque")]
        with patch.object(runtime, "_load_api_key") as auth, patch.object(runtime, "_upload_image") as upload:
            for args in cases:
                with self.subTest(args=args.keys()), self.assertRaises(RuntimeError):
                    runtime.run_nanobanana3_image_job(prompt="Edit", **args)
            auth.assert_not_called()
            upload.assert_not_called()

    def test_alpha_and_canvas_positions_preserved_with_both_background_formats(self):
        foreground = png([(255, 0, 0, 0), (0, 255, 0, 128), (0, 0, 255, 255)])
        for background in (png([(250, 250, 250, 255)] * 3),
                           png([(250, 250, 250)] * 3, mode="RGB", format="JPEG")):
            with self.subTest(format=inspect_image(background)["format"]), TemporaryDirectory() as directory:
                result = collect_layer_results(["https://bg", "https://fg"],
                    download=lambda url, background=background: background if url.endswith("bg") else foreground,
                    task_id="test", output_dir=directory)
                self.assertEqual(result[0].shape, (1, 1, 3, 3))
                torch.testing.assert_close(result[1][0, 0], torch.eye(3))
                torch.testing.assert_close(result[2], torch.tensor([[[1., 1. - 128 / 255, 0.]]]))
                manifest = json.loads(Path(result[4]).read_text())
                self.assertEqual(Path(manifest["outputs"][1]["path"]).read_bytes(), foreground)

    def test_generation_retrieves_alpha_and_task_id(self):
        data = png([(255, 0, 0, 0), (0, 255, 0, 128), (0, 0, 255, 255)])
        with patch.object(runtime, "_load_api_key", return_value="test"), \
             patch.object(runtime, "_completed_task", return_value=("task-id", ["https://image"])) as completed, \
             patch.object(runtime, "_download_result", return_value=data):
            image, mask, task_id = runtime.run_nanobanana3_image_job(prompt="A cutout", background="transparent", log=False)
        self.assertEqual(task_id, "task-id")
        torch.testing.assert_close(mask, torch.tensor([[[1., 1. - 128 / 255, 0.]]]))
        self.assertEqual(image.shape, (1, 1, 3, 3))
        self.assertEqual(completed.call_args.args[1]["input"]["image_input"], [])


if __name__ == "__main__":
    unittest.main()
