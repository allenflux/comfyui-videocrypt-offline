import importlib
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from PIL import Image


ALLOWED_KEYS = {
    "format",
    "mime_type",
    "size_bytes",
    "duration_seconds",
    "duration_scope",
    "width",
    "height",
    "video_codec",
    "avg_frame_rate",
    "audio_codec",
    "sample_rate",
    "channels",
}


def load_media_metadata(test_case):
    try:
        return importlib.import_module("media_metadata")
    except ModuleNotFoundError as exc:
        test_case.fail(f"media_metadata module is not implemented: {exc}")


def png_bytes(width=6, height=4):
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (10, 20, 30)).save(buffer, format="PNG")
    return buffer.getvalue()


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg/ffprobe")
class MediaMetadataTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def make_mp4_with_audio(self):
        path = os.path.join(self.tmp.name, "clip.mp4")
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", "testsrc=size=64x48:rate=24:duration=1",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=32000:duration=1",
                "-ac", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-metadata", "title=secret-title", "-metadata", "comment=secret-comment",
                "-shortest", path,
            ],
            check=True,
        )
        return path

    def test_png_bytes_report_image_fields_only(self):
        media_metadata = load_media_metadata(self)
        data = png_bytes(6, 4)

        meta = media_metadata.probe_metadata(data, "image/png")

        self.assertEqual(meta["width"], 6)
        self.assertEqual(meta["height"], 4)
        self.assertEqual(meta["video_codec"], "png")
        self.assertEqual(meta["mime_type"], "image/png")
        self.assertEqual(meta["size_bytes"], len(data))
        self.assertIn("png", meta["format"])
        for key in ("duration_seconds", "duration_scope", "audio_codec", "avg_frame_rate"):
            self.assertNotIn(key, meta)

    def test_mp4_with_audio_reports_video_and_audio_fields(self):
        media_metadata = load_media_metadata(self)
        path = self.make_mp4_with_audio()

        meta = media_metadata.probe_metadata(path, "video/mp4")

        self.assertEqual(meta["format"], "mov,mp4,m4a,3gp,3g2,mj2")
        self.assertEqual(meta["mime_type"], "video/mp4")
        self.assertEqual(meta["size_bytes"], os.path.getsize(path))
        self.assertEqual((meta["width"], meta["height"]), (64, 48))
        self.assertEqual(meta["video_codec"], "h264")
        self.assertEqual(meta["avg_frame_rate"], "24/1")
        self.assertEqual(meta["audio_codec"], "aac")
        self.assertEqual(meta["sample_rate"], 32000)
        self.assertEqual(meta["channels"], 2)
        self.assertEqual(meta["duration_scope"], "file")
        self.assertAlmostEqual(meta["duration_seconds"], 1.0, delta=0.1)

    def test_only_whitelisted_keys_and_no_tags(self):
        media_metadata = load_media_metadata(self)
        path = self.make_mp4_with_audio()

        meta = media_metadata.probe_metadata(path, "video/mp4")

        self.assertLessEqual(set(meta), ALLOWED_KEYS)
        self.assertNotIn("secret", repr(meta))

    def test_unreadable_input_returns_none(self):
        media_metadata = load_media_metadata(self)

        self.assertIsNone(media_metadata.probe_metadata(b"not a media file", "image/png"))

    def test_missing_ffprobe_returns_none(self):
        media_metadata = load_media_metadata(self)

        with mock.patch.object(media_metadata.shutil, "which", return_value=None):
            self.assertIsNone(media_metadata.probe_metadata(png_bytes(), "image/png"))

    def test_probe_exception_returns_none(self):
        media_metadata = load_media_metadata(self)

        with mock.patch.object(
            media_metadata.subprocess, "run",
            side_effect=subprocess.TimeoutExpired("ffprobe", 1),
        ):
            self.assertIsNone(media_metadata.probe_metadata(png_bytes(), "image/png"))


class SequenceMetadataTests(unittest.TestCase):
    def test_fractional_fps_uses_a_rational_frame_rate(self):
        import numpy as np

        media_metadata = load_media_metadata(self)
        frames = [np.zeros((48, 64, 3), dtype=np.uint8)] * 13

        meta = media_metadata.sequence_metadata(frames, 12.5)

        self.assertEqual(meta["avg_frame_rate"], "25/2")
        self.assertEqual(meta["duration_seconds"], 1.04)

    def test_animated_output_uses_source_frames_and_fps(self):
        import numpy as np

        media_metadata = load_media_metadata(self)
        frames = [np.zeros((48, 64, 3), dtype=np.uint8)] * 49

        meta = media_metadata.sequence_metadata(frames, 16)

        self.assertEqual(
            meta,
            {
                "width": 64,
                "height": 48,
                "duration_seconds": 3.0625,
                "duration_scope": "file",
                "avg_frame_rate": "16/1",
            },
        )


if __name__ == "__main__":
    unittest.main()
