#!/usr/bin/env python3
"""Build the viral reel for inputs/1.mp4 + inputs/1.wav -> outputs/1_viral_reel.mp4.

Video is 17.11s, audio is 45.65s, so the picture is expanded 2.67x with
slow-motion mechanism closeups, reverse/reset segments, punch-in crops and
slow push-ins (each repeat reframed differently), cut on the voice pauses
found by RMS analysis of 1.wav. Sound effects are synthesized (clicks,
whooshes, pops, booms, risers) and mixed under the voice, mastered to -14 LUFS.

Re-run:  .venv/bin/python reels/1/build_reel.py
Needs:   .venv/bin/ffmpeg + ffprobe (see AGENTS.md), DejaVu Sans Bold.
Intermediates go to /tmp/reel1/ (not committed). No transcript is invented:
on-screen text is titles/labels about what is on screen, not captions.
"""
import subprocess, wave, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FF = ROOT / ".venv/bin/ffmpeg"
SRC = ROOT / "inputs/1.mp4"
OUT = ROOT / "outputs/1_viral_reel.mp4"
TMP = Path("/tmp/reel1"); TMP.mkdir(parents=True, exist_ok=True)
SHOTS = TMP / "shots"; SHOTS.mkdir(exist_ok=True)
OVL = TMP / "overlays"; OVL.mkdir(exist_ok=True)
FPS = 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def run(cmd):
    print("+", " ".join(cmd[1:4]), "...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:]); sys.exit(f"FAILED: {cmd[0]} {cmd[1]}")

# --- shot plan: (t0, t1, src0, src1, mode, zoom_from, zoom_to, focus_x, focus_y)
# mode: push | pull | punch (static close crop) ; reverse handled by src0>src1 with reverse filter
SHOTS_PLAN = [
    (0.00, 3.40, 6.8, 9.4, "push", 1.00, 1.22, 0.50, 0.46),   # HOOK gold jaws slo-mo
    (3.40, 6.10, 0.6, 3.0, "pull", 1.38, 1.06, 0.50, 0.50),   # reveal whole pencil
    (6.10, 8.75, 3.0, 5.6, "push", 1.00, 1.30, 0.50, 0.42),   # tip + spring
    (8.75, 13.00, 6.2, 8.8, "punch", 1.48, 1.54, 0.40, 0.46), # jaws, off-center punch, slo-mo
    (13.00, 15.00, 10.0, 11.9, "push", 1.10, 1.32, 0.50, 0.55),  # lead at tip
    (15.00, 17.90, 14.3, 16.9, "push", 1.00, 1.26, 0.50, 0.40),  # top click mechanism
    (17.90, 22.10, 5.9, 3.7, "push", 1.00, 1.22, 0.50, 0.44), # REVERSE spring reset
    (22.10, 25.60, 7.0, 9.8, "push", 1.14, 1.40, 0.56, 0.46), # jaws into loud burst
    (25.60, 28.00, 0.8, 3.0, "punch", 1.42, 1.50, 0.62, 0.50), # full pencil, right punch
    (28.00, 31.60, 10.2, 12.8, "push", 1.00, 1.28, 0.50, 0.50),  # tip/lead
    (31.60, 36.40, 12.4, 15.0, "pull", 1.32, 1.04, 0.50, 0.46),  # jaws release slo-mo pullback
    (36.40, 41.00, 14.6, 17.05, "push", 1.04, 1.30, 0.50, 0.40), # top click slo-mo
    (41.00, 43.50, 4.0, 6.3, "push", 1.00, 1.44, 0.50, 0.44),   # fast push spring->jaws
    (43.50, 45.65, 6.8, 8.6, "push", 1.18, 1.34, 0.50, 0.46),   # hero jaws = loop back to S1
]
TOTAL = 45.65

def render_shots():
    files = []
    for i, (t0, t1, s0, s1, mode, z0, z1, fx, fy) in enumerate(SHOTS_PLAN, 1):
        dur_t, dur_s = t1 - t0, abs(s1 - s0)
        nframes = round(dur_t * FPS)
        rev = ",reverse" if s1 < s0 else ""
        lo = min(s0, s1)
        stretch = dur_t / dur_s  # >1 slo-mo, <1 speed-up; fps= duplicates/drops to fill
        # zoompan expr: z linear in output frame 'on'; x/y anchored at focus (fx,fy of source)
        zexpr = f"{z0}+({z1-z0})*on/({nframes}-1)"
        xexpr = f"max(0,min(iw-iw/zoom,(iw/2-(iw/zoom/2))+({fx}-0.5)*iw))"
        yexpr = f"max(0,min(ih-ih/zoom,(ih/2-(ih/zoom/2))+({fy}-0.5)*ih))"
        vf = (f"trim=start={lo}:duration={dur_s},setpts=PTS-STARTPTS{rev},"
              f"setpts=(PTS-STARTPTS)*{stretch:.6f},fps={FPS},"
              f"scale=2160:3840:flags=lanczos,"
              f"zoompan=z='{zexpr}':x='{xexpr}':y='{yexpr}':d=1:s=1080x1920:fps={FPS},"
              f"setpts=N/({FPS}*TB),trim=end_frame={nframes},fps={FPS}")
        out = SHOTS / f"shot{i:02d}.mp4"; files.append(out)
        if out.exists() and out.stat().st_size > 10000:
            continue  # cached from a previous run (delete /tmp/reel1/shots to force)
        run([str(FF), "-y", "-v", "error", "-i", str(SRC), "-vf", vf,
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
             "-pix_fmt", "yuv420p", "-an", str(out)])
    lst = TMP / "concat.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    run([str(FF), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c", "copy", TMP / "picture.mov"])
    print(f"picture: {nframes} frames/shot ok -> {TMP/'picture.mov'}")

