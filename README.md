# kbdrill

A tiny command-line tool for practicing typing by retyping code snippets. Great for breaking in a new keyboard (like a Corne split!) or just getting faster at typing code.

## How it works

1. You pick an exercise file (a small code snippet).
2. kbdrill opens it in your editor with the reference code commented out at the top.
3. You type the code from scratch below the marker line.
4. Save and close — kbdrill tells you if you got it right and how long it took.

That's it. No accounts, no browser, no internet. Just you, your editor, and some code.

## Getting started

```
git clone https://github.com/mojbro/kbdrill.git
cd kbdrill
```

Then run a drill:

```
python kbdrill.py exercises/hello.py
```

Or if you want to install it properly (with [uv](https://docs.astral.sh/uv/), pip, or similar):

```
uv pip install -e .
kbdrill exercises/hello.py
```

## Picking your editor

The easiest way is to save your preferred editor once:

```
kbdrill config editor vim
```

That's it — kbdrill will remember. This works with editors that need flags too:

```
kbdrill config editor "vscode --wait"
```

The config is saved in `~/.config/kbdrill/config.toml`. You can check what's set with:

```
kbdrill config
```

You can also pass an editor per-session with `-e`, or kbdrill will fall back to `$EDITOR`, `$VISUAL`, then `vi`.

```
python kbdrill.py -e nano exercises/hello.py
```

**Tip for VS Code users:** use `code --wait` so kbdrill knows when you're done editing.

## Exercises included

The `exercises/` folder has a few snippets to get you started:

| File | Language | What it is |
|------|----------|------------|
| `easy.go` | Go | Tiny hello world |
| `swedish.go` | Go | Swedish characters (åäö) |
| `structs.go` | Go | Structs and methods |
| `hello.py` | Python | Simple function |
| `fibonacci.py` | Python | Loops and lists |
| `fizzbuzz.rs` | Rust | Pattern matching |
| `types.ts` | TypeScript | Interfaces and functions |

Feel free to add your own! Any text file works — kbdrill auto-detects the comment style from the file extension.

## Adding your own exercises

Just drop any code file into `exercises/` (or anywhere, really) and point kbdrill at it:

```
python kbdrill.py my_snippet.rb
```

Supported comment styles are auto-detected for common languages. For anything exotic, pass `-c` to set the comment prefix manually:

```
python kbdrill.py -c ";" my_lisp_thing.scm
```

## Requirements

- Python 3.10+
- `diff` (available on macOS and Linux by default)
- An editor you like

## License

MIT — see [LICENSE](LICENSE).
