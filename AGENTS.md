# ovos_tts_transformer_NovaSR

An OpenVoiceOS TTS transformer plugin.
It upsamples synthesized speech to 48 kHz with the NovaSR `FastSR` model before playback.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_transformer_NovaSR/__init__.py` | the plugin class `NovaSRTTSTransformer`, all of the logic |
| `ovos_tts_transformer_NovaSR/version.py` | the version, written by the release workflows |
| `setup.py` | package metadata and the `opm.transformer.tts` entry point `ovos-tts-transformer-NovaSR` |
| `requirements.txt` | runtime dependencies, NovaSR from GitHub |
| `docs/` | user documentation, with `docs/check_examples.py` |
| `.github/workflows/` | build check, PR labels and releases |

The repository has no tests and no lint configuration.

## Checks

`.github/workflows/build_tests.yml` builds and installs the package:

```bash
python -m pip install build wheel
python setup.py sdist
python setup.py bdist_wheel
pip install .
```

For a local install, use a virtual environment of this clone:

```bash
uv venv
uv pip install --python .venv/bin/python .
```

The documentation check reads the source as text and needs only Python:

```bash
python3 docs/check_examples.py
```

## Rules

- Do not edit `version.py`. `release_workflow.yml` and `publish_stable.yml` set it.
- `setup.py` reads the `VERSION_*` lines of `version.py` up to the `END_VERSION_BLOCK` comment. Keep them.
- Open pull requests against `dev`. `release_workflow.yml` runs when a pull request to `dev` closes, and makes an alpha release.
- Use conventional commit titles. `conventional-label.yaml` labels each pull request from its title.
- When you change the entry point, a default value or the output path, update `docs/` and run the documentation check.
