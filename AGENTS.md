# AGENTS.md — igAI

This repo holds the motion plug-ins and agent skills installed from
`jawad1020bhn/content-plug` (`plug-ins/` @ `main`, 2026-12-24) plus its checked-in
`.agents/skills/`. The upstream repo's `clip-desk/`, `tools/`, `docs/`, and root
`setup.sh` were **not** copied — only `plug-ins/`, `.agents/`, and `skills-lock.json`.

## Layout

- `plug-ins/hyperframes/` — git submodule (`heygen-com/hyperframes` @ `15fdd42…`).
  Entry point after install: `skills/hyperframes/SKILL.md`.
- `plug-ins/motionmaxxing/` — git submodule (`Tejashmakwana/motionmaxxing` @ `8c8ec0f…`).
  Entry point: `SKILL.md`.
- `plug-ins/lemo-opuscar/` — git submodule (`lemomo-ai/lemo-opuscar` @ `439b98a…`).
  Entry point after install: `AGENTS.md`.
- `plug-ins/motionsmith-extract/` — tracked MotionSmith bundle (Framewright engine,
  guides, effects, styles). Entry point: `engine/SKILL.md`. License notices must stay
  intact; do not distribute beyond authorized access.
- `plug-ins/toolkit/` — tracked npm manifest/lockfile for the shared local runtime
  (HyperFrames CLI 0.10.10, Playwright, `@sparticuz/chromium`). `node_modules/` is local/ignored.
- `.agents/skills/` — checked-in skills: `blue-grid`, `claude-reel-maker`, `glow-world`,
  `red-relief`, `remotion-best-practices`. Locked in `skills-lock.json`.
- `plug-ins/README.md` — upstream install guide, verbatim from content-plug. Read it first.

## Install / verify

```sh
bash plug-ins/install.sh            # git submodule update --init --depth 1 (all three trees)
bash plug-ins/install.sh --runtime  # + npm ci in plug-ins/toolkit + Lemo core setup
git submodule status                # leading '-' = not checked out yet; ' ' = at pin
plug-ins/toolkit/node_modules/.bin/hyperframes --version   # expect 0.10.10 (after --runtime)
```

Prerequisites: Node.js 22.19+, Python 3.11+, FFmpeg/FFprobe for renders. Full submodule
checkout is ~480 MiB, so trees may legitimately be absent until `install.sh` runs —
say "not installed" rather than claiming a tool was used. Report blockers honestly.

## Rules carried over from upstream

- Keep submodule pins as recorded; do not fetch floating/latest CLIs or run upstream
  installers that bypass `plug-ins/install.sh`.
- Use local rendering, pinned binaries, and bundled assets by default; no telemetry,
  cloud renders, or paid providers without explicit authorization.
- Read the matching `SKILL.md` before using a tool (MotionSmith engine, MotionMaxxing,
  HyperFrames, Lemo, or a `.agents/skills/*/SKILL.md`).
- To bump a skill: update `.agents/skills/<name>/` and `skills-lock.json` together.
  To bump a plug-in: move the submodule gitlink deliberately and commit it.
