"""Dependency-free contracts and orchestration dry runs. No runtime imports/network."""

import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from kie_api import nanobanana3_media as media
from kie_api import nanobanana3_options as options

ROOT = Path(__file__).resolve().parents[1]


def functions(*names, **namespace):
    tree = ast.parse((ROOT / "kie_api/nanobanana3.py").read_text())
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    exec(compile(ast.Module(body=selected, type_ignores=[]), "nb3-dry-run", "exec"), namespace)
    return SimpleNamespace(**namespace)


class OptionsTests(unittest.TestCase):
    def test_text_only_defaults_and_exact_model(self):
        payload = options.build_generation_payload(prompt="A poster")
        self.assertEqual(payload, {"model": "nano-banana-3", "input": dict(prompt="A poster",
            aspect_ratio="auto", resolution="1K", background="auto", output_format="auto", image_input=[])})

    def test_generation_enums_and_jpg_alias(self):
        for ratio in options.ASPECT_RATIO_OPTIONS:
            for resolution in options.RESOLUTION_OPTIONS:
                options.build_generation_payload(prompt="p", aspect_ratio=ratio, resolution=resolution)
        self.assertEqual(options.build_generation_payload(prompt="p", output_format="jpg")["input"]["output_format"], "jpeg")
        options.build_generation_payload(prompt="p", image_count=14, video_url="https://media.test/a.MOV?sig=x")

    def test_invalid_generation_contracts(self):
        for override in (dict(prompt=" "), dict(prompt="a" * 20001), dict(prompt=None),
                         dict(aspect_ratio="bad"), dict(resolution="16K"), dict(background="bad"),
                         dict(image_count=15), dict(image_count=True), dict(output_format="gif"),
                         dict(background="transparent", output_format="jpg"),
                         dict(has_mask=True), dict(has_mask=True, image_count=14),
                         dict(has_mask=True, image_count=1, background="opaque"),
                         dict(has_mask=True, image_count=1, aspect_ratio="1:1"),
                         dict(has_mask=True, image_count=1, video_url="https://youtu.be/abc")):
            args = dict(prompt="p")
            args.update(override)
            with self.subTest(override=override), self.assertRaises(RuntimeError):
                options.build_generation_payload(**args)
        options.build_generation_payload(prompt="p", has_mask=True, image_count=13)

    def test_video_url_shape(self):
        for url in ("", "https://youtube.com/watch?v=x", "https://youtu.be/x", "https://a.test/video.webm?q=signed"):
            self.assertEqual(options.validate_video_url(url), url)
        for url in ("ftp://a.test/a.mp4", "https://youtube.com.evil.test/watch?v=x", "file:///a.mp4",
                    "https://user:pass@host.test/a.mp4", "https://host.test/a.txt", "https://a.test/a b.mp4", None):
            with self.subTest(url=url), self.assertRaises(RuntimeError):
                options.validate_video_url(url)

    def test_layer_default_omits_all_inactive_values(self):
        payload = options.build_layer_payload(layer_mode="bad", num_layers=-1,
            layer_prompts="bad", aspect_ratio="bad", resolution="bad")
        self.assertEqual(payload, {"model": options.LAYER_MODEL_NAME, "input": {}})
        payload = options.build_layer_payload(advanced=True, layer_mode="Automatic", num_layers=-1, layer_prompts=None)
        self.assertEqual(payload["input"], {"aspect_ratio": "auto", "resolution": "1K"})

    def test_layer_modes_and_expected_count(self):
        fixed = options.build_layer_payload(advanced=True, layer_mode=options.LAYER_MODE_OPTIONS[1], num_layers=4, layer_prompts="ignored")
        self.assertEqual(fixed["input"]["num_layers"], 4)
        self.assertNotIn("layer_prompts", fixed["input"])
        described = options.build_layer_payload(advanced=True, layer_mode=options.LAYER_MODE_OPTIONS[2],
            num_layers=-1, layer_prompts=" background \n\n red apple\n table ", resolution="2K")
        self.assertEqual(described["input"]["layer_prompts"], ["background", "red apple", "table"])
        self.assertNotIn("num_layers", described["input"])
        for overrides in (dict(prompt="x" * 2001), dict(advanced="yes"),
                          dict(advanced=True, layer_mode="bad"),
                          dict(advanced=True, layer_mode=options.LAYER_MODE_OPTIONS[1], num_layers=True),
                          dict(advanced=True, layer_mode=options.LAYER_MODE_OPTIONS[1], num_layers=7),
                          dict(advanced=True, layer_mode=options.LAYER_MODE_OPTIONS[2], layer_prompts="a\nb"),
                          dict(advanced=True, layer_mode=options.LAYER_MODE_OPTIONS[2], layer_prompts="a\nb\n" + "c" * 501)):
            with self.subTest(overrides=overrides), self.assertRaises(RuntimeError):
                options.build_layer_payload(**overrides)