# ---------------- text overlays (PIL PNGs, 1080x1920 transparent) ----------------
def text_img(name, lines, y_top):
    """lines: (text, size, color, spacing_after)"""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = y_top
    for text, size, color, after in lines:
        f = ImageFont.truetype(FONT, size)
        bbox = d.textbbox((0, 0), text, font=f, stroke_width=5)
        while bbox[2] - bbox[0] > 1000 and size > 24:  # auto-fit inside the frame
            size -= 4; f = ImageFont.truetype(FONT, size)
            bbox = d.textbbox((0, 0), text, font=f, stroke_width=5)
        w = bbox[2] - bbox[0]
        d.text(((1080 - w) / 2, y), text, font=f, fill=color, stroke_width=5,
               stroke_fill=(0, 0, 0, 220))
        y += (bbox[3] - bbox[1]) + after
    p = OVL / name; img.save(p); return p

def pill_img(name, text, size=44):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, size)
    bbox = d.textbbox((0, 0), text, font=f)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x0, y0 = 54, 150
    d.rounded_rectangle([x0, y0, x0 + w + 56, y0 + h + 34], radius=26, fill=(0, 0, 0, 165))
    d.text((x0 + 28, y0 + 16), text, font=f, fill=(255, 255, 255, 255))
    p = OVL / name; img.save(p); return p

def overlays():
    return [
        # (png, t_in, t_out)
        (text_img("hook.png", [
            ("INSIDE A", 72, (255, 255, 255, 255), 10),
            ("MECHANICAL PENCIL", 72, (255, 255, 255, 255), 18),
            ("watch the tiny gold jaws", 46, (255, 196, 0, 255), 0)], 210), 0.0, 3.35),
        (pill_img("p_jaws.png", "THE GOLD CLUTCH JAWS"), 8.80, 12.95),
        (pill_img("p_click.png", "ONE CLICK"), 15.05, 17.85),
        (pill_img("p_lead.png", "FRESH LEAD, EVERY CLICK"), 28.05, 31.55),
        (text_img("cta.png", [
            ("Save this for later", 64, (255, 255, 255, 255), 14),
            ("Follow for more inside-the-object breakdowns", 36, (255, 196, 0, 255), 0)], 980), 41.55, 45.60),
    ]

