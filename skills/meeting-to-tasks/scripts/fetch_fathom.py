#!/usr/bin/env python3
"""Fetch a Fathom share link's transcript.

usage: fetch_fathom.py <https://fathom.video/share/...> --out <dir>
Writes transcript.txt and meta.json, prints the metadata.
"""
import argparse, datetime, html, json, pathlib, re, subprocess, sys
from urllib.parse import urlparse


def get(url):
    result = subprocess.run(["curl", "-sSfL", "--proto", "=https", "--max-time", "40", "-H", "Accept: text/html,application/json", url],
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "download failed")
    return result.stdout


def fail(message):
    sys.exit(f"FAILED: {message} Ask the user for a pasted transcript or a file instead.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    parsed = urlparse(args.url)
    if parsed.scheme != "https" or parsed.hostname != "fathom.video" or not parsed.path.startswith("/share/"):
        fail("this is not a https://fathom.video/share/ link.")
    share_url = f"https://fathom.video{parsed.path}"
    try:
        page = get(share_url)
    except Exception as error:
        fail(f"the share page did not open ({error}).")
    match = re.search(r'data-page="([^"]*)"', page)
    if not match:
        fail("the share page has no call data, so the link may be private or expired.")
    props = json.loads(html.unescape(match.group(1))).get("props", {})
    call, transcript_url = props.get("call"), props.get("copyTranscriptUrl")
    if not call or not transcript_url:
        fail("the link does not expose a transcript.")
    if urlparse(transcript_url).hostname != "fathom.video":
        fail("the transcript link points somewhere unexpected.")
    try:
        text = json.loads(get(transcript_url)).get("plain_text", "")
    except Exception as error:
        fail(f"the transcript did not load ({error}).")
    if not text.strip():
        fail("the transcript is empty.")
    started = (call.get("recording") or {}).get("started_at") or call.get("started_at")
    local = None
    if started:
        local = datetime.datetime.fromisoformat(re.sub(r"\.\d+", "", started).replace("Z", "+00:00")).astimezone()
    meta = {
        "title": " ".join((call.get("title") or "").split()),
        "started_at_utc": started,
        "started_at_this_mac": local.strftime("%Y-%m-%d %H:%M %z") if local else None,
        "date_in_fathom_transcript": text.strip().splitlines()[0],
        "minutes": round((props.get("duration") or 0) / 60),
        "speakers": sorted(set(re.findall(r"^\d[\d:]* - (.+?)\s*$", text, re.M))),
        "share_url": share_url,
    }
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "transcript.txt").write_text(text)
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))
    print(f"transcript: {out / 'transcript.txt'}")


main()
