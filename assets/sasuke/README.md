# Sasuke sprite prototype

This folder is a staging area for the first Sasuke fighter. It is NOT yet a playable MUGEN character.

## Required pipeline
1. Review and manually clean the pixel-art frames (consistent pixel scale, transparent background, no stray pixels).
2. Assign each frame to a named animation and set frame duration.
3. Build a stable character palette and pack frames into an SFF sprite archive.
4. Author AIR actions and collision boxes.
5. Add CNS physics/stats, CMD input commands, and DEF character registration.
6. Test in the Android build before calling Sasuke playable.

## Current status
- Visual concept exists outside the game repository.
- No SFF/AIR/CNS/CMD/DEF character package has been integrated.
- Do not register this prototype as a playable character until all files above exist and a fight test passes.

The generated concept sheet is only a visual draft; it needs manual pixel-art cleanup before release.
