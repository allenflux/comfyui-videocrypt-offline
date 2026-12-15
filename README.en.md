# VideoCrypt

[简体中文](README.md) · English

## About

Encode an image sequence as a video or animation and save it with encryption. Decrypt a single file or process a directory in batches.

**Features**

- Encrypted video output with an optional audio track
- Configurable frame rate, pixel format and `crf` quality setting
- Decryption of individual files or entire folders

<details>
<summary>Supported options for common parameters</summary>

- [Video Encrypt](docs-en/ports-01.md#node-4) · `algorithm`  
  `AES-GCM` · `AES-CBC`
- [Video Encrypt](docs-en/ports-01.md#node-4) · `preset`  
  `ultrafast` · `superfast` · `veryfast` · `fast` · `medium` · `slow` · `slower` · `veryslow`

</details>

<a name="catalog"></a>

[Browse all 4 nodes and wiring diagrams](docs-en/nodes.md)

## Examples

<details>
<summary>Encode and encrypt an image sequence</summary>

Nodes · [Video Encrypt](docs-en/ports-01.md#node-4) · [Video Decrypt (Path/URL)](docs-en/ports-01.md#node-3)

![Encode and encrypt an image sequence (Chinese diagram)](docs-cn/art/workflow.svg)

![Video Encrypt wiring diagram](docs-cn/art/node-004.svg)

</details>

## ComfyUI workflow

Start with [Video Encrypt](docs-en/ports-01.md#node-4).

1. Load an image sequence.
2. Choose the format and frame rate.
3. Encrypt and save the video.
4. Decrypt by path and verify playback.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-videocrypt-offline@1.0.5 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `Video Encrypt`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

---

[Packaging](PACKAGING.md) · [Original documentation](README.md#original)
