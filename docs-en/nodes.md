# VideoCrypt · Node index

[Back to README](../README.en.md) · [简体中文](../docs-cn/nodes.md)

Nodes are grouped by ComfyUI menu. Select a node for its wiring diagram, parameters and outputs. Use the exact `class_type` in API workflows.

Solid lines indicate required inputs and outputs. Dashed lines indicate optional inputs. Diagrams show up to four ports per group. The tables list every port in order.

<a name="group-1"></a>

### VideoCrypt

| Node | Workflow ID (class_type) | Required / optional | Outputs |
|:---|:---|---:|:---|
| [Video Decrypt (Batch)](ports-01.md#node-1) | `VideoDecryptBatch` | 2 / 0 | `STRING` |
| [Video Decrypt (File)](ports-01.md#node-2) | `VideoDecryptFromFile` | 2 / 0 | `STRING` |
| [Video Decrypt (Path/URL)](ports-01.md#node-3) | `VideoDecryptFromPath` | 2 / 0 | `STRING` |
| [Video Encrypt](ports-01.md#node-4) | `VideoEncrypt` | 5 / 9 | `STRING` |
