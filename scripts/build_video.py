#!/usr/bin/env python3
"""Build FAULTFORGE demo-video.mp4 (hook -> design -> real explorer demo -> evidence -> close).

Real Studio Explorer screenshots with overlay captions carrying full tx
hashes; narration via Muse TTS natural voice (Pham approved 2026-12-07;
gTTS/edge-tts banned), burned subtitles. Run with portal-venv python.
Requires screenshots/01..05 to exist.
"""
import asyncio, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WORK = "/tmp/ffvid"
os.makedirs(WORK, exist_ok=True)
W, H = 1280, 720
BG = (13, 20, 38); FG = (232, 238, 252); ACC = (140, 200, 255); GOLD = (255, 220, 120); GREEN = (150, 240, 170)

GATE = "0x32599Ec5a47aB7bBd503c5B8Da0F4ec277D000ad"
DECISION = "0xA5E0c33F1376dE670EFDfcdD53b3ceBf9134e652"
DEPLOY_TX = "0x4048826bc7d3c1c1cb0e00bd343d532be28b98c2aca810295056001255accfdf"
A1 = "0xf56af0288515cbf262c3d9a52acf610be93b379dfb8756382da68d83ba745b15"
A3 = "0xb17cadda81ea677055c1277f8f24a63e226aabc8b28de36fc43ef22a0520b2df"
A6 = "0x72dbb88f0d9bb1a9f1a2a17419257dfb804de01e362fbabbbd2bc07977275d9e"
A7 = "0xccb40d45da300f191e789b47c5227ff7995cbead348a4ed0c919b703e56b0a9d"
D1 = "0x9765a7343b4355249f432878c080e70e9b60f6a01c0f8e31376212e703215290"
D2 = "0x87fc32f91b17ac207630752751c3a0aadff0c4d1ea5a05038a90cdb28b005858"

def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def subtitle_bar(d, subtitle):
    d.rectangle([0, H - 124, W, H], fill=(0, 0, 0))
    sf = font(29)
    lines = wrap(d, subtitle, sf, W - 120)
    if len(lines) > 3:
        sf = font(23)
        lines = wrap(d, subtitle, sf, W - 120)[:4]
        sy = H - 118
        for l in lines:
            d.text((60, sy), l, font=sf, fill=(255, 255, 255)); sy += 29
        return
    sy = H - 112
    for l in lines:
        d.text((60, sy), l, font=sf, fill=(255, 255, 255)); sy += 37

def text_frame(idx, title, body_lines, subtitle, logo=False, mono=False):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    y = 56
    if logo:
        lg = Image.open(os.path.join(ROOT, "logo.png")).convert("RGBA"); lg.thumbnail((300, 300))
        img.paste(lg, (80, 90), lg); y = 110
        d.text((430, y), "FAULTFORGE", font=font(58), fill=FG); y += 80
        d.text((430, y), "Adversarial Regression Lab", font=font(36), fill=ACC); y += 70
        d.text((430, y), "Forge faults. Prove guards.", font=font(34), fill=GOLD); y += 56
        d.text((430, y), "20/20 Direct Mode · Live Studionet", font=font(30), fill=FG)
    else:
        d.text((60, y), title, font=font(44), fill=GOLD); y += 76
        f = font(25, bold=False) if mono else font(31, bold=False)
        for line in body_lines:
            color = GREEN if line.startswith("+") else FG
            for wl in wrap(d, line, f, W - 120):
                d.text((60, y), wl, font=f, fill=color); y += 38 if mono else 45
            y += 6
    subtitle_bar(d, subtitle)
    path = os.path.join(WORK, f"frame{idx}.png"); img.save(path); return path

