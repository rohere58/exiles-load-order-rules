# Contributing

Thanks for helping! You do not need to write code. You can also [open an issue](../../issues/new/choose) and the maintainer will add the mod.

## Add a mod

1. Find the **Workshop ID** in the mod's Steam URL: `https://steamcommunity.com/sharedfiles/filedetails/?id=`**`1234567890`**.
2. Open `load-order-rules.json` and add an entry to `mods`:

   ```json
   {
     "id": "1234567890",
     "name": "My Example Mod",
     "category": 3,
     "aliases": ["myexamplemod"]
   }
   ```

   - `category` is 1-6, see the table in the [README](README.md#categories). If unsure, pick the closest one and explain in the pull request.
   - `aliases` is optional. Use the lowercase `.pak` file name without `.pak` (the name in `ConanSandbox/Mods/`).
   - For an add-on that must sit directly behind its original (for example a translation), add `"after": "<Workshop ID of the original>"`. Same category as the original.
3. Run `python scripts/validate.py --fix` (sorts and formats the file) and then `python scripts/validate.py`.
4. Raise `revision` by one and set `updated` to today's date.
5. Open a pull request. The template lists what to check.

## Change a category or position

Edit the entry the same way and explain in the pull request why (conflicts, missing dependency, load-order problems you saw in the game).

## What the list can and cannot do

- It decides the **category** of a mod and which mods stay **directly behind** another one. The category order and the special rules for the Tot! block are fixed by the mod.
- Inside one category, mods keep their current relative order.
- Anything that needs new rule types (for example "must load before mod X") is best discussed in an issue first.

## Rules the validator enforces

- Valid JSON, UTF-8, at most 256 KB and 2000 mods, sorted by category and name.
- Workshop IDs are 8-12 digit strings and unique. Aliases are unique across all mods.
- `after` must point to an existing mod in the same category and must not form a cycle.
- Rule entries refer to existing mods; the Tot! block mods are in category 6.
- `revision` is higher than on the target branch when the data changed.

## Review

Every change is reviewed by the maintainer before it is merged. The mod only uses data that passed this validation. Its strict checks ignore everything that does not match the format above.
