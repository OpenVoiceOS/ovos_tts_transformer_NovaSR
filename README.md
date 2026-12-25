# OVOS NovaSR TTS Transformer
<!-- agent-hint
covers: what the plugin does, how to install and configure it, and one Python example
source: ovos_tts_transformer_NovaSR/__init__.py, setup.py, requirements.txt
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) TTS transformer plugin makes a 48 kHz copy of synthesized speech before playback.
It uses the [NovaSR](https://github.com/ysharma3501/NovaSR) audio super-resolution model.
It works on the audio file, not on the text.

NovaSR takes a 16 kHz signal as input, and the plugin resamples each file to 16 kHz first.
The model does not see the content of your voice above 8 kHz. It generates the upper band itself.
For an input path without `.wav`, such as an MP3 sound, the plugin writes over the input file.
See [Output path](docs/audio-processing.md#output-path) before you enable it.

## Install

The package is not on PyPI.
Install it from a clone of the repository, in the environment that runs `ovos-audio`.
You need `git`, because `requirements.txt` takes NovaSR from the `main` branch of its GitHub repository.
NovaSR depends on PyTorch, and it reads audio files with `torchaudio` and TorchCodec.
TorchCodec needs the FFmpeg shared libraries, so install FFmpeg on the system too.

```bash
git clone https://github.com/OpenVoiceOS/ovos_tts_transformer_NovaSR
uv pip install ./ovos_tts_transformer_NovaSR
```

## Configuration

Add the plugin name to the `tts_transformers` section of `mycroft.conf`, then restart `ovos-audio`:

```json
{
  "tts_transformers": {
    "ovos-tts-transformer-NovaSR": {}
  }
}
```

The plugin loads the model when `ovos-audio` starts.
The first start downloads the model from the Hugging Face repository `YatharthS/NovaSR`, so it needs internet access.
NovaSR uses a CUDA GPU when PyTorch finds one, and the CPU in other cases.

The plugin reads no keys of its own. `ovos-audio` reads this key in the plugin entry:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `active` | `true` | `false` stops `ovos-audio` from loading the plugin. |

The plugin has priority `50`. [Audio processing](docs/audio-processing.md#order-in-the-chain) says what that means when you use more than one transformer.

## Example

`reply.wav` is a WAV file that you supply.

```python
from ovos_tts_transformer_NovaSR import NovaSRTTSTransformer

transformer = NovaSRTTSTransformer()
path, context = transformer.transform("reply.wav")
print(path)  # reply_sr.wav
```

The package does not declare `ovos-plugin-manager`, which the class imports.
An environment with `ovos-audio` has it. In other environments, install `ovos-plugin-manager` too.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Audio processing](docs/audio-processing.md) | what happens to each file, the output path, the sample rate limits and the chain order |
| [TTS transformers, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-transformers/) | how OVOS runs transformer plugins |

## Related

The [OVOS AudioSR TTS transformer](https://github.com/OpenVoiceOS/ovos-tts-transformer-audiosr) has a `novasr` engine that runs with ONNX Runtime, without PyTorch.
It is not on PyPI.

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for
[OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[Apache-2.0](LICENSE)