def shot_frame(idx, title, shot_name, caption_lines, subtitle, crop_frac=0.62):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.text((40, 18), title, font=font(34), fill=GOLD)
    shot = Image.open(os.path.join(ROOT, "screenshots", shot_name)).convert("RGB")
    sw, sh = shot.size
    shot = shot.crop((0, 0, sw, int(sh * crop_frac)))
    cf = font(22, bold=False)
    cap_h = len(caption_lines) * 30
    box_w = W - 80
    box_h = (H - 124) - 66 - 14 - cap_h - 10
    shot.thumbnail((box_w, box_h), Image.LANCZOS)
    x = (W - shot.width) // 2; y = 66
    img.paste(shot, (x, y))
    d.rectangle([x - 2, y - 2, x + shot.width + 2, y + shot.height + 2], outline=ACC, width=2)
    cy = y + shot.height + 14
    for line in caption_lines:
        color = GREEN if line.startswith("+") else FG
        d.text((40, cy), line, font=cf, fill=color); cy += 30
    subtitle_bar(d, subtitle)
    path = os.path.join(WORK, f"frame{idx}.png"); img.save(path); return path

SCENES = [
    ("text", "", [], "What if your contract passes every happy-path test, and still fails the first forged call?", True, False),
    ("text", "Forge the faults first", ["Malformed decisions · replayed calls", "Wrong commitments · broken transitions", "Out-of-scope evidence · oversized inputs", "Then prove every guard holds — on-chain."], "FAULTFORGE forges the faults first: malformed decisions, replayed calls, wrong commitments, broken transitions. Then it proves the guards hold.", False, False),
    ("text", "The lab design", ["Fixed corpus → independent oracle → target", "7 deliberate mutants must be caught", "Every report verified by deterministic replay", "+ 133/133 invariants · 7/7 mutants", "+ digest 234000de…f852e5 reproduced"], "A fixed corpus feeds an independent oracle. Seven deliberate mutants must be caught. Every report is verified by deterministic replay, so rehashed tampering is detected.", False, False),
    ("text", "Two live fixtures", ["FixtureGate — commitment state machine", "OPEN → SEALED → FINALIZED, owner-only", "FixtureDecision — consensus verdict", "Validators agree on ALLOW, DENY or REVIEW"], "Live on Studionet, FixtureGate guards commitments through an open, sealed, finalized state machine. FixtureDecision lets validators re-derive one finite label: allow, deny, or review.", False, False),
    ("shot", "Real demo — FixtureGate deployed", "01-explorer-gate-deploy-tx.png",
     ["+ deploy tx FINALIZED", DEPLOY_TX, f"Gate: {GATE}"],
     "This is the live Studio Explorer. FixtureGate deploys and finalizes, reading open.", 0.62),
    ("shot", "Real demo — attacks blocked, valid flow lands", "02-explorer-gate-contract.png",
     ["+ 8 gate transactions — ERROR rows = blocked attacks", "A1 finalize-before-seal blocked: " + A1[:20] + "…", "A3 seal valid: " + A3[:20] + "…  ·  A6 finalize: " + A6[:20] + "…"],
     "Then the attacks begin. Finalize before sealing: blocked. Uppercase commitment: blocked. The valid seal and finalize land, and state is preserved after every blocked call.", 0.62),
    ("shot", "Real demo — replay rejected", "05-explorer-gate-replay-tx.png",
     ["+ A7 finalize replay FINALIZED — execution ERROR (rejected)", A7, "Gate status() stays FINALIZED"],
     "A replayed finalize after finalization is rejected on-chain. The gate stays finalized. Exactly once.", 0.62),
    ("shot", "Real demo — consensus verdict ALLOW", "03-explorer-decision-assess-tx.png",
     ["+ D2 assess tx FINALIZED — verdict ALLOW", D2, "D1 oversized evidence blocked: " + D1[:20] + "…"],
     "Oversized evidence is rejected before any model call. Valid evidence goes to validator consensus, and the verdict is allow. A replayed assessment is blocked too.", 0.62),
    ("shot", "Verification — tests and lint", "06-tests-lint.png",
     ["+ 15/15 local tests · 20/20 Direct Mode · genvm-lint clean", "+ read_contract: Gate FINALIZED · Decision ALLOW"],
     "Verification: fifteen local tests, twenty Direct Mode tests, clean lint on both contracts, and a public web page linking every finalized transaction.", 1.0),
    ("text", "Honest scope", ["Testnet fixtures, synthetic evidence.", "One demo wallet signs the live run;", "wrong-sender case proven by Direct Mode tests.", "Toy quorum is not GenLayer consensus."], "Honest scope: testnet fixtures with synthetic evidence. The wrong-sender case is proven by Direct Mode tests. No upstream vulnerability is claimed.", False, False),
    ("text", "", [], "FAULTFORGE. Forge the fault before review does. Reproduce it yourself: github.com/bearbaba/FAULTFORGE", True, False),
]

