# Motion plug-ins

> Installed into **igAI** from
> [`jawad1020bhn/content-plug`](https://github.com/jawad1020bhn/content-plug/tree/main/plug-ins)
> (`main` @ `c0b9aebb68dc7daebb5b19e0412c51029e3ce91c`, 2026-12-24). Submodule pins, the
> MotionSmith bundle, the toolkit lockfile, and the install scripts are unchanged from upstream;
> only links to upstream-only paths (`tools/`, `subagent.md`, root `setup.sh`) were adjusted for igAI.

These paths contain the **full source trees** when installed, not just install links:

| Folder | Contents | Versioning |
|---|---|---|
| [`hyperframes/`](hyperframes/) | Full CLI/engine source, skills, registry, and examples. Start at `skills/hyperframes/SKILL.md`. | Git submodule pinned to `15fdd4225cb30f691b3289c6daf729fe6f20f7c6` |
| [`motionmaxxing/`](motionmaxxing/) | Full skill, reference library, GSAP runtime, scripts, and examples. Start at `SKILL.md`. | Git submodule pinned to `8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c` |
| [`lemo-opuscar/`](lemo-opuscar/) | Full Lemo Opuscar code-film studio: 99 styles, directing/technique guides, shared render, audio, and subtitle tools. Start at `AGENTS.md`. | Git submodule pinned to `439b98af08b04400f8fd8a8dd19cd773c0c96532` |
| [`motionsmith-extract/`](motionsmith-extract/) | Full owner-supplied MotionSmith bundle: Framewright engine, guides, effects, and styles. Start at `engine/SKILL.md`. | Tracked directly for the owner’s use; the original license and notices are preserved. |
| [`toolkit/`](toolkit/) | Shared runnable HyperFrames CLI (`0.10.10`), Playwright, and Linux headless Chromium dependencies for the repository recipes. | Package manifest and lockfile are tracked; installed dependencies are local. |

## Set up a fresh checkout

A clone made with `git clone --recurse-submodules` includes all three open-source trees. In an existing
Git checkout, run from the repository root:

```sh
bash plug-ins/install.sh            # populate the full pinned source trees
bash plug-ins/install.sh --runtime  # also install the CLI, browser toolkit, and Lemo core
```

Prerequisites (not installed by the script above): Node.js 22.19+ (for the pinned HyperFrames CLI
0.10.10), Python 3.11+, and FFmpeg/FFprobe for video work. The three submodule trees total
~480 MiB checked out (HyperFrames ~319 MiB, Lemo Opuscar ~136 MiB, MotionMaxxing ~25 MiB), so a
plain clone only records the pins — run `install.sh` when you actually need a tree locally.

The three source checkouts are normal Git submodules; developers can browse the files directly without
using the CLI or installing every optional dependency in the upstream monorepos. The shared toolkit
provides the pinned HyperFrames CLI and headless Chromium for local renders, and the MotionMaxxing
browser runtime is read directly from its source checkout. (The upstream Framewright/HyperFrames
recipe launcher scripts that used this toolkit live in content-plug's `tools/renderers/` and are not
included in igAI.)

Lemo Opuscar's core runtime lives inside its own checkout, with `LIB=plug-ins/lemo-opuscar`. The
installer uses the shared toolkit's Chromium through `PLAYWRIGHT_CHROME` because the Playwright browser
CDN is blocked here; Canvas 2D and software-WebGL renders are supported. From the library directory,
the upstream `sh plugin/skills/lemo-opuscar/scripts/setup.sh deps` command recognises the install and
does not fetch a second browser. Optional voice and music tiers are added only when a film needs them:

```sh
cd plug-ins/lemo-opuscar
sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice music
```

The extracted MotionSmith bundle is included in the working tree; no ZIP or separate install is
needed. Keep the bundle and its license notices intact, and do not distribute it beyond authorized
access. Local toolkit dependencies may disappear in a new sandbox; reinstall with `--runtime`.

For agent guidance, see the checked-in `.agents/skills/` in this repo (blue-grid, claude-reel-maker,
glow-world, red-relief, remotion-best-practices — see `skills-lock.json`), the MotionSmith engine
guide at [`motionsmith-extract/engine/SKILL.md`](motionsmith-extract/engine/SKILL.md), and — once
installed — `hyperframes/skills/hyperframes/SKILL.md`, `motionmaxxing/SKILL.md`, and
`lemo-opuscar/AGENTS.md`. The upstream Motion Director playbook (`subagent.md` in content-plug) and
its Remotion/renderer recipes under `tools/` are not included in igAI.
