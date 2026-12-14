# comfyui-videocrypt · 接线图册

[返回节点索引](../README.md#catalog)

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Video Decrypt (Batch)](#node-1) | `VideoDecryptBatch` | 2 / 0 | `STRING` |
| [Video Decrypt (File)](#node-2) | `VideoDecryptFromFile` | 2 / 0 | `STRING` |
| [Video Decrypt (Path/URL)](#node-3) | `VideoDecryptFromPath` | 2 / 0 | `STRING` |
| [Video Encrypt](#node-4) | `VideoEncrypt` | 5 / 9 | `STRING` |

<a name="node-1"></a>

### Video Decrypt (Batch)

工作流标识 `VideoDecryptBatch`　·　菜单 `VideoCrypt`

```mermaid
flowchart LR
    N["Video Decrypt (Batch)"]
    A["directory · STRING<br/>key · STRING"] -->|必填| N
    N -->|输出| Z["decrypted_video_paths · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `directory` | `STRING` | 文本 |
| 必填 | `key` | `STRING` | 文本 |
| 输出 1 | `decrypted_video_paths` | `STRING` | 文本 |

<a name="node-2"></a>

### Video Decrypt (File)

工作流标识 `VideoDecryptFromFile`　·　菜单 `VideoCrypt`

```mermaid
flowchart LR
    N["Video Decrypt (File)"]
    A["encrypted_file · COMBO<br/>key · STRING"] -->|必填| N
    N -->|输出| Z["video_path · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `encrypted_file` | `COMBO` | 下拉选项 |
| 必填 | `key` | `STRING` | 文本 |
| 输出 1 | `video_path` | `STRING` | 文本 |

<a name="node-3"></a>

### Video Decrypt (Path/URL)

工作流标识 `VideoDecryptFromPath`　·　菜单 `VideoCrypt`

```mermaid
flowchart LR
    N["Video Decrypt (Path/URL)"]
    A["url_or_path · STRING<br/>key · STRING"] -->|必填| N
    N -->|输出| Z["video_path · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `url_or_path` | `STRING` | 文本 |
| 必填 | `key` | `STRING` | 文本 |
| 输出 1 | `video_path` | `STRING` | 文本 |

<a name="node-4"></a>

### Video Encrypt

工作流标识 `VideoEncrypt`　·　菜单 `VideoCrypt`

```mermaid
flowchart LR
    N["Video Encrypt"]
    A["images · IMAGE<br/>encrypt · BOOLEAN<br/>key · STRING<br/>format · COMBO<br/>另有 1 项"] -->|必填| N
    B["algorithm · COMBO<br/>filename_prefix · STRING<br/>subfolder · STRING<br/>image_subfolder · STRING<br/>另有 5 项"] -->|可选| N
    N -->|输出| Z["encrypted_file_path · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#fef3c7,stroke:#d97706,color:#78350f
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `images` | `IMAGE` | 图像批次 |
| 必填 | `encrypt` | `BOOLEAN` | 布尔值 |
| 必填 | `key` | `STRING` | 文本 |
| 必填 | `format` | `COMBO` | 下拉选项 |
| 必填 | `fps` | `FLOAT` | 0.01 ～ 1000 |
| 可选 | `algorithm` | `COMBO` | 下拉选项 |
| 可选 | `filename_prefix` | `STRING` | 文本 |
| 可选 | `subfolder` | `STRING` | 文本 |
| 可选 | `image_subfolder` | `STRING` | 文本 |
| 可选 | `pix_fmt` | `COMBO` | 下拉选项 |
| 可选 | `crf` | `INT` | 0 ～ 51 |
| 可选 | `preset` | `COMBO` | 下拉选项 |
| 可选 | `metadata_enabled` | `BOOLEAN` | 布尔值 |
| 可选 | `audio` | `AUDIO` | 音频 |
| 输出 1 | `encrypted_file_path` | `STRING` | 文本 |

可作为工作流执行终点。

[返回节点索引](../README.md#catalog)
