# Exiles Load Order rules

Community-maintained list of mods for **Conan Exiles Enhanced** and the order they should load in. It is the data behind the Steam Workshop mod [Exiles Load Order & Profiles](https://steamcommunity.com/sharedfiles/filedetails/?id=3862808783).

The mod's **Sort Mods** button groups active mods into categories and keeps add-ons directly behind their originals. Mods that are not in this list stay where they are (category *Uncategorized*). The more mods the list knows, the better the sorting works, so additions and corrections are very welcome.

> **Status:** schema 1. Since mod version 1.11.1 the **Update Mod List** button in the Mods menu downloads `load-order-rules.json` from this repository (the game asks once for permission to connect to `raw.githubusercontent.com`). The list is validated, used right away and kept for the next start. A newer list that ships with the mod wins over a downloaded one. Changes merged here therefore reach players without a Steam update.

## The file

[`load-order-rules.json`](load-order-rules.json) contains:

| Field | Meaning |
| --- | --- |
| `revision` | Whole number, raised by one with every change. |
| `mods[]` | One entry per mod: Workshop `id`, display `name`, `category` (1-6), optional `aliases` and `after`. |
| `rules.first` | Mod that is placed first (Exiles Load Order & Profiles itself). |
| `rules.last` | Mod that must be the very last one (Tot! Enhanced Custom). |
| `rules.tail_block` | The Tot! block at the end of the list (Sudo first, Chat and Admin in their current order, followers such as Roleplay Redux directly after Admin, Custom last). Mods listed after Custom in `tail_block.last` (for example body mods such as Grims Wonderbody, which Tot! Body would otherwise overwrite) come after the whole Tot! block, at the very end. |

### Categories

| # | Category | Typical mods |
| ---: | --- | --- |
| 1 | Framework & Tools | Mod managers and libraries that other mods rely on |
| 2 | Appearance | Clothing, hair, faces, armor looks |
| 3 | Building | Decorations, building pieces, building tools |
| 4 | Gameplay | Mechanics, thralls, items, maps |
| 5 | Interface | HUD, minimap, inventory and menu changes |
| 6 | Admin | Server and admin tools, loaded last |

Display order in the game: 1, 2, 3, 4, 5, Uncategorized, 6.

### `aliases` and `after`

- `aliases`: lowercase `.pak` file names without extension. They let the mod recognise a **locally installed** copy that has no Workshop ID in its path. Example: `ironlight-core` for `Ironlight-Core.pak`.
- `after`: the Workshop ID of the mod this one must load **directly after**. Use it for add-ons such as translations. Both mods need the same category.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: edit `load-order-rules.json`, run `python scripts/validate.py --fix`, raise `revision`, open a pull request. A GitHub Action checks every pull request.

## License

MIT, see [LICENSE](LICENSE).
