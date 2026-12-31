# Contributing to LCEDA AI PCB Studio

Thank you for your interest in improving **LCEDA AI PCB Studio**!

## Ways to Contribute

- **Report a bug or false positive / false negative** in `tools/physics_audit.py`, `tools/eprj3_audit.py`, `tools/gerber_to_pbr.py`, or `tools/build_3d_studio.py`.
- **Add new deterministic physics/DFM checks** (always pair every new check with at least one fault-injection negative control in `tools/verify_cases.py`).
- **Share real open-source EasyEDA Pro (`.eprj3`) test boards** or improve the cross-host Skill in `skills/lceda-ai-pcb-studio/`.

## Local Verification Before Opening a PR

```bash
pip install -r requirements.txt
python tools/check_no_secrets.py
python tools/verify_cases.py --case all
```

All 7 test cases (including 15/15 negative controls) and `check_no_secrets.py` must pass with exit code `0`.

## Engineering Guardrails

1. Keep `tools/` dependency-light (Python stdlib + Pillow/NumPy only; no Node build chain required).
2. Enforce strict tri-state verdicts (`PASS / FAIL / UNMEASURED`) — never report `PASS` when required inputs are absent.
3. Never commit personal paths, API keys, or proprietary third-party board files.
