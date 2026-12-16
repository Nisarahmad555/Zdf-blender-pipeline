# Contributing

Thanks for helping improve the Vertical Blender Explainer Pipeline.

## Good first contributions

- Fix or clarify documentation
- Test the template builder in a specific Blender version and report the result
- Add screenshots or a small example scene
- Improve a material, camera, lighting, or compositor preset
- Report a reproducible bug with clear steps

## Before opening an issue

Please include:

- Your Blender version
- Your operating system
- Whether you ran the script in Blender's Scripting workspace or headlessly
- The exact command you used, if applicable
- The full error message or a screenshot
- What you expected to happen

## Pull requests

1. Fork the repository and create a focused branch.
2. Keep each pull request to one clear change.
3. Test script changes in Blender when possible.
4. At minimum, check Python syntax:

   ```bash
   python -m py_compile scripts/build_zdf_master_template.py
   ```

5. Update `README.md` or `CHANGELOG.md` when behaviour or usage changes.
6. Explain what changed, why, and how you tested it.

Please do not include copyrighted models, textures, fonts, music, scripts, or other assets unless you have the right to distribute them under this repository's MIT Licence.

## Style

- Prefer small, readable functions over clever code.
- Guard Blender-version-specific API calls where practical.
- Keep defaults useful for a first-time user.
- Document any new command-line option in the README.
