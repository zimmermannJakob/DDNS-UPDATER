Thank you for your interest in contributing.

# Development Setup

1. Fork and clone the repo.

2. Get `uv`: [https://docs.astral.sh/uv/getting-started/installation/](https://docs.astral.sh/uv/getting-started/installation/)

3. Run 
```bash
uv sync
uv run pre-commit install
```
to install pre-commit hooks. They run before every commit (duh) or on demand:
```bash
uv run pre-commit run --all-files
```

4. Test your changes.

5. Create a PR.

# Copyright

By contributing you assure that you hold Copyright over your contribution.

Your retain the Copyright over your contribution and agree to license them under the GNU GENERAL PUBLIC LICENSE Version 3 or later.
