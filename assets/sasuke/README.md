# Sasuke Uchiha asset integration

The 35 source frames have been extracted into a ZIP archive for the repository.

## Required one-time asset upload

Place the supplied archive at:

`assets/sasuke/frames.zip`

The ZIP must contain:

`frames/frame_01.png` through `frames/frame_35.png`

The build script extracts the archive into `assets/sasuke/frames/` and generates a provisional MUGEN character package under `local_chars/sasuke/`.

## Build pipeline

- `tools/sasuke/build_character.py` creates SFF/AIR/DEF/CNS/CMD files.
- `.github/workflows/android-apk.yml` runs the builder before Gradle assembles the Android APK.
- `animation_map.json` records the provisional row-to-action mapping.

## Important limitations

The extracted PNGs are prepared, but they are not yet in the GitHub repository until `frames.zip` is uploaded at the path above. The SFF writer and AIR actions are experimental. The frames do not yet include verified guard/hit/knockdown animations, complete special-move timing, or authored collision boxes. Do not label Sasuke as a fully playable fighter until the generated character loads and has been tested in an actual match on Android.
