#!/usr/bin/env python3
"""Find City of Merced meeting videos and transcribe time ranges with the Gemini API.

  meeting_video.py videos                      recent YouTube uploads (id, title)
  meeting_video.py index CLIP_ID               Granicus start time of each agenda item
  meeting_video.py transcribe VIDEO START END OUT_DIR [--names FILE]
                                               START/END are seconds on the YouTube clock

The Gemini key is an environment network secret that the proxy adds; it is never read here.
"""
import argparse, concurrent.futures, html, json, pathlib, re, subprocess, time

CHANNEL = "UC2Arpym-8HXkPirQZoIQOmA"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
MODELS = ["gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash"]
CHUNK, OVERLAP, MIN_WPM = 900, 30, 70
PROMPT = """Transcribe verbatim the speech in this video segment, from its first second to its last.
Start a new line at each speaker change, prefixed with a [H:MM:SS] timestamp and the speaker's name
if it is stated or shown on screen, otherwise a role or generic label. Mark unclear words [inaudible].
Do not summarize, skip, guess or invent. If you cannot access the audio, say so instead."""


def curl(*args, timeout=60):
    return subprocess.run(["curl", "-sS", "-m", str(timeout), *args],
                          capture_output=True, text=True, errors="replace")


def hms(s):
    return f"{int(s) // 3600}:{int(s) % 3600 // 60:02}:{int(s) % 60:02}"


def videos():
    feed = curl(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}").stdout
    entries = re.findall(r"<entry>.*?</entry>", feed, re.S)
    if not entries:
        raise SystemExit("YouTube feed returned no videos")
    for e in entries:
        print(re.search(r"<yt:videoId>(.*?)<", e)[1], re.search(r"<published>(.*?)<", e)[1][:10],
              html.unescape(re.search(r"<title>(.*?)<", e)[1]), sep="\t")


def index(clip):
    page = curl("-L", "-A", UA, f"https://cityofmerced.granicus.com/player/clip/{int(clip)}?view_id=1").stdout
    marks = list(re.finditer(r'<[^>]*\b(?:data-)?time="(\d+)"[^>]*>', page))
    if not marks:
        raise SystemExit(f"No agenda index for clip {clip}")
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else m.end() + 200
        text = " ".join(html.unescape(re.sub(r"<[^>]*>?", " ", page[m.end():end])).split())
        length = int(marks[i + 1][1]) - int(m[1]) if i + 1 < len(marks) else 0
        print(m[1], hms(m[1]), f"{length / 60:.1f} min", text[:140], sep="\t")


def chunk_text(video, start, end, names):
    prompt = PROMPT + (f"\nSpellings, for reference only (these people may not all speak): {names}" if names else "")
    body = {"contents": [{"parts": [
        {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={video}"},
         "video_metadata": {"start_offset": f"{start}s", "end_offset": f"{end}s", "fps": 0.1}},
        {"text": prompt}]}],
        "generationConfig": {"temperature": 0, "mediaResolution": "MEDIA_RESOLUTION_LOW",
                             "maxOutputTokens": 32000, "thinkingConfig": {"thinkingLevel": "low"}}}
    errors, best = [], None
    for attempt in range(10):
        model = MODELS[attempt % len(MODELS)]
        r = curl("-H", "Content-Type: application/json", "-d", json.dumps(body),
                 f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", timeout=240)
        try:
            data = json.loads(r.stdout)
            cand = data["candidates"][0]
            text = "".join(p.get("text", "") for p in cand["content"]["parts"] if not p.get("thought"))
            wpm = len(text.split()) / ((end - start) / 60)
            result = {"text": text, "model": model, "finish": cand.get("finishReason"), "wpm": round(wpm)}
            if result["finish"] == "STOP" and wpm >= MIN_WPM:
                return result
            if best is None or wpm > best["wpm"]:
                best = result
            errors.append(f"{model}: {result['finish']} at {wpm:.0f} words/min")
            if len(errors) - sum("http" in e for e in errors) >= 2:
                break
        except (ValueError, KeyError, IndexError):
            msg = r.stderr or r.stdout
            errors.append(f"http {model}: {' '.join(msg.split())[:160]}")
            time.sleep(min(60, 8 * (attempt + 1)))
    return {**(best or {"text": "", "model": None, "finish": "FAILED", "wpm": 0}), "errors": errors}


def overlaps(a, b):
    words = lambda t: re.findall(r"[a-z']+", re.sub(r"\[[^\]]*\]", " ", t.lower()))
    tail, head = words(a)[-160:], words(b)[:160]
    grams = {tuple(tail[i:i + 4]) for i in range(len(tail) - 3)}
    return any(tuple(head[i:i + 4]) in grams for i in range(len(head) - 3))


def transcribe(video, start, end, out, names):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    spans = []
    s = start
    while s < end:
        spans.append((s, min(end, s + CHUNK + OVERLAP)))
        s += CHUNK
    if len(spans) > 1 and spans[-1][1] - spans[-1][0] < 120:
        spans.pop()
        spans[-1] = (spans[-1][0], end)

    def work(span):
        cache = out / f"{video}_{span[0]}_{span[1]}.json"
        if cache.exists():
            return json.loads(cache.read_text())
        result = chunk_text(video, *span, names)
        if result["finish"] == "STOP" and result["wpm"] >= MIN_WPM:
            cache.write_text(json.dumps(result))
        return result

    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        results = list(pool.map(work, spans))
    parts, warnings = [], []
    for i, (span, r) in enumerate(zip(spans, results)):
        label = f"{hms(span[0])}-{hms(span[1])}"
        if r["finish"] != "STOP":
            warnings.append(f"{label}: incomplete ({r['finish']}) {r.get('errors', [])[-1:]}")
        elif r["wpm"] < MIN_WPM:
            warnings.append(f"{label}: only {r['wpm']} words/min; silence, a recess, or skipped speech")
        if i and r["text"] and not overlaps(results[i - 1]["text"], r["text"]):
            warnings.append(f"{label}: does not join up with the previous chunk; speech may be missing")
        parts.append(f"=== {label} ({r['model']}, {r['wpm']} words/min) ===\n{r['text']}")
    path = out / f"{video}_{start}_{end}.txt"
    path.write_text("\n\n".join(parts))
    print(path)
    print("\n".join("WARNING " + w for w in warnings) or "No gaps detected")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("videos")
    sub.add_parser("index").add_argument("clip")
    t = sub.add_parser("transcribe")
    t.add_argument("video"); t.add_argument("start", type=int); t.add_argument("end", type=int)
    t.add_argument("out"); t.add_argument("--names")
    a = ap.parse_args()
    if a.cmd == "videos":
        videos()
    elif a.cmd == "index":
        index(a.clip)
    else:
        transcribe(a.video, a.start, a.end, a.out, pathlib.Path(a.names).read_text().strip() if a.names else "")