# ---------------- synthesized SFX ----------------
SR = 48000
def env(n, a=0.005, decay=None):
    t = np.arange(n) / SR
    e = np.ones(n)
    ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    if decay: e *= np.exp(-t / decay)
    return e

def click(dur=0.09):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(7)
    noise = np.diff(np.concatenate([[0], rng.standard_normal(n)]))  # bright transient
    s = noise * np.exp(-t / 0.012) * 1.4 + np.sin(2 * np.pi * 2300 * t) * np.exp(-t / 0.02) * 0.7 \
        + np.sin(2 * np.pi * 340 * t) * np.exp(-t / 0.03) * 0.5
    return s * env(n, 0.002)

def pop(dur=0.16):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 190 * np.exp(-t * 22) + 55
    ph = np.cumsum(2 * np.pi * f / SR)
    c = click(0.05); c = np.pad(c, (0, max(0, n - len(c))))[:n]
    return (np.sin(ph) * np.exp(-t / 0.055) + c * 0.4) * env(n, 0.004)

def boom(dur=0.55):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(3)
    f = 62 * np.exp(-t * 3.2) + 34
    ph = np.cumsum(2 * np.pi * f / SR)
    low = np.convolve(rng.standard_normal(n), np.ones(400) / 400, "same")
    return (np.sin(ph) * np.exp(-t / 0.16) * 1.2 + low * np.exp(-t / 0.05) * 0.8) * env(n, 0.006)