class LifecycleTests(unittest.TestCase):
    def test_upload_preflight_encodes_every_source_before_auth(self):
        auth, upload = Mock(), Mock()
        with TemporaryDirectory() as directory:
            ns = functions("_upload_sources", Path=Path, _load_api_key=auth, _upload_image=upload,
                           _encode_png=Mock(side_effect=[b"valid", RuntimeError("over 50 MB")]))
            with self.assertRaisesRegex(RuntimeError, "50 MB"):
                ns._upload_sources(["first", "second"], None, directory)
        auth.assert_not_called()
        upload.assert_not_called()

    def test_ordered_references_and_separate_mask_upload(self):
        upload = Mock(side_effect=["https://first", "https://second", "https://mask"])
        with TemporaryDirectory() as directory:
            ns = functions("_upload_sources", Path=Path, _load_api_key=Mock(return_value="key"),
                           _upload_image=upload, _encode_png=lambda item: item.encode())
            self.assertEqual(ns._upload_sources(["first", "second"], b"mask", directory),
                             ("key", ["https://first", "https://second"], "https://mask"))
        self.assertEqual([call.args[1] for call in upload.call_args_list], [b"first", b"second", b"mask"])

    def test_poll_failure_never_resubmits(self):
        create = Mock(return_value=("task-123", "unused"))
        ns = functions("_completed_task", _create_task=create, _log=Mock(), time=SimpleNamespace(time=lambda: 0),
                       _poll_task_until_complete=Mock(side_effect=RuntimeError("temporary")))
        with self.assertRaisesRegex(RuntimeError, "task-123.*submitted"):
            ns._completed_task("key", {"model": "m"}, False, 10, 2000)
        create.assert_called_once()

    def test_create_failure_is_not_retried(self):
        create = Mock(side_effect=RuntimeError("uncertain response"))
        ns = functions("_completed_task", _create_task=create, _log=Mock(), time=SimpleNamespace(time=lambda: 0))
        with self.assertRaises(RuntimeError):
            ns._completed_task("key", {"model": "m"}, False, 10, 2000)
        create.assert_called_once()

    def test_download_retry_has_no_task_submission(self):
        download = Mock(side_effect=[RuntimeError("network"), RuntimeError("network"), b"png"])
        ns = functions("_download_result", _download_image=download, time=SimpleNamespace(sleep=Mock()))
        self.assertEqual(ns._download_result("https://result"), b"png")
        self.assertEqual(download.call_count, 3)

    def test_paid_layer_export_failures_include_recovery_and_billing_context(self):
        for error in (OSError("disk full"), MemoryError("allocation failed"), RuntimeError("decode failed")):
            for save_originals in (True, False):
                with self.subTest(error=type(error).__name__, save_originals=save_originals), TemporaryDirectory() as directory:
                    completed = Mock(return_value=("paid-task-123", ["https://result"]))
                    ns = functions("run_nanobanana3_layer_job", Path=Path, TemporaryDirectory=TemporaryDirectory,
                        _validate_images=lambda image, **kwargs: image, build_layer_payload=options.build_layer_payload,
                        _log=Mock(), _upload_sources=Mock(return_value=("key", ["https://input"], None)),
                        _completed_task=completed, _download_result=Mock(),
                        collect_layer_results=Mock(side_effect=error))
                    folder_paths = SimpleNamespace(get_output_directory=lambda: directory)
                    with patch.dict("sys.modules", {"folder_paths": folder_paths}), \
                         self.assertRaises(RuntimeError) as caught:
                        ns.run_nanobanana3_layer_job(image="image", save_originals=save_originals)
                    message = str(caught.exception)
                    self.assertIn("paid-task-123 completed", message)
                    self.assertIn("another run may charge again", message)
                    if save_originals:
                        self.assertIn(str(Path(directory) / "kie/nano_banana_3/paid-task-123"), message)
                        self.assertIn("files may be incomplete", message)
                    else:
                        self.assertIn("no persistent originals were saved", message)
                    completed.assert_called_once()


