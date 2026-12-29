# Asset Editor workflow

The existing [P65 Asset Editor](https://github.com/BerretW/Project65/tree/149fce47e68dd018100cf3f3febfda46728f98de/tools/asset-editor) is the source tool for 8×8 tiles, 16×16 sprites, RGB333 palettes and meta-objects. The SDK does not fork it.

1. Clone Project65 alongside Project65_SDK.
2. Install Pillow and Tkinter for the editor (`python -m pip install -r Project65/tools/requirements.txt`; Tkinter may be a system package).
3. Launch `python Project65/tools/asset-editor/editor.py` from their parent directory.
4. Open a portable `.p65assets.json` project, choose palettes, then export ca65 bytes to `assets.inc65`.

## Bundled workflow example

[beacon.p65assets.json](../examples/assetdemo/beacon.p65assets.json) contains an original small 4bpp sprite with source pixels embedded in the project. Its actual Asset Editor export is [assets.inc65](../examples/assetdemo/assets.inc65). Extract one sprite and its palette into the demo:

```sh
python tools/asset_import.py examples/assetdemo/assets.inc65 S1 examples/assetdemo/asset.inc65
python sdk.py build assetdemo
```

Run `XRUN SD:/ASSET.P65`, then press a serial key to exit. Demo reserves sprite ID 0 and palette 15; it uploads all 16 colors, assigns the palette, uploads 128 sprite bytes, and on exit hides the sprite and restores its palette selection to 0. Palette 15 itself remains modified, so use a separate palette for this example and test from a fresh graphics state.

## Use the prepared Project65 assets

The existing exampledata directory contains an editor project, sprite sheets (asteroids, ships, mines, explosions, bullets, bonuses and more), backgrounds, a tileset, BMP previews and the already generated `assets.inc65`. Open the project in Asset Editor:

[project.p65assets.json](https://github.com/BerretW/Project65/blob/149fce47e68dd018100cf3f3febfda46728f98de/tools/asset-editor/exampledata/project.p65assets.json)

In an SDK checkout with Project65 beside it, use the already prepared S1 sprite:

```sh
python tools/asset_import.py ../Project65/tools/asset-editor/exampledata/assets.inc65 S1 examples/assetdemo/asset.inc65
python sdk.py build assetdemo
```

The importer checks exact 128-byte sprite and 32-byte RGB333 palette lengths; it does not execute or assemble arbitrary export source. Swap S1 for any sprite symbol in the export (without the p65_asset_ prefix). Restore the SDK default with the first command in the bundled example.

For tiles or meta-assets, the official export provides tile IDs, palette numbers, packed tile data and meta-object tables. Use the PicoVGA tile upload API; do not pass 32-byte tiles to the sprite importer. Large exports should live in their own logical bank.

**Asset provenance:** The existing source art stays in the upstream user's repository. Its redistribution terms were not identified; use it for development where authorized and confirm permissions before distributing it or games containing it. The SDK ships the original beacon example and import tooling, not a second copy of the upstream art collection.
