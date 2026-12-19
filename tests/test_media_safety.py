"""Synthetic, dependency-free media boundary regressions; no network/runtime imports."""
import ast
import os
from io import BytesIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from kie_api import audio, nanobanana3_media as layers

ROOT = Path(__file__).resolve().parents[1]


def load_functions(filename, **namespace):
    tree = ast.parse((ROOT / 'kie_api' / filename).read_text())
    tree.body = [node for node in tree.body if not isinstance(node, (ast.Import, ast.ImportFrom))]
    tree.body.insert(0, ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0))
    exec(compile(ast.fix_missing_locations(tree), filename, 'exec'), namespace)
    return SimpleNamespace(**namespace)


def video_module():
    from tempfile import TemporaryDirectory
    return load_functions('video.py', BytesIO=BytesIO, Path=Path, TemporaryDirectory=TemporaryDirectory)


class MediaBoundaryTests(unittest.TestCase):
    def test_path_shaped_inputs_never_read_local_fixture(self):
        with TemporaryDirectory() as directory:
            secret = Path(directory) / 'synthetic-secret'
            secret.write_bytes(b'not media')
            inputs = [str(secret), {'path': str(secret)}, {'filename': str(secret)},
                      {'file': str(secret)}, SimpleNamespace(path=str(secret)), secret]
            for coerce in (audio._coerce_audio_to_wav_bytes, video_module()._coerce_video_to_mp4_bytes):
                for value in inputs:
                    with self.subTest(value=value, coerce=coerce), self.assertRaises(RuntimeError):
                        coerce(value)

    def test_bytes_and_waveform_with_incidental_path(self):
        for coerce in (audio._coerce_audio_to_wav_bytes, video_module()._coerce_video_to_mp4_bytes):
            self.assertEqual(coerce(bytearray(b'media')), (b'media', 'bytes'))
            with self.assertRaises(RuntimeError):
                coerce(b'')
        with patch.object(audio, '_waveform_to_wav_bytes', return_value=b'wav') as encode:
            self.assertEqual(audio._coerce_audio_to_wav_bytes(dict(waveform='samples', sample_rate=44100,
                path='/must/not/be/read')), (b'wav', 'waveform'))
            encode.assert_called_once_with('samples', 44100)

    def test_video_serialization_is_private_and_cleaned_on_success_and_failure(self):
        for method in ('save_to', 'save'):
            for fail in (False, True):
                paths = []
                def save(path):
                    paths.append(Path(path))
                    Path(path).write_bytes(b'video')
                    if fail:
                        raise ValueError('synthetic failure')
                video = SimpleNamespace(**{method: save})
                coerce = video_module()._coerce_video_to_mp4_bytes
                if fail:
                    with self.assertRaises(RuntimeError):
                        coerce(video)
                else:
                    self.assertEqual(coerce(video)[0], b'video')
                self.assertEqual(len(paths), 1)
                self.assertFalse(paths[0].exists())
                self.assertFalse(paths[0].parent.exists())


