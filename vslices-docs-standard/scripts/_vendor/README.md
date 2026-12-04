# Vendored YAML implementation

This directory includes **ruamel.yaml 0.18.17** (pure Python code), maintained by Anthon van der Neut / Ruamel bvba, distributed under the MIT license in `LICENSE.ruamel.yaml`.

Upstream: https://pypi.org/project/ruamel.yaml/0.18.17/

This copy deliberately excludes optional binary C accelerators and is invoked via `YAML(typ="rt", pure=True)` for round-trip editing. The source modules in `_vendor/ruamel/yaml/` are copied unchanged from the installed Python distribution. Do not modify individual vendored modules without documenting the change and rerunning regression tests.

To update: replace the directory with the Python modules of a verified upstream version, update this file and the license, then test without site-packages (`python -S -m unittest discover -s tests -v`).
