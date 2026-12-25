# Audio processing
<!-- agent-hint
covers: the steps of transform(), the output path, the sample rate limits, errors and the chain order
source: ovos_tts_transformer_NovaSR/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This page says what the plugin does to an audio file, and what that means for your voice.

## Steps

```mermaid
flowchart TD
    A[Audio file from the chain] --> B{"context 'sr' is 48000?"}
    B -- yes --> C[Return the input path]
    B -- no --> D[Keep the first channel, resample to 16 kHz]
    D --> E[NovaSR makes a 48 kHz signal]
    E --> F[Write a 16-bit WAV file]
    F --> G[Return the output path]
```

1. `transform(wav_file, context)` reads `sr` from the message context. When the key is absent, the value is `16000`.
2. When the value is `48000`, the plugin returns the input path and does nothing.
3. `FastSR.load_audio` reads the file with `torchaudio`, keeps the first channel and resamples it to 16 kHz.
4. `FastSR.infer` runs the model, which returns a 48 kHz signal.
5. The plugin writes that signal to the output path and returns that path with the context.

The code of steps 3 and 4 is in the [NovaSR source](https://github.com/ysharma3501/NovaSR/blob/main/NovaSR/__init__.py).
The install takes the `main` branch of NovaSR, so its version is not pinned.

## Fixed values

No configuration key changes these values.

| Value | Setting |
| :--- | :--- |
| Priority | `50` |
| Half precision (`half`) | `False` |
| Input sample rate when the context has no `sr` | `16000` |
| Context `sr` that skips the file | `48000` |
| Output sample rate | `48000` |
| Output sample width in bytes | `2` |

## Output path

The plugin replaces each `.wav` in the input path with `_sr.wav`:

| Input path | Output path |
| :--- | :--- |
| `reply.wav` | `reply_sr.wav` |
| `chime.mp3` | `chime.mp3` |

For a path without `.wav`, the output path is the input path.
The plugin then writes WAV data over the input file.
`ovos-audio` also runs the chain on sounds that a client queues with `ovos.audio.queue`.
Releases before 2.1.0a1, for example 1.2.0, use the topic `mycroft.audio.queue` instead.
These sounds can be MP3 or OGG files.
Keep a copy of your sound files when you enable this plugin.

## Sample rate

The plugin does not read the sample rate of the file.
It skips a file only when the message context has `"sr": 48000`, and `ovos-audio` does not set this key.

- The plugin processes a voice that is already 48 kHz.
- The model gets a 16 kHz signal, so the content of the input above 8 kHz is lost.
- The output replaces that band with content that the model generates.

## Errors

When the model does not load, `ovos-audio` logs the error and runs without the plugin.
When `transform()` raises an error, `ovos-audio` logs it and plays the file that the plugin received.

## Order in the chain

The plugin has priority `50`.

| `ovos-audio` release | Which priority runs first | `order` list |
| :--- | :--- | :--- |
| 2.1.1a2 and later | the lowest | replaces the priorities |
| before 2.1.1a2, for example 1.2.0 | the highest | not read |

An `order` list is a list of plugin names in the `tts_transformers` section.
A plugin that is not in the list does not run:

```json
{
  "tts_transformers": {
    "order": ["ovos-tts-transformer-NovaSR"],
    "ovos-tts-transformer-NovaSR": {}
  }
}
```

---
[← Prev](index.md) · [Home](index.md)