class CallerBoundaryTests(unittest.TestCase):
    def test_all_raw_media_rejected_before_auth_or_upload(self):
        class Images:
            shape = (1, 400, 400, 3)
            def __getitem__(self, index):
                return self
            def dim(self):
                return 4
        for filename in ('gemini3_pro_llm.py', 'seedance2_video.py', 'kling26motion_i2v.py',
                         'kling3motion_i2v.py', 'kling3_video.py'):
            auth, upload = Mock(return_value='key'), Mock(return_value='https://fixture')
            import json
            import re
            import hashlib
            import time
            module = load_functions(filename, json=json, re=re, hashlib=hashlib, time=time,
                _load_api_key=auth, _upload_image=upload, _upload_audio=upload, _upload_video=upload,
                _coerce_audio_to_wav_bytes=audio._coerce_audio_to_wav_bytes,
                _coerce_video_to_mp4_bytes=video_module()._coerce_video_to_mp4_bytes,
                _validate_image_tensor_batch=lambda value: value, _validate_prompt=Mock(),
                _image_tensor_to_png_bytes=Mock(return_value=b'image'), _log=Mock(), _truncate_url=str)
            image = Images()
            if filename == 'gemini3_pro_llm.py':
                calls = [(module.run_gemini3_pro_chat, dict(prompt='p', images=image, video=b'video', audio={'path': '/synthetic'}))]
            elif filename == 'seedance2_video.py':
                args = dict(model='bytedance/seedance-2-fast', prompt='p', aspect_ratio='16:9', resolution='720p',
                    duration='5', generate_audio=True, return_last_frame=False, web_search=False,
                    first_frame=image, last_frame=None, reference_images=image, reference_video=b'video',
                    reference_audio={'path': '/synthetic'}, log=False)
                calls = [(module.preflight_seedance2_payload, args), (module.run_seedance2_video_payload, args)]
            elif filename == 'kling3_video.py':
                calls = [(module.build_kling3_element, dict(name='item', description='', images=None,
                    video={'filename': '/synthetic'}, log=False))]
            else:
                entry = getattr(module, 'run_' + filename[:-3] + '_video')
                calls = [(entry, dict(prompt='p', images=image, video={'path': '/synthetic'}, log=False))]
            for entry, args in calls:
                auth.reset_mock()
                upload.reset_mock()
                with self.subTest(filename=filename, entry=entry.__name__), self.assertRaises(RuntimeError):
                    entry(**args)
                auth.assert_not_called()
                upload.assert_not_called()

    def test_valid_seedance_preflight_serializes_native_video_once(self):
        auth, upload, saved = Mock(return_value='key'), Mock(return_value='https://fixture'), []
        def save(path):
            saved.append(Path(path))
            Path(path).write_bytes(b'video')
        module = load_functions('seedance2_video.py',
            _load_api_key=auth, _upload_image=upload, _upload_audio=upload, _upload_video=upload,
            _coerce_audio_to_wav_bytes=audio._coerce_audio_to_wav_bytes,
            _coerce_video_to_mp4_bytes=video_module()._coerce_video_to_mp4_bytes,
            _validate_prompt=Mock(), _log=Mock(), _truncate_url=str)
        payload = module.preflight_seedance2_payload(model='bytedance/seedance-2-fast', prompt='p',
            aspect_ratio='16:9', resolution='720p', duration='5', generate_audio=True,
            return_last_frame=False, web_search=False, first_frame=None, last_frame=None,
            reference_images=None, reference_video=SimpleNamespace(save_to=save), reference_audio=b'audio', log=False)
        self.assertEqual(len(saved), 1)
        self.assertFalse(saved[0].exists())
        self.assertEqual(payload['input']['reference_video_urls'], ['https://fixture'])
        self.assertEqual([call.args[1] for call in upload.call_args_list], [b'video', b'audio'])


