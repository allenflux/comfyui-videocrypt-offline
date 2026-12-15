# VideoCrypt · Node reference

[Node index](nodes.md)

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Video Decrypt (Batch)](#node-1) | `VideoDecryptBatch` | 2 / 0 | `STRING` |
| [Video Decrypt (File)](#node-2) | `VideoDecryptFromFile` | 2 / 0 | `STRING` |
| [Video Decrypt (Path/URL)](#node-3) | `VideoDecryptFromPath` | 2 / 0 | `STRING` |
| [Video Encrypt](#node-4) | `VideoEncrypt` | 5 / 9 | `STRING` |

<a name="node-1"></a>

### Video Decrypt (Batch)

Workflow ID `VideoDecryptBatch` · Menu `VideoCrypt`

![Video Decrypt (Batch) · wiring diagram](../docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `directory` | `STRING` | Text |
| Required | `key` | `STRING` | Text |
| Output 1 | `decrypted_video_paths` | `STRING` | Text |

<a name="node-2"></a>

### Video Decrypt (File)

Workflow ID `VideoDecryptFromFile` · Menu `VideoCrypt`

![Video Decrypt (File) · wiring diagram](../docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `encrypted_file` | `COMBO` | Dropdown |
| Required | `key` | `STRING` | Text |
| Output 1 | `video_path` | `STRING` | Text |

<a name="node-3"></a>

### Video Decrypt (Path/URL)

Workflow ID `VideoDecryptFromPath` · Menu `VideoCrypt`

![Video Decrypt (Path/URL) · wiring diagram](../docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `url_or_path` | `STRING` | Text |
| Required | `key` | `STRING` | Text |
| Output 1 | `video_path` | `STRING` | Text |

<a name="node-4"></a>

### Video Encrypt

Workflow ID `VideoEncrypt` · Menu `VideoCrypt`

![Video Encrypt · wiring diagram](../docs-cn/art/node-004.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `images` | `IMAGE` | Image batch |
| Required | `encrypt` | `BOOLEAN` | Boolean |
| Required | `key` | `STRING` | Text |
| Required | `format` | `COMBO` | Dropdown |
| Required | `fps` | `FLOAT` | 0.01 to 1000 |
| Optional | `algorithm` | `COMBO` | Dropdown |
| Optional | `filename_prefix` | `STRING` | Text |
| Optional | `subfolder` | `STRING` | Text |
| Optional | `image_subfolder` | `STRING` | Text |
| Optional | `pix_fmt` | `COMBO` | Dropdown |
| Optional | `crf` | `INT` | 0 to 51 |
| Optional | `preset` | `COMBO` | Dropdown |
| Optional | `metadata_enabled` | `BOOLEAN` | Boolean |
| Optional | `audio` | `AUDIO` | Audio |
| Output 1 | `encrypted_file_path` | `STRING` | Text |

This node can serve as a workflow output.

[Node index](nodes.md)
