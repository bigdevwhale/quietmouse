"""art/sound/*.wav -> design/snd/<name>_<i>.ogg (the takes of a clip apart, trimmed, equally loud) and design/snd.js."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, str(Path(__file__).parent))
from gen_sound import AGAIN, LONG, JOBS
ROOT = Path(__file__).resolve().parent.parent
IN, OUT = ROOT / "art/sound", ROOT / "design/snd"
OUT.mkdir(exist_ok=True)
# did not come out twice: ALIAS in life.js plays another clip at another pitch instead
DROP = {"tinkle", "coo", "timber", "gate", "stovetick", "sigh", "kids", "old", "snore", "ladybird", "snow", "plane", "nuts", "toyhorse", "bunting", "gift", "stir"}
LOUD = {"m_": .055, "l_": .06}
low = butter(2, 45, "highpass", fs=48000, output="sos")


def load(f):
    x, sr = sf.read(f, always_2d=True)
    x = x.mean(1)
    if sr != 48000:
        x = np.interp(np.arange(0, len(x) / sr, 1 / 48000), np.arange(len(x)) / sr, x)
    return sosfilt(low, x)


def level(x, win=480):
    n = max(1, len(x) // win)
    return np.sqrt(np.array([np.mean(x[i * win:(i + 1) * win] ** 2) for i in range(n)]) + 1e-12)


def takes(x):
    """Parts of sound between silences of at least 0.35 s."""
    e = level(x); on = e > max(e.max() * .035, 2e-4)
    idx, parts = np.where(on)[0], []
    if not len(idx):
        return []
    a = p = idx[0]
    for i in idx[1:]:
        if i - p > 35:
            parts.append((a, p)); a = i
        p = i
    parts.append((a, p))
    out = [x[max(0, a * 480 - 480):(b + 32) * 480].copy() for a, b in parts]
    top = max(np.abs(o).max() for o in out)
    return [o for o in out if len(o) > 2400 and np.abs(o).max() > top * .2][:4]


def ends(x, a=.004, b=.26):
    n, m = int(48000 * a), min(len(x) // 2, int(48000 * b))
    x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m)
    return x


DRY = {"l_fire": 500, "l_kettle": 350, "l_garden": 1500, "l_wheel": 300}    # only the crackles, bubbles and birds stay; Hz where the low end is cut


def dry(x, low_cut):
    """Takes away the steady hiss: what is not clearly louder than the usual level of the recording fades to silence."""
    x = sosfilt(butter(2, [low_cut, 7000], "bandpass", fs=48000, output="sos"), x); e = level(x, 480); e = np.maximum(e, 1e-7)
    g = np.minimum(1, e / (np.percentile(e, 70) * 1.9)) ** 3; g = np.maximum(g, np.maximum(np.roll(g, 1) * .7, np.roll(g, 2) * .45))
    x = x * np.interp(np.arange(len(x)), np.arange(len(g)) * 480 + 240, g); e = level(x, 480); top = np.percentile(e, 97)
    return np.tanh(x / top * .5) * .16                       # a sudden pop is no louder than the rest


def one(name):
    x = load(IN / f"{name}.wav")
    if name in LONG:
        if name in DRY:
            x = dry(x, DRY[name]); n = 48000; x = x[int(.3 * 48000):-int(.3 * 48000)]; k = np.linspace(0, 1, n)
            x = np.concatenate([x[:n] * k + x[-n:] * (1 - k), x[n:-n]])
        elif name.startswith("l_"):                         # a loop: the end melts into the beginning
            e = level(x); g = np.minimum(1, (1.7 * np.median(e) / e) ** .85)          # no sudden pops in a background
            g = np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1)))
            x = x * np.interp(np.arange(len(x)), np.arange(len(g)) * 480 + 240, g)
            if name == "l_wind":
                x = sosfilt(butter(2, 350, "highpass", fs=48000, output="sos"), x)      # breeze, not a howl
            n = 48000 * 3; x = x[int(.3 * 48000):-int(.3 * 48000)]
            k = np.linspace(0, 1, n); head = x[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k)
            x = np.concatenate([head, x[n:-n]])
        else:
            if name.startswith("m_"):
                x = sosfilt(butter(1, 3200, fs=48000, output="sos"), x)
            x = ends(x, .05, 2.2)
        parts = [x if name in DRY else x * (LOUD.get(name[:2], .08) / np.sqrt(np.mean(x ** 2)))]
        parts = [np.tanh(p * 1.0) for p in parts]
    else:
        if name in AGAIN:                                    # one take: only the silence around it goes
            e = level(x); on = np.where(e > max(e.max() * .02, 1.5e-4))[0]
            if not len(on):
                return name, 0, []
            x = x[max(0, on[0] * 480 - 960):(on[-1] + 30) * 480]
            parts = [ends(x, .008, .35)]
        else:
            parts = [ends(o) for o in takes(x)]
        parts = [o * min(.6 / np.abs(o).max(), .11 / np.sort(level(o))[-max(1, len(level(o)) // 4):].mean()) for o in parts]
    for f in OUT.glob(f"{name}_[0-9].ogg"):
        f.unlink()
    for i, p in enumerate(parts):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-c:a", "libopus", "-b:a", "56k", str(OUT / f"{name}_{i}.ogg")], input=p.astype(np.float32).tobytes(), check=True)
    return name, len(parts), [round(len(p) / 48000, 1) for p in parts]


# single clicks of the wound watch are the ticking of the clock: seconds in watch.wav
TICK = (1.352, 5.432)


def tick():
    x = sosfilt(butter(2, 5000, fs=48000, output="sos"), load(IN / "watch.wav"))
    for i, at in enumerate(TICK):
        p = ends(x[int((at - .012) * 48000):int((at + .11) * 48000)].copy(), .004, .06)
        p *= .3 / np.abs(p).max()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-c:a", "libopus", "-b:a", "56k", str(OUT / f"tick_{i}.ogg")], input=p.astype(np.float32).tobytes(), check=True)
    return "tick", len(TICK), []


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as ex:
        R = list(ex.map(one, [n for n in JOBS if (IN / f"{n}.wav").exists() and n not in DROP]))
    R.append(tick())
    (ROOT / "design/snd.js").write_text("window.SND=" + json.dumps({n: k for n, k, _ in R if k}) + ";\n", encoding="utf-8")
    for r in R:
        print(*r)
    print("missing:", [n for n in JOBS if not (IN / f"{n}.wav").exists()], "empty:", [n for n, k, _ in R if not k])
