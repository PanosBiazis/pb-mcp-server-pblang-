# Ideas & Future Roadmap — `pb-mcp-server`

> **Honest Scope Separation:** Implemented and locally tested behavior is documented in [`README.md`](../README.md). Items listed below are **future ideas, planned improvements, and unimplemented concepts** preserved transparently so no ideas are lost.

## Future Ideas & Planned Enhancements

1. **Unified Public Repository Alignment**: Completed — the pure-`PBLang` `v1.0.0` Public Edition is now published at `PanosBiazis/pbmcp` (superseding the archived legacy `PanosBiazis/pb-mcp-server`).
2. **Hardware-Verified GPU/SPIR-V Matrix**: Expand Vulkan `SPIR-V 1.5` and OpenCL validation beyond local single-host checks to multi-vendor GPU CI runners.
3. **Interactive Schema & Policy Inspector**: Add a live read-only capability/schema browser for auditing every registered MCP tool's sandbox footprint.
4. **Streaming MCP Transport**: Add full bidirectional JSON-RPC streaming notifications for long-running verification and analysis tools.