class Buffer:
    def __init__(self, shape):
        self.shape, self.values = shape, {}

    def __getitem__(self, index):
        return SimpleNamespace(copy_=lambda value: self.values.update({index: value}))


class LayerCollectionTests(unittest.TestCase):
    """Mock metadata/tensors to check IO order and retention; real alpha tests are separate."""

    def metadata(self, data):
        if data == b"invalid":
            raise RuntimeError("decode failed")
        return dict(format="jpeg" if data == b"jpeg-bg" else "png", width=3,
                    height=4 if data == b"wrong-size" else 2,
                    has_alpha=data != b"jpeg-bg", transparent=data not in (b"jpeg-bg", b"rgba-bg", b"opaque"))

    def collect(self, directory, files, **kwargs):
        urls = [f"https://signed.test/{index}?secret=x" for index in range(len(files))]
        downloads = Mock(side_effect=[RuntimeError("missing") if file is None else file for file in files])
        fake_torch = SimpleNamespace(float32="float32", empty=Buffer)
        # empty accepts dtype in the real runtime.
        fake_torch.empty = lambda shape, **kw: Buffer(shape)
        fake_images = SimpleNamespace(_image_bytes_to_tensor_and_mask=lambda data: ([data + b"-rgb"], [data + b"-mask"]))
        with patch.object(media, "inspect_image", side_effect=self.metadata), \
             patch.dict("sys.modules", {"torch": fake_torch, "kie_api.images": fake_images}):
            result = media.collect_layer_results(urls, download=downloads, task_id="task123", output_dir=directory, **kwargs)
        self.assertEqual([call.args[0] for call in downloads.call_args_list], urls)
        return result

    def test_order_alpha_pairs_bytes_and_unsigned_manifest(self):
        for background in (b"jpeg-bg", b"rgba-bg"):
            with self.subTest(background=background), TemporaryDirectory() as directory:
                result = self.collect(directory, [background, b"apple", b"table"],
                                      requested={"layer_prompts": ["background", "apple", "table"]})
                self.assertEqual(result[1].shape, (2, 2, 3, 3))
                self.assertEqual(result[1].values, {0: b"apple-rgb", 1: b"table-rgb"})
                self.assertEqual(result[2].values, {0: b"apple-mask", 1: b"table-mask"})
                self.assertEqual(result[3], 3)
                manifest_text = Path(result[4]).read_text()
                manifest = json.loads(manifest_text)
                self.assertNotIn("secret", manifest_text)
                self.assertNotIn("https://", manifest_text)
                self.assertEqual([record["provider_index"] for record in manifest["outputs"]], [0, 1, 2])
                self.assertEqual(manifest["outputs"][1]["requested_label"], "apple")
                self.assertEqual(Path(manifest["outputs"][0]["path"]).read_bytes(), background)

    def test_failed_or_ambiguous_outputs_retained_before_decode(self):
        for files in ([b"jpeg-bg", b"wrong-size"], [b"apple", b"jpeg-bg"], [b"jpeg-bg", b"opaque"],
                      [b"jpeg-bg", None, b"apple"], [b"jpeg-bg", b"invalid"], [b"jpeg-bg"]):
            with self.subTest(files=files), TemporaryDirectory() as directory:
                with self.assertRaisesRegex(RuntimeError, "manifest retained"):
                    self.collect(directory, files)
                manifest = json.loads((Path(directory) / "kie/nano_banana_3/task123/manifest.json").read_text())
                self.assertTrue(manifest["issues"])
                self.assertEqual(len(manifest["outputs"]), len(files))
                for record in manifest["outputs"]:
                    if "path" in record:
                        self.assertTrue(Path(record["path"]).exists())

    def test_disabled_export_has_no_persistent_files_and_empty_path(self):
        with TemporaryDirectory() as directory:
            result = self.collect(directory, [b"jpeg-bg", b"apple"], save_originals=False)
            self.assertEqual(result[4], "")
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_count_mismatch_does_not_attach_wrong_labels(self):
        for requested in ({"num_layers": 3}, {"layer_prompts": ["bg", "apple", "table"]}):
            with self.subTest(requested=requested), TemporaryDirectory() as directory:
                with self.assertRaisesRegex(RuntimeError, "Requested 3 layers"):
                    self.collect(directory, [b"jpeg-bg", b"apple"], requested=requested)
                manifest = json.loads((Path(directory) / "kie/nano_banana_3/task123/manifest.json").read_text())
                self.assertTrue(all("requested_label" not in record for record in manifest["outputs"]))

    def test_task_id_cannot_escape_output_directory(self):
        with self.assertRaisesRegex(RuntimeError, "unsafe"):
            media.collect_layer_results(["a"], download=Mock(), task_id="../escape", output_dir="/unused")


