# Releasing

Steps for a new version. Nothing here is undone easily, since PyPI never lets a version number be reused.

1. Update `version` in `pyproject.toml` and `CITATION.cff`, add a section to `CHANGELOG.md` and check that `pytest` passes.
2. Build and check

   ```bash
   rm -rf dist && python -m build && twine check dist/*
   ```

3. Try it on TestPyPI first

   ```bash
   twine upload --repository testpypi dist/*
   pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ rulekeep
   ```

4. Upload to PyPI with `twine upload dist/*`, then tag the commit and make a GitHub release

   ```bash
   git tag v0.1.0 && git push origin v0.1.0
   gh release create v0.1.0 dist/* --notes-file CHANGELOG.md
   ```

5. Upload the dataset to Hugging Face

   ```bash
   python huggingface/export.py
   hf upload NitinLodha2812/rulekeep huggingface . --repo-type dataset --exclude export.py
   ```
