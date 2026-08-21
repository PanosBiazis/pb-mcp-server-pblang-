# PBLang media generation

The PBLang server exposes two deliberately separate media-generation modes.

## Native generation

Native generators execute locally without a model, network request, shell, or
foreign source code:

- `image_generate` creates deterministic procedural PNG images.
- `audio_tone_generate` creates PCM16 oscillator WAV files.
- `audio_sound_effect_generate` creates bounded UI sound effects.
- `music_generate` creates deterministic instrumental PCM16 compositions.
- `video_generate` creates playable YUV4MPEG2 streams.
- `media_generation_capabilities` reports exact limits and distinguishes native
  procedural generation from semantic model inference.

Native image, music, and video prompts seed deterministic visual or musical
parameters. They are not semantically interpreted by a neural model. Responses
set `semantic_prompt_interpretation=false` so clients cannot misrepresent the
result.

Native publication requires a trusted profile plus both
`PB_MEDIA_GENERATE_ENABLE=1` and `PB_MEDIA_WRITE_ENABLE=1`. Outputs are bounded,
validated, project-relative, and atomically published.

## Model handoff

`media_generation_hook_create` creates a credential-free, digest-bound request
for `image-generate`, `image-edit`, `audio-generate`, `music-generate`, or
`video-generate`. It does not call a provider. The caller must set
`confirm_external_content_sharing=true`; image edits additionally require a
validated project PNG and `PB_MEDIA_READ_ENABLE=1`.

An operator or agent can process the request and return a JSON object containing:

```json
{
  "request_digest": "...",
  "mime_type": "image/png",
  "data_base64": "..."
}
```

`media_generation_hook_accept` verifies the request digest, exact response
fields, canonical Base64, MIME policy, byte limit, and artifact structure before
atomic publication. It accepts no API keys, bearer tokens, cookies, provider
identities, or arbitrary metadata. Hook creation and acceptance require
`PB_MEDIA_MODEL_HOOK_ENABLE=1`; acceptance also requires
`PB_MEDIA_WRITE_ENABLE=1`.

Supported hook artifacts are PNG, PCM16 WAV, Y4M, MP4 with an `ftyp` box, and
WebM with an EBML signature. Container signature validation does not constitute
full video bitstream decoding; deployments that require stronger video
assurance should decode the accepted file through a separately sandboxed,
bounded verifier before use.

## Example

```bash
PB_NETWORK_PROFILE=local \
PB_MEDIA_GENERATE_ENABLE=1 \
PB_MEDIA_MODEL_HOOK_ENABLE=1 \
PB_MEDIA_WRITE_ENABLE=1 \
pblang run examples/media_generation/main.sapp --allow-all
```

The example writes only under `.pb-mcp-media-generation-example/`.