class NodeSchemaTests(unittest.TestCase):
    def test_two_public_node_schemas_and_mappings(self):
        tree = ast.parse((ROOT / "nodes.py").read_text())
        namespace = {"NANOBANANA3_" + name: getattr(options, name) for name in
                     ("ASPECT_RATIO_OPTIONS", "RESOLUTION_OPTIONS", "BACKGROUND_OPTIONS", "OUTPUT_FORMAT_OPTIONS", "LAYER_MODE_OPTIONS")}
        names = {"KIE_NanoBanana3_Image", "KIE_NanoBanana3_LayerDecomposition"}
        found = set()
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name in names:
                found.add(node.name)
                method = next(item for item in node.body if isinstance(item, ast.FunctionDef) and item.name == "INPUT_TYPES")
                method.decorator_list = []
                exec(compile(ast.Module(body=[method], type_ignores=[]), "schema", "exec"), namespace)
                schema = namespace["INPUT_TYPES"](None)
                self.assertEqual(schema["optional"]["resolution"][1]["default"], "1K")
                constants = {item.targets[0].id: ast.literal_eval(item.value) for item in node.body
                             if isinstance(item, ast.Assign) and item.targets[0].id in ("RETURN_NAMES", "RETURN_TYPES")}
                if node.name.endswith("_Image"):
                    self.assertEqual(constants["RETURN_NAMES"], ("image", "mask", "task_id"))
                else:
                    self.assertEqual(constants["RETURN_NAMES"], ("background", "layers", "masks", "layer_count", "manifest_path", "task_id"))
                    self.assertFalse(schema["optional"]["advanced"][1]["default"])
        self.assertEqual(found, names)
        for mapping_name in ("NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"):
            mapping = next(node.value for node in tree.body if isinstance(node, ast.Assign) and
                           isinstance(node.targets[0], ast.Name) and node.targets[0].id == mapping_name)
            self.assertTrue(names.issubset({ast.literal_eval(key) for key in mapping.keys}))


if __name__ == "__main__":
    unittest.main()
