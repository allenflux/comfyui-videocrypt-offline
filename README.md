<h1 align="center"><img width="100%" src="docs-cn/art/header.svg" alt="VideoCrypt · 将图像序列编码为视频并加密保存"></h1>

<p align="center"><a href="#catalog"><img src="docs-cn/art/catalog.svg" alt="节点索引" width="144"></a>　<a href="#install"><img src="docs-cn/art/setup.svg" alt="安装指南" width="144"></a></p>

将图像序列编码为视频或动图并加密保存。读取时可按文件、路径或目录批量解密，便于把生成与后续处理分成两个阶段。

## 使用示例

![载入图像序列 → 选择视频格式与帧率 → 加密保存视频 → 按路径解密检查](docs-cn/art/workflow.svg)

<a name="install"></a>

## 安装与定位

接口参考版本 **1.0.5**　·　**4** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

配置好对应的 Registry 后，执行以下命令。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install comfyui-videocrypt-offline@1.0.5 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **Video Decrypt (Batch)**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。实线表示必填输入或输出，虚线表示可选输入。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Video Decrypt (Batch)](docs-cn/ports-01.md#node-1) | `VideoDecryptBatch` | 2 / 0 | `STRING` |
| [Video Decrypt (File)](docs-cn/ports-01.md#node-2) | `VideoDecryptFromFile` | 2 / 0 | `STRING` |
| [Video Decrypt (Path/URL)](docs-cn/ports-01.md#node-3) | `VideoDecryptFromPath` | 2 / 0 | `STRING` |
| [Video Encrypt](docs-cn/ports-01.md#node-4) | `VideoEncrypt` | 5 / 9 | `STRING` |

## 参考资料

[打包说明](PACKAGING.md)　 / 　[原版说明](#original)

<a name="original"></a>

## 原版说明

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
