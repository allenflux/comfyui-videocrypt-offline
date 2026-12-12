import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import torch


class VideoFpsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        paths = types.ModuleType('folder_paths')
        for name in ('output', 'temp'):
            path = root / name
            path.mkdir()
            setattr(paths, 'get_' + name + '_directory', lambda path=path: str(path))
        package = types.ModuleType('crypt_fps_test')
        package.__path__ = [str(Path(__file__).resolve().parents[1])]
        modules = patch.dict(sys.modules, {'folder_paths': paths, package.__name__: package})
        modules.start()
        self.addCleanup(modules.stop)
        spec = importlib.util.spec_from_file_location('crypt_fps_test.video_crypt', Path(package.__path__[0]) / 'video_crypt.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.node = module.VideoEncrypt()

    def test_fps_schema_accepts_float_and_legacy_integer_links(self):
        fps_type = self.node.INPUT_TYPES()['required']['fps'][0]
        self.assertEqual(str(fps_type), 'FLOAT')
        # The legacy and current ComfyUI validators use inverse __ne__.
        self.assertFalse('FLOAT' != fps_type)
        self.assertFalse('INT' != fps_type)
        self.assertTrue('STRING' != fps_type)

    def test_fractional_fps_real_mp4_with_and_without_audio(self):
        for has_audio in (True, False):
            with self.subTest(has_audio=has_audio):
                audio = {'sample_rate': 48000, 'waveform': torch.sin(torch.arange(49920) * (440 * 2 * torch.pi / 48000))[None, None, :]}
                result = self.node.encrypt_video(torch.ones(13, 48, 80, 3) * .5, False, '', 'video/h264-mp4',
                                                 12.5, audio=audio if has_audio else None, preset='ultrafast')
                data = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', result['result'][0]]))
                video = next(s for s in data['streams'] if s['codec_type'] == 'video')
                self.assertEqual(video['avg_frame_rate'], '25/2')
                self.assertEqual(int(video['nb_frames']), 13)
                self.assertAlmostEqual(float(video['duration']), 1.04, places=3)
                self.assertEqual(any(s['codec_type'] == 'audio' for s in data['streams']), has_audio)

    def test_encrypted_gif_preserves_fractional_fps_metadata(self):
        result = self.node.encrypt_video(
            torch.ones(13, 48, 80, 3) * .5, True, 'regression-test-key',
            'image/gif', 12.5,
        )
        metadata = result['ui']['images'][0]['metadata']
        self.assertEqual(metadata['avg_frame_rate'], '25/2')
        self.assertEqual(metadata['duration_seconds'], 1.04)
        self.assertGreater(Path(result['result'][0]).stat().st_size, 0)


if __name__ == '__main__':
    unittest.main()
