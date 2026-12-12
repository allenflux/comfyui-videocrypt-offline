import importlib.util
from pathlib import Path
import shutil
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import torch


ALLOWED_KEYS = {
    "format", "mime_type", "size_bytes", "duration_seconds", "duration_scope", "width", "height",
    "video_codec", "avg_frame_rate", "audio_codec", "sample_rate", "channels",
}


@unittest.skipUnless(shutil.which("ffprobe"), "needs ffprobe")
class BypassMetadataTests(unittest.TestCase):
    """非加密输出的 gif/webp 动图下游读不到时长帧率（webp 连宽高都读不到），也要带 metadata。"""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        paths = types.ModuleType("folder_paths")
        for name in ("output", "temp"):
            path = root / name
            path.mkdir()
            setattr(paths, "get_" + name + "_directory", lambda path=path: str(path))
        package = types.ModuleType("crypt_bypass_test")
        package.__path__ = [str(Path(__file__).resolve().parents[1])]
        modules = patch.dict(sys.modules, {"folder_paths": paths, package.__name__: package})
        modules.start()
        self.addCleanup(modules.stop)
        spec = importlib.util.spec_from_file_location("crypt_bypass_test.video_crypt", Path(package.__path__[0]) / "video_crypt.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.node = module.VideoEncrypt()

    def bypass(self, fmt, count, fps):
        images = torch.rand(count, 32, 48, 3, generator=torch.Generator().manual_seed(count))
        return self.node.encrypt_video(images, False, "", fmt, fps)

    def test_animated_bypass_outputs_carry_source_based_metadata(self):
        for fmt, codec in (("image/gif", "gif"), ("image/webp", "webp")):
            with self.subTest(fmt=fmt):
                result = self.bypass(fmt, 13, 12.5)
                item = result["ui"]["images"][0]
                meta = item["metadata"]
                self.assertLessEqual(set(meta), ALLOWED_KEYS)
                self.assertEqual(meta["mime_type"], fmt)
                self.assertEqual(meta["video_codec"], codec)
                self.assertEqual(meta["size_bytes"], Path(result["result"][0]).stat().st_size)
                self.assertEqual((meta["width"], meta["height"]), (48, 32))
                self.assertEqual(meta["duration_seconds"], 1.04)
                self.assertEqual(meta["duration_scope"], "file")
                self.assertEqual(meta["avg_frame_rate"], "25/2")

    def test_mp4_bypass_output_is_unchanged(self):
        for fmt in ("video/h264-mp4", "video/h265-mp4"):
            with self.subTest(fmt=fmt):
                result = self.bypass(fmt, 12, 12)
                self.assertNotIn("metadata", result["ui"]["gifs"][0])


if __name__ == "__main__":
    unittest.main()
