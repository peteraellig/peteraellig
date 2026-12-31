"""Build the profile from public repositories. Add curated entries in GROUPS."""
import json
import re
import subprocess
from pathlib import Path

OWNER = "peteraellig"
BASE = f"https://github.com/{OWNER}"
GROUPS = {
    "Video playback and monitoring": [
        ("FastVideo Media Player", "Play UHD cues and playlists over OMT, NDI, HDMI or SDI with up to 16 audio channels.", "fast-video-player", "fast-video-player-macos"),
        ("FastVideo OMT Player", "Monitor live OMT and NDI feeds with audio meters, automatic reconnection and HTTP control.", "OMT-NDI-Player", "OMT-NDI-Player-macos"),
        ("FastVideo OMT LANshare", "Watch OMT and NDI feeds in a browser on a phone, tablet or computer over the local network.", "fastvideo-OMT-LANshare", "fastvideo-OMT-LANshare-macos"),
    ],
    "SRT streaming and remote production": [
        ("SRT Sender", "Send up to four SDI, NDI or OMT feeds from a venue and receive a return feed.", "fastvideo-srt-sender", "srt-bridge-macos"),
        ("SRT Bridge", "Route SRT streams between sites and carry tally, talkback and PTZ control.", "srt-bridge", "srt-bridge-macos"),
        ("SRT Receiver", "Decode up to four feeds, send return video and control remote PTZ cameras.", "fastvideo-srt-receiver", "srt-bridge-macos"),
        ("FastVideo Tally", "Send program and preview tally signals to camera displays and phones over the internet.", "fastvideo-tally", "fastvideo-tally"),
    ],
    "Video conversion and gateways": [
        ("FastVideo WHIP Bridge", "Send OMT, NDI or SDI to WHIP and SRT, or receive WHIP and WHEP for local output.", "FastVideoBridge"),
        ("SDI Converter 2", "Convert multiple channels between Blackmagic SDI, OMT and NDI.", "SDI_converter2"),
        ("SDI Converter", "Convert SDI to OMT or NDI and return OMT to SDI simultaneously.", "sdi_converter"),
        ("SDI2OMD Converter", "Route DeckLink SDI to OMT with stereo or mono audio routing.", "SDI2OMD-CONVERTER"),
    ],
    "vMix control": [
        ("vMix Control", "Explore HTTP and TCP control of the vMix API with VB.NET examples.", "vMix-Control"),
        ("vMixGPIO", "Trigger vMix commands from physical buttons using Numato USB GPIO hardware.", "vMixGPIO"),
    ],
    "Sports and scoreboards": [
        ("Beach Volleyball Scorer", "Track live beach volleyball scores and update vMix graphics.", "Beachvolleyball"),
        ("SoccerClock", "Run a match clock and scoreboard with vMix graphics and JSON output.", "SoccerClock"),
        ("Tennis26", "Score tennis matches and share live data with vMix, commentators and JSON clients.", "Tennis26"),
    ],
    "Presentations and events": [
        ("Tele-Prompter", "Prompt from Word documents in English or German with Stream Deck and ShuttleXpress controls.", "Tele-Prompter"),
        ("Venue-Alert EvacScreen", "Display presentations and event alerts in a Firefox kiosk with Stream Deck controls.", "Venue-Alert-EvacScreen"),
        ("Speech Timer", "Manage presentation time from a browser using a Windows PC or Raspberry Pi.", "speechtimer", None, "Raspberry Pi"),
    ],
}


def public_repos():
    command = ["gh", "api", "--paginate", f"users/{OWNER}/repos?type=owner&per_page=100",
               "--jq", ".[] | select(.visibility == \"public\") | {name,description}"]
    items = subprocess.check_output(command).decode("utf-8").splitlines()
    repos = {}
    for line in items:
        item = json.loads(line)
        name = item["name"]
        if name.lower() != OWNER and re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            repos[name] = item["description"] or "See the repository for details."
    if not repos:
        raise RuntimeError("Empty repository list")
    return repos


def escape(value):
    return re.sub(r"([\\|`*_<>{}\[\]~])", r"\\\1", " ".join(value.split()))


def render(repos):
    lines = ["# Peter Aellig", "",
             "I build tools for live video production, remote contribution, sports graphics and events.", "",
             "Choose a platform to open the project and find downloads, setup instructions and source code where available.", ""]
    covered = set()
    for title, entries in GROUPS.items():
        rows = []
        for title_app, description, windows, *extra in entries:
            mac = extra[0] if extra else None
            links = []
            for label, name in [("Windows", windows), ("macOS", mac)]:
                if name in repos:
                    covered.add(name)
                    links.append(f"[{label}]({BASE}/{name})")
            if len(extra) > 1 and windows in repos:
                links.append(f"[{extra[1]}]({BASE}/{windows})")
            if links:
                rows.append(f"| **{title_app}** | {description} | {' <br> '.join(links)} |")
        if rows:
            lines += [f"## {title}", "", "| Application | Description | Platform |",
                      "| --- | --- | --- |", *rows, ""]
    others = sorted(repos.keys() - covered, key=str.casefold)
    if others:
        lines += ["## More projects", "", "| Repository | Description |", "| --- | --- |"]
        for name in others:
            lines.append(f"| [{escape(name)}]({BASE}/{name}) | {escape(repos[name])} |")
        lines.append("")
    lines += [f"[All {len(repos)} project repositories]({BASE}?tab=repositories) &middot; "
              f"[Directory source]({BASE}/{OWNER}/blob/main/profile_readme.py)", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    Path("README.md").write_bytes(render(public_repos()).encode("utf-8"))