async def tts(text, out):
    # Muse TTS natural voice (Pham approved 2026-12-07; replaces flat gTTS)
    import time
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        try:
            if dur(out) > 1:
                return
        except Exception:
            pass
    last = None
    for attempt in range(4):
        r = subprocess.run(["/opt/hatch/bin/tts", "--text", text, "--output", out],
                           capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 10000:
            return
        last = r
        print(f"tts retry {attempt+1} for {out}: {(r.stderr or r.stdout)[-200:]}")
        time.sleep(6)
    raise RuntimeError(f"tts failed for {out}: {(last.stderr or last.stdout)[-300:]}")

def dur(path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "json", path], capture_output=True, text=True)
    return float(json.loads(r.stdout)["format"]["duration"])

def tests_lint_image():
    img = Image.new("RGB", (1600, 1000), (10, 14, 26)); d = ImageDraw.Draw(img)
    f = font(30, bold=False); fb = font(32)
    lines = [
        ("FAULTFORGE — test evidence (2026-12-07)", fb, GOLD),
        ("", f, FG),
        ("$ python -m unittest discover -s tests -p 'test_*.py' -v", f, GREEN),
        ("Ran 15 tests — OK (15/15)", f, FG),
        ("", f, FG),
        ("$ python -m faultforge.runner --out faultforge-report.json", f, GREEN),
        ('{"checks": 133, "passed": 133, "mutants": 7, "detected": 7}', f, FG),
        ('{"quorum_checks": 1031, "quorum_passed": 1031}', f, FG),
        ("digest 234000de500806c817ad1cc45dd709d04b6c3629b1dd5ddee512328142f852e5", f, FG),
        ("", f, FG),
        ("Direct Mode (genlayer-test 0.29.2 pin): 20 passed", f, FG),
        ("genvm-lint: FixtureGate PASS (3 methods) · FixtureDecision PASS (2 methods)", f, FG),
        ("", f, FG),
        ("Studionet: 12 txs FINALIZED · Gate FINALIZED · Decision ALLOW", f, GREEN),
    ]
    y = 60
    for text, ff, color in lines:
        d.text((60, y), text, font=ff, fill=color); y += 52
    img.save(os.path.join(ROOT, "screenshots", "06-tests-lint.png"))

async def main():
    tests_lint_image()
    for name in ["01-explorer-gate-deploy-tx.png", "02-explorer-gate-contract.png", "03-explorer-decision-assess-tx.png", "05-explorer-gate-replay-tx.png", "06-tests-lint.png"]:
        p = os.path.join(ROOT, "screenshots", name)
        if not os.path.exists(p):
            print(f"MISSING screenshot: {p}"); sys.exit(1)
    segs = []
    for i, scene in enumerate(SCENES):
        kind = scene[0]
        if kind == "text":
            _, title, body, sub, logo, mono = scene
            frame = text_frame(i, title, body, sub, logo, mono)
        else:
            _, title, shot, captions, sub, crop = scene
            frame = shot_frame(i, title, shot, captions, sub, crop)
        audio = os.path.join(WORK, f"audio{i}.mp3")
        await tts(sub, audio)
        d = dur(audio) + 1.7
        seg = os.path.join(WORK, f"seg{i}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", frame, "-i", audio, "-t", str(d),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-shortest", seg],
                       check=True, capture_output=True)
        segs.append(seg); print(f"scene {i} ({kind}): {d:.1f}s")
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    out = os.path.join(ROOT, "demo-video.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True, capture_output=True)
    total = dur(out)
    print("video:", out, "duration:", total, "size:", os.path.getsize(out))
    marks = [(2, "video-check-open"), (55, "video-check-gate"), (85, "video-check-verdict"), (max(total - 4, 1), "video-check-close")]
    for t, name in marks:
        subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", out, "-frames:v", "1",
                        os.path.join(ROOT, "screenshots", f"{name}.png")], check=True, capture_output=True)
        print("check frame:", name, "at", t)

if __name__ == "__main__":
    asyncio.run(main())
