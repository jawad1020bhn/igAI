# igAI

Motion plug-ins and agent skills, installed from
[`jawad1020bhn/content-plug`](https://github.com/jawad1020bhn/content-plug/tree/main/plug-ins)
(`main` @ `c0b9aebb68dc7daebb5b19e0412c51029e3ce91c`, installed 2026-12-24).

## Quick install

```sh
bash plug-ins/install.sh            # populate the pinned source trees (git submodules)
bash plug-ins/install.sh --runtime  # also install the shared toolkit + Lemo core runtime
```

Requires Node.js 22.19+, Python 3.11+, and FFmpeg/FFprobe for video work. A plain
`git clone` only records the submodule pins (~480 MiB total when checked out:
HyperFrames ~319 MiB, Lemo Opuscar ~136 MiB, MotionMaxxing ~25 MiB) — run the
installer to materialize them locally. See [`plug-ins/README.md`](plug-ins/README.md)
for full setup notes.

## Plug-ins (`plug-ins/`)

| Folder | What it is | Start here | Versioning |
|---|---|---|---|
| `hyperframes/` | HyperFrames CLI/engine source, skills, registry, examples | `skills/hyperframes/SKILL.md` (after install) | Submodule pinned to `15fdd4225cb30f691b3289c6daf729fe6f20f7c6` |
| `motionmaxxing/` | MotionMaxxing skill, GSAP runtime, references, scripts | `SKILL.md` | Submodule pinned to `8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c` |
| `lemo-opuscar/` | Lemo Opuscar code-film studio (99 styles, render/audio/subtitle tools) | `AGENTS.md` (after install) | Submodule pinned to `439b98af08b04400f8fd8a8dd19cd773c0c96532` |
| `motionsmith-extract/` | Owner-supplied MotionSmith bundle: Framewright engine, guides, effects, styles | `engine/SKILL.md` | Tracked directly; license notices preserved — do not distribute beyond authorized access |
| `toolkit/` | Shared runnable toolkit: HyperFrames CLI 0.10.10, Playwright, headless Chromium | `package.json` | Manifest + lockfile tracked; `node_modules/` is local |

Install helpers: `plug-ins/install.sh` (populates submodules, `--runtime` adds the
toolkit and Lemo core via `plug-ins/lemo-opuscar-setup.sh`) and
`plug-ins/install-motionsmith.py` (extracts a private MotionSmith ZIP into
`motionsmith-extract/`; the bundle is already included here, so this is only
needed to replace/refresh it).

## Skills (`.agents/skills/`)

Checked-in agent skills, locked in [`skills-lock.json`](skills-lock.json):

| Skill | Purpose |
|---|---|
| `blue-grid` | Blueprint-style 3D explainer vertical video (`/blue-grid <topic>`) |
| `claude-reel-maker` | Full Instagram reel from one line: idea, script, voice, Remotion edit, captions, cover, caption |
| `glow-world` | Glowing game-like 3D world vertical video (`/glow-world <topic>`) |
| `red-relief` | History on a dark 3D relief map, one region glowing red (`/red-relief <topic>`) |
| `remotion-best-practices` | Remotion router skill (captions, markup, maps, render, studio, …) |

Plus reference material in `.agents/references/tazm-skills/` (README, license, moves-200).

## Layout

```
plug-ins/     motion plug-ins: 3 pinned submodules + motionsmith-extract/ + toolkit/ (+ installers)
.agents/      checked-in skills (skills/) and references (references/)
skills-lock.json   locked skill sources/commits/hashes
AGENTS.md     agent guide for this repo
```

To refresh/bump a submodule pin, update it deliberately (`git submodule update --remote`)
and commit the new gitlink — don't change pins just to silence a failing install.
