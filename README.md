# sortr
Paste a messy list, pick an action, and sortr reorders, deduplicates, trims or shuffles it line by line in place, with undo if you did not mean it.


## Nine actions

The drop-down contains these, and Ctrl+Enter applies whichever is selected:

1. Sort A-Z
2. Sort Z-A
3. Natural sort: numbers inside text are compared as numbers, so `file2` comes before `file10`. Always case-insensitive.
4. Reverse order: flips the list without looking at the content.
5. Shuffle: random order, different each time.
6. Unique (keep first): drops later repeats of a line and keeps the original order of what remains.
7. Trim whitespace: strips spaces and tabs from both ends of every line.
8. Remove empty lines: deletes lines that are blank or only whitespace.
9. Sort by length: shortest first. Lines of equal length keep their order.

One checkbox, **Ignore case**, affects the two alphabetical sorts and the unique filter. It is ticked by default. With it on, `Apple` and `apple` count as duplicates and the first one seen survives.

Four of the actions have function-key buttons under the toolbar for the moments when you chain them: F1 sort, F2 natural sort, F3 unique, F4 trim. A typical clean-up of a pasted list is F4, then F3, then F1.

## Undo

Every action first stores the previous text. Ctrl+Z (or Cmd+Z) steps back, up to fifty actions. This is separate from the usual typing undo, which the text box does not use. Undo only knows about button and key actions, not about edits you typed by hand between them, so edit first and transform second if you can.

## Run it

You need Python 3.8+ and tkinter. Then:

    python3 app.py

For the single-file release, `python3 sortr.pyz`. Nothing else to install.

## Key reference

- Ctrl+Enter: apply the selected action
- F1, F2, F3, F4: sort, natural sort, unique, trim
- Ctrl+Z or Cmd+Z: undo
- Ctrl+Shift+C: copy the whole text box to the clipboard (ordinary Ctrl+C still copies a selection)

## What gets saved

Only your last chosen action and the Ignore case setting, written on close to `~/.config/sortr/settings.json`. On Windows the location is `%APPDATA%\sortr\settings.json`. The text itself is never stored, which makes it safe for lists you would rather not leave lying around.

## Good to know

- A trailing newline at the end of your text is not treated as an extra line. Lines are split on newline characters only.
- Sorting is by code point, so uppercase letters sort before lowercase when Ignore case is off, and accented letters come after Z. It does not use locale-aware collation.
- Natural sort splits each line into runs of digits and non-digits. Negative numbers and decimal points are not specially understood: `-5` and `5` sort together as text then number.
- Shuffle uses Python's standard random generator and is not meant for anything security related, such as a draw that needs to be provably fair.

## FAQ

**Can I sort descending by natural order?**
Do a natural sort, then Reverse order.

**Does unique work on sorted input only?**
No. It handles any order, and uses a set so it stays fast on long lists.

**What about blank lines when sorting?**
Blank lines sort to the top in ascending order. Remove empty lines first if you do not want them.

**Why did the line count not change after Sort?**
It should not. Sorting keeps every line. The status bar prints lines in and lines out so you can confirm that deduplication or removal did what you expected.

## Wish list

Sorting by a column or by a field separator, a numeric sort that understands decimals and negatives, case-sensitive natural sort, reading and writing files directly, and a counts view that lists how often each line appeared.

## Three situations where it earns its keep

**Cleaning an email list.** Paste the addresses, press F4 to strip stray spaces, then F3 to drop repeats. With Ignore case on, `Ann@example.com` and `ann@example.com` collapse into whichever appeared first. Finish with F1 so the list is alphabetical.

**Tidying file names.** Names such as `img1.jpg`, `img2.jpg`, `img10.jpg` come out in a human order with natural sort, where a plain sort would put img10 before img2. Because natural sort lower-cases for comparison, `IMG3` and `img3` sit together.

**Picking a random order.** Paste names, choose Shuffle, press Ctrl+Enter. Use Ctrl+Z to return to the original order and shuffle again for another draw. Every shuffle is stored on the undo stack, so you can walk back through them.

## Under the hood

Each action is a branch in one function, `apply_op`, which takes a list of lines and returns a new list. The window splits the text on newline, calls that function, joins the result and writes it back. Because the function never touches the interface you can import it into your own script for the same behaviour, though the app does not promise a stable programming interface.

The undo stack stores whole text snapshots. That costs memory proportional to the text size times the number of steps, which for lists of a few thousand lines is nothing. The stack is trimmed to its newest fifty entries after each action.

The status line follows each action with the name of the action and the line counts. If the text box is empty the status line says so and nothing is recorded on the undo stack.

## Layout

The window is one toolbar with the action list, an Apply button, Undo, Copy and the Ignore case box, a row of four quick buttons, a large text area with a vertical scroll bar, and the status line at the bottom. Text does not wrap, so a very long line scrolls horizontally with the pointer or the arrow keys. The text area takes focus at startup so you can paste immediately.

## License

MIT, see LICENSE.
