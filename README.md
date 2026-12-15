# VideoCrypt

简体中文 · [English](README.en.md)

## 简介

将图像序列编码为视频或动图并加密保存。

**主要功能**

- 加密视频时可一并封装音轨
- 可调节帧率、像素格式和 `crf` 画质参数
- 支持单文件解密和整目录批量解密

<details>
<summary>常用参数的可选值</summary>

- [Video Encrypt](docs-cn/ports-01.md#node-4) · `algorithm`  
  `AES-GCM` · `AES-CBC`
- [Video Encrypt](docs-cn/ports-01.md#node-4) · `preset`  
  `ultrafast` · `superfast` · `veryfast` · `fast` · `medium` · `slow` · `slower` · `veryslow`

</details>

<a name="catalog"></a>

[查看全部 4 个节点及接线图](docs-cn/nodes.md)

## 示例

<details>
<summary>将图像序列加密保存为视频</summary>

相关节点　[Video Encrypt](docs-cn/ports-01.md#node-4) · [Video Decrypt (Path/URL)](docs-cn/ports-01.md#node-3)

![将图像序列加密保存为视频](docs-cn/art/workflow.svg)

![Video Encrypt 接线图](docs-cn/art/node-004.svg)

</details>

## ComfyUI 工作流

在画布上添加 [Video Encrypt](docs-cn/ports-01.md#node-4)。

把图像序列按指定帧率编码并加密保存，后续工作流可按文件路径解密。处理多段素材时，也可以按目录批量读取，逐段核对输出。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-videocrypt-offline@1.0.5 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `Video Encrypt`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

---

[打包说明](PACKAGING.md)

<a name="original"></a>

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-videocrypt-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`comfyui-videocrypt`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`0` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
