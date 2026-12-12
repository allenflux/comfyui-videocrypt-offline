import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import torch
from PIL import Image


@unittest.skipUnless(shutil.which("ffprobe"), "needs ffprobe")
class FrameCountTests(unittest.TestCase):
    """moviepy 以 int(累加 1/fps 得到的时长 × fps) 取帧数，24fps 下 25 帧曾只写出 24 帧。"""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        paths = types.ModuleType("folder_paths")
        for name in ("output", "temp"):
            path = root / name
            path.mkdir()
            setattr(paths, "get_" + name + "_directory", lambda path=path: str(path))
        package = types.ModuleType("crypt_frames_test")
        package.__path__ = [str(Path(__file__).resolve().parents[1])]
        modules = patch.dict(sys.modules, {"folder_paths": paths, package.__name__: package})
        modules.start()
        self.addCleanup(modules.stop)
        spec = importlib.util.spec_from_file_location("crypt_frames_test.video_crypt", Path(package.__path__[0]) / "video_crypt.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.node = module.VideoEncrypt()

    def written_frames(self, path):
        if path.endswith((".gif", ".webp")):
            with Image.open(path) as im:
                return im.n_frames
        out = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                       "-show_entries", "stream=nb_read_frames", "-of", "json", path])
        return int(json.loads(out)["streams"][0]["nb_read_frames"])

    def test_every_input_frame_is_written(self):
        for fps, count in ((24, 25), (24, 50), (30, 31), (25, 29)):
            images = torch.rand(count, 32, 48, 3, generator=torch.Generator().manual_seed(count))
            for fmt in ("video/h264-mp4", "video/h265-mp4", "image/gif", "image/webp"):
                with self.subTest(fps=fps, count=count, fmt=fmt):
                    result = self.node.encrypt_video(images, False, "", fmt, fps, preset="ultrafast")
                    self.assertEqual(self.written_frames(result["result"][0]), count)


if __name__ == "__main__":
    unittest.main()
