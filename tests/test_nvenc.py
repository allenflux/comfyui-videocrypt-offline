"""Unit tests for VideoEncrypt NVENC encoder selection, preload, pix_fmt mapping, and fallback."""
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("videocrypt_nvenc_test", ROOT / "nvenc_encoder.py")
enc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(enc)


class VideoCryptNvencTests(unittest.TestCase):
    def setUp(self):
        enc._NVENC_PROBE_CACHE.clear()

    def test_preload_library_default_and_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "libnvenc_gpu_filter.so"
            lib.write_bytes(b"stub")

            with patch.dict(os.environ, {}, clear=True), \
                 patch.object(enc, "DEFAULT_PRELOAD_LIBRARY", str(lib)):
                self.assertEqual(enc.nvenc_preload_library(), str(lib))
                self.assertEqual(enc.nvenc_ffmpeg_environment()["LD_PRELOAD"], str(lib))

            with patch.dict(os.environ, {enc.PRELOAD_ENV: ""}, clear=True), \
                 patch.object(enc, "DEFAULT_PRELOAD_LIBRARY", str(lib)):
                self.assertIsNone(enc.nvenc_preload_library())

            with patch.dict(os.environ, {enc.PRELOAD_ENV: str(lib), "LD_PRELOAD": "/a.so"}, clear=True):
                self.assertEqual(enc.nvenc_ffmpeg_environment()["LD_PRELOAD"], f"{lib}:/a.so")

    def test_pix_fmt_mapping_and_limits(self):
        self.assertEqual(enc.resolve_nvenc_pix_fmt("video/h264-mp4", "auto"), "yuv420p")
        self.assertEqual(enc.resolve_nvenc_pix_fmt("video/h264-mp4", "yuv420p"), "yuv420p")
        self.assertIsNone(enc.resolve_nvenc_pix_fmt("video/h264-mp4", "yuv420p10le"))

        self.assertEqual(enc.resolve_nvenc_pix_fmt("video/h265-mp4", "auto"), "yuv420p")
        self.assertEqual(enc.resolve_nvenc_pix_fmt("video/h265-mp4", "yuv420p"), "yuv420p")
        self.assertEqual(enc.resolve_nvenc_pix_fmt("video/h265-mp4", "yuv420p10le"), "p010le")

        with patch.object(enc, "probe_nvenc_encoder", return_value=(True, "")) as probe:
            ok, _ = enc.can_use_nvenc("ffmpeg", "video/h264-mp4", 80, 48, "yuv420p")
            self.assertFalse(ok)
            probe.assert_not_called()

            ok, _ = enc.can_use_nvenc("ffmpeg", "video/h264-mp4", 4098, 2160, "yuv420p")
            self.assertFalse(ok)
            probe.assert_not_called()

            ok, _ = enc.can_use_nvenc("ffmpeg", "video/h265-mp4", 1280, 720, "yuv420p10le")
            self.assertTrue(ok)
            probe.assert_called_once()

    def test_build_nvenc_commands_for_h264_and_h265_10bit(self):
        cmd_h265 = enc.build_encode_command(
            "/usr/bin/ffmpeg", "/tmp/out.mp4", "video/h265-mp4", 768, 432, 16.0,
            "yuv420p10le", 22, "medium", metadata_enabled=True, use_nvenc=True,
        )
        self.assertIn("hevc_nvenc", cmd_h265)
        self.assertEqual(cmd_h265[cmd_h265.index("-pix_fmt", 8) + 1], "p010le")
        self.assertEqual(cmd_h265[cmd_h265.index("-preset") + 1], "p4")
        self.assertEqual(cmd_h265[cmd_h265.index("-cq") + 1], "22")
        self.assertEqual(cmd_h265[cmd_h265.index("-threads") + 1], "4")
        self.assertIn("-tag:v", cmd_h265)
        self.assertIn("hvc1", cmd_h265)
        self.assertNotIn("-map_metadata", cmd_h265)

        cmd_h264 = enc.build_encode_command(
            "/usr/bin/ffmpeg", "/tmp/out.mp4", "video/h264-mp4", 1280, 720, 12.5,
            "auto", 0, "veryfast", metadata_enabled=False, use_nvenc=True,
        )
        self.assertIn("h264_nvenc", cmd_h264)
        self.assertEqual(cmd_h264[cmd_h264.index("-cq") + 1], "1")
        self.assertEqual(cmd_h264[cmd_h264.index("-preset") + 1], "p2")
        self.assertIn("25/2", cmd_h264)
        self.assertIn("-map_metadata", cmd_h264)
        self.assertNotIn("-tag:v", cmd_h264)

    def test_runtime_nvenc_failure_falls_back_to_cpu(self):
        frames = [np.zeros((256, 256, 3), dtype=np.uint8) for _ in range(3)]
        calls = []

        def fake_pipe(args, frames_u8, env):
            calls.append((args, env))
            if "hevc_nvenc" in args:
                raise RuntimeError("out of memory")

        with patch.object(enc, "ffmpeg_binary", return_value="/usr/bin/ffmpeg"), \
             patch.object(enc, "can_use_nvenc", return_value=(True, "")), \
             patch.object(enc, "_run_pipe_encode", side_effect=fake_pipe):
            used = enc.encode_mp4_frames(frames, "/tmp/out.mp4", "video/h265-mp4", 16.0, pix_fmt="yuv420p10le")
        self.assertEqual(used, "libx265")
        self.assertEqual(len(calls), 2)
        self.assertIn("hevc_nvenc", calls[0][0])
        self.assertIn("libx265", calls[1][0])
        self.assertIsNone(calls[1][1])

    def test_env_toggle_disables_nvenc(self):
        with patch.dict(os.environ, {enc.NVENC_ENABLE_ENV: "0"}, clear=False), \
             patch.object(enc, "probe_nvenc_encoder") as probe:
            ok, _ = enc.can_use_nvenc("ffmpeg", "video/h265-mp4", 768, 432, "yuv420p")
            self.assertFalse(ok)
            probe.assert_not_called()


if __name__ == "__main__":
    unittest.main()