def sweep_noise(dur, f0, f1, seed=11):
    """Bandpass-swept noise via chunked FFT (whoosh / riser)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR); x = rng.standard_normal(n); out = np.zeros(n)
    W, H = 2048, 512; win = np.hanning(W)
    freqs = np.fft.rfftfreq(W, 1 / SR)
    for start in range(0, n - W, H):
        frac = start / max(n, 1); fc = f0 * (f1 / f0) ** frac
        g = np.exp(-0.5 * ((freqs - fc) / (fc * 0.55 + 60)) ** 2)
        seg = np.fft.irfft(np.fft.rfft(x[start:start + W] * win) * g, W) * win
        out[start:start + W] += seg
    return out * np.hanning(min(n, len(out)))[:n] * 2.2

def whoosh(): return sweep_noise(0.38, 380, 3400, 5)
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 170 * (660 / 170) ** (t / dur); ph = np.cumsum(2 * np.pi * f / SR)
    return (sweep_noise(dur, 300, 4200, 9) * (0.25 + 0.75 * t / dur)
            + np.sin(ph) * 0.16 * (t / dur)) * env(n, 0.05)

def build_sfx_mix():
    voice_pcm = TMP / "voice48.wav"
    run([str(FF), "-y", "-v", "error", "-i", str(ROOT / "inputs/1.wav"),
         "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(voice_pcm)])
    with wave.open(str(voice_pcm)) as w:
        voice = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    voice = voice.reshape(-1, 2)
    mix = voice.copy()
    def add(sig, at, gain):
        sig = sig / (np.max(np.abs(sig)) + 1e-9)  # peak-normalize every SFX first
        i = int(at * SR); n = min(len(sig), len(mix) - i)
        if n <= 0: return
        mix[i:i + n] += (sig[:n] * gain)[:, None]
    add(click(), 0.00, 0.30)
    add(riser(3.3), 0.05, 0.10)
    add(whoosh(), 3.40, 0.38); add(whoosh(), 6.10, 0.25)
    add(click(), 8.75, 0.55)
    add(pop(), 13.00, 0.50); add(click(), 15.00, 0.35)
    add(click(), 17.90, 0.70)
    add(riser(0.9), 22.10, 0.18); add(boom(), 23.00, 0.45)
    add(whoosh(), 25.60, 0.30); add(click(), 28.00, 0.45)
    add(click(), 31.60, 0.55); add(boom(), 32.20, 0.65)
    add(whoosh(), 36.40, 0.38)
    add(click(), 41.00, 0.55); add(pop(), 42.00, 0.50)
    add(click(), 43.50, 0.65)
    # gentle soft-clip only above 0.85 (no hard clipping, no harsh harmonics)
    a = np.abs(mix); over = a > 0.85
    mix[over] = np.sign(mix[over]) * (0.85 + 0.13 * np.tanh((a[over] - 0.85) / 0.13))
    out = TMP / "mix.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out

# ---------------- audio mastering (separate, fast to iterate) ----------------
def _loudness(path):
    import re
    s = subprocess.run([str(FF), "-i", str(path), "-vn", "-af",
                        "loudnorm=print_format=summary", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.search(r"Input Integrated:\s+([+-]?[\d.]+)", s)
    tp = re.search(r"Input True Peak:\s+([+-]?[\d.]+)", s)
    return (float(i.group(1)) if i else -99, float(tp.group(1)) if tp else 99)

def master_audio(mix_wav):
    """Loudnorm + gain trim iterations -> master.wav at -14 LUFS, TP <= -1.2 dB."""
    master = TMP / "master.wav"; gain = 0.0
    for _ in range(3):
        run([str(FF), "-y", "-v", "error", "-i", str(mix_wav), "-vn", "-af",
             f"highpass=f=70,loudnorm=I=-14:TP=-2:LRA=11,volume={gain:+.2f}dB,alimiter=limit=0.79:level=false",
             "-c:a", "pcm_s16le", "-ar", "48000", str(master)])
        integ, tp = _loudness(master); print(f"master pass: {integ} LUFS, TP {tp} dB (gain {gain:+.2f} dB)")
        delta = -14.0 - integ
        if abs(delta) < 0.2: break
        gain += max(-3.0, min(delta, tp_limit := (-1.2 - tp), 3.0)) if delta > 0 else max(delta, -3.0)
    return master

# ---------------- final assembly ----------------
def assemble(mix_wav):
    mix_wav = master_audio(mix_wav)
    ovs = overlays()
    bar_idx = len(ovs) + 1; audio_idx = len(ovs) + 2
    inputs = ["-i", str(TMP / "picture.mov")]
    for png, _, _ in ovs: inputs += ["-loop", "1", "-framerate", str(FPS), "-i", str(png)]
    inputs += ["-f", "lavfi", "-i", f"color=c=white:s=1080x7:r={FPS}"]  # progress bar source
    inputs += ["-i", str(mix_wav)]
    fc = "[0:v]eq=saturation=1.15:contrast=1.06:brightness=0.01,unsharp=5:5:0.55:5:5:0.0[v0]"
    cur = "v0"
    for k, (_, a, b) in enumerate(ovs, 1):
        fc += (f";[{k}:v]fade=t=in:st={a}:d=0.25:alpha=1,fade=t=out:st={max(a, b-0.25)}:d=0.25:alpha=1[ov{k}]")
        fc += f";[{cur}][ov{k}]overlay=0:0:enable='between(t,{a},{b})'[v{k}]"
        cur = f"v{k}"
    # slim progress bar just above the IG bottom UI zone (last ~650px avoided);
    # drawbox w is not per-frame evaluated, so animate via scale eval=frame instead
    fc += f";[{bar_idx}:v]scale=w='1080*t/{TOTAL}':h=7:eval=frame[bar]"
    fc += f";[{cur}][bar]overlay=0:1252:format=rgb[vout]"
    fc += f";[{audio_idx}:a]alimiter=limit=0.79:level=false[aout]"  # already mastered to -14 LUFS
    OUT.parent.mkdir(exist_ok=True)
    run([str(FF), "-y", "-v", "error"] + inputs +
        ["-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
         "-movflags", "+faststart", "-shortest", str(OUT)])
    print("DONE ->", OUT)

if __name__ == "__main__":
    render_shots()
    assemble(build_sfx_mix())