class WindowsDirectoryPinTests(unittest.TestCase):
    def kernel(self, *, attributes=0x10, open_fails=False, inspect_fails=False):
        import ctypes
        kernel = SimpleNamespace(CreateFileW=Mock(return_value=ctypes.c_void_p(-1).value if open_fails else 123),
            GetFileInformationByHandleEx=Mock(), CloseHandle=Mock(return_value=1))
        def inspect(handle, category, pointer, size):
            pointer._obj.FileAttributes = attributes
            return 0 if inspect_fails else 1
        kernel.GetFileInformationByHandleEx.side_effect = inspect
        return kernel

    def mocked_windows(self, kernel):
        import ctypes
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(patch.object(sys, 'platform', 'win32'))
        stack.enter_context(patch.object(ctypes, 'WinDLL', return_value=kernel, create=True))
        stack.enter_context(patch.object(ctypes, 'get_last_error', return_value=5, create=True))
        stack.enter_context(patch.object(ctypes, 'WinError',
            side_effect=lambda code: OSError(code, 'synthetic'), create=True))
        return stack

    def test_pin_opens_reparse_point_without_write_delete_sharing_and_closes(self):
        from contextlib import ExitStack
        kernel = self.kernel()
        with self.mocked_windows(kernel):
            with ExitStack() as stack:
                layers._pin_windows_directory(stack, Path('synthetic'))
                kernel.CreateFileW.assert_called_once_with('synthetic', 0x81, 0x1, None, 3,
                    0x02200000, None)
                kernel.CloseHandle.assert_not_called()
            kernel.CloseHandle.assert_called_once_with(123)

    def test_reparse_non_directory_and_api_failures_fail_closed_with_cleanup(self):
        from contextlib import ExitStack
        for attributes, open_fails, inspect_fails in ((0x410, False, False), (0, False, False),
                                                     (0x10, True, False), (0x10, False, True)):
            kernel = self.kernel(attributes=attributes, open_fails=open_fails, inspect_fails=inspect_fails)
            with self.mocked_windows(kernel):
                with self.subTest(attributes=attributes, open_fails=open_fails, inspect_fails=inspect_fails), \
                     self.assertRaises((RuntimeError, OSError)), ExitStack() as stack:
                    layers._pin_windows_directory(stack, Path('synthetic'))
                self.assertEqual(kernel.CloseHandle.call_count, 0 if open_fails else 1)

    def test_all_ancestors_stay_pinned_until_export_files_close(self):
        from contextlib import ExitStack
        pinned = []
        def pin(stack, path):
            pinned.append(path)
            stack.callback(pinned.remove, path)
        with TemporaryDirectory() as directory, patch.object(layers, '_pin_windows_directory', side_effect=pin):
            root = Path(directory).resolve()
            with ExitStack() as stack:
                task, create = layers._windows_export_directory(stack, root, 'job')
                expected = [*reversed(root.parents), root, root / 'kie', root / 'kie/nano_banana_3', task]
                self.assertEqual(pinned, expected)
                with create('fixture.bin') as file:
                    file.write(b'original')
                    self.assertEqual(pinned, expected)
            self.assertEqual(pinned, [])
            self.assertTrue(file.closed)

    @unittest.skipUnless(os.name == 'nt', 'Native Win32 sharing semantics')
    def test_native_windows_pins_block_rename_and_release_after_export(self):
        from contextlib import ExitStack
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            with ExitStack() as stack:
                task, create = layers._windows_export_directory(stack, root, 'job')
                with create('fixture.bin') as file:
                    file.write(b'original')
                for parent in (root, root / 'kie', root / 'kie/nano_banana_3', task):
                    with self.subTest(parent=parent), self.assertRaises(OSError):
                        parent.rename(parent.with_name(parent.name + '_moved'))
            renamed = task.with_name('moved')
            task.rename(renamed)
            self.assertEqual((renamed / 'fixture.bin').read_bytes(), b'original')

    @unittest.skipUnless(os.name == 'nt', 'Native Win32 reparse handling')
    def test_native_windows_reparse_pin_failure_closes_handle(self):
        from contextlib import ExitStack
        with TemporaryDirectory() as directory, TemporaryDirectory() as outside:
            link = Path(directory) / 'link'
            try:
                link.symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                if getattr(exc, 'winerror', None) == 1314:
                    self.skipTest('Windows symlink privilege is unavailable')
                raise
            with self.assertRaises(RuntimeError), ExitStack() as stack:
                layers._pin_windows_directory(stack, link)
            link.unlink()

    def test_pin_failure_releases_previously_pinned_ancestors(self):
        from contextlib import ExitStack
        pinned = []
        def pin(stack, path):
            if path.name == 'nano_banana_3':
                raise RuntimeError('synthetic unsafe parent')
            pinned.append(path)
            stack.callback(pinned.remove, path)
        with TemporaryDirectory() as directory, patch.object(layers, '_pin_windows_directory', side_effect=pin):
            with self.assertRaises(RuntimeError), ExitStack() as stack:
                layers._windows_export_directory(stack, Path(directory).resolve(), 'job')
            self.assertEqual(pinned, [])
            self.assertFalse((Path(directory) / 'kie/nano_banana_3/job').exists())


class LayerBoundaryTests(unittest.TestCase):
    def test_export_rejects_parent_symlinks_and_task_collisions(self):
        for component in ('kie', 'nano_banana_3', 'job'):
            with TemporaryDirectory() as directory, TemporaryDirectory() as outside:
                root = Path(directory)
                target = root
                for name in ('kie', 'nano_banana_3', 'job'):
                    target = target / name
                    if name == component:
                        try:
                            target.symlink_to(outside, target_is_directory=True)
                        except OSError as exc:
                            if os.name == 'nt' and getattr(exc, 'winerror', None) == 1314:
                                break
                            raise
                        break
                    target.mkdir()
                if not target.is_symlink():
                    continue
                with self.assertRaisesRegex(RuntimeError, 'job'):
                    layers.collect_layer_results(['bg', 'fg'], download=lambda _: b'fixture',
                        task_id='job', output_dir=root)
                self.assertEqual(list(Path(outside).iterdir()), [])
        with TemporaryDirectory() as directory:
            task = Path(directory) / 'kie' / 'nano_banana_3' / 'job'
            task.mkdir(parents=True)
            marker = task / 'manifest.json'
            marker.write_text('keep')
            with self.assertRaises(RuntimeError):
                layers.collect_layer_results(['bg', 'fg'], download=lambda _: b'fixture',
                    task_id='job', output_dir=directory)
            self.assertEqual(marker.read_text(), 'keep')

    @unittest.skipIf(os.name == 'nt', 'Windows has directory-handle anchoring')
    def test_unanchored_non_windows_export_fails_closed(self):
        with TemporaryDirectory() as directory, patch.object(layers.os, 'supports_dir_fd', set()):
            from contextlib import ExitStack
            with ExitStack() as stack, self.assertRaisesRegex(RuntimeError, 'safely anchor'):
                layers._export_directory(stack, directory, 'job')
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_exclusive_export_file_creation_and_parent_named_like_task(self):
        for fallback in (False, True):
            with TemporaryDirectory() as directory:
                from contextlib import ExitStack
                with ExitStack() as stack:
                    if fallback:
                        stack.enter_context(patch.object(layers, '_pin_windows_directory'))
                        task, create = layers._windows_export_directory(stack, Path(directory).resolve(), 'kie')
                    else:
                        task, create = layers._export_directory(stack, directory, 'kie')
                    with create('00_background.png') as file:
                        file.write(b'original')
                    with self.assertRaises(FileExistsError):
                        create('00_background.png')
                    self.assertEqual((task / '00_background.png').read_bytes(), b'original')

    def test_decode_uses_private_downloads_even_when_exports_are_replaced(self):
        fake_torch = SimpleNamespace()
        fake_torch.float32 = 'float32'
        class Batch:
            def __getitem__(self, key):
                return self
            def copy_(self, value):
                pass
        fake_torch.empty = Mock(side_effect=lambda *a, **kw: Batch())
        images = SimpleNamespace()
        decode = images._image_bytes_to_tensor_and_mask = Mock(return_value=(Batch(), Batch()))
        metadata = dict(format='png', width=1, height=1, has_alpha=True, transparent=False)
        from tempfile import TemporaryFile
        owned_files = []
        def owned_file(**kwargs):
            file = TemporaryFile(**kwargs)
            owned_files.append(file)
            return file
        with TemporaryDirectory() as directory:
            def download(url):
                if url == 'fg':
                    export = Path(directory) / 'kie' / 'nano_banana_3' / 'job' / '00_background.png'
                    export.unlink()
                    export.write_bytes(b'replaced content')
                return url.encode()
            with patch.dict(sys.modules, {'torch': fake_torch, 'kie_api.images': images}), \
                 patch.object(layers, 'TemporaryFile', side_effect=owned_file), \
                 patch.object(layers, 'inspect_image', side_effect=[metadata, {**metadata, "transparent": True}]):
                result = layers.collect_layer_results(['bg', 'fg'], download=download, task_id='job', output_dir=directory)
            self.assertEqual([call.args[0] for call in decode.call_args_list], [b'bg', b'fg'])
            self.assertEqual(result[3], 2)
            self.assertTrue(all(file.closed for file in owned_files))


if __name__ == '__main__':
    unittest.main()
