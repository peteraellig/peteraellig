"""Build the profile from public repositories. Add curated entries in GROUPS."""
from html import escape
import json
import re
import subprocess
from pathlib import Path

OWNER = "peteraellig"
BASE = f"https://github.com/{OWNER}"
GROUPS = {
    "Video playback and monitoring": [
        ("FastVideo Media Player", "Play UHD playlists over OMT, NDI, HDMI or SDI with up to 16 audio channels.", "fast-video-player", "fast-video-player-macos"),
        ("FastVideo OMT Player", "Monitor OMT and NDI feeds with audio meters, auto-reconnect and HTTP control.", "OMT-NDI-Player", "OMT-NDI-Player-macos"),
        ("FastVideo OMT LANshare", "Watch local OMT and NDI feeds in a browser on any device.", "fastvideo-OMT-LANshare", "fastvideo-OMT-LANshare-macos"),
    ],
    "SRT streaming and remote production": [
        ("SRT Sender", "Send up to four SDI, NDI or OMT feeds and receive a return feed.", "fastvideo-srt-sender", "srt-bridge-macos"),
        ("SRT Bridge", "Route SRT streams, tally, talkback and PTZ commands between sites.", "srt-bridge", "srt-bridge-macos"),
        ("SRT Receiver", "Decode four feeds, send return video and control remote PTZ cameras.", "fastvideo-srt-receiver", "srt-bridge-macos"),
        ("FastVideo Tally", "Show program and preview tally on camera displays and phones.", "fastvideo-tally", "fastvideo-tally"),
    ],
    "Video conversion and gateways": [
        ("FastVideo WHIP Bridge", "Stream OMT, NDI or SDI via WHIP and SRT, or receive WHIP and WHEP.", "FastVideoBridge"),
        ("FastVideo SDI-IO-OMT", "Convert multiple channels between Blackmagic SDI, OMT and NDI with built-in LANshare for browser viewing. Successor to SDI Converter 2.", "fastvideo-SDI-IO-OMT", "fastvideo-SDI-IO-OMT-macos"),
        ("SDI Converter 2", "Convert multiple channels between Blackmagic SDI, OMT and NDI.", "SDI_converter2"),
    ],
    "vMix control": [
        ("vMix Control", "Control vMix via HTTP and TCP with VB.NET examples.", "vMix-Control"),
        ("vMixGPIO", "Trigger vMix commands with Numato USB GPIO buttons.", "vMixGPIO"),
    ],
    "Sports and scoreboards": [
        ("Beach Volleyball Scorer", "Score beach volleyball matches and update live vMix graphics.", "Beachvolleyball"),
        ("SoccerClock", "Run a match clock and scoreboard with vMix and JSON output.", "SoccerClock"),
        ("Tennis26", "Share live tennis scores with vMix, commentators and JSON clients.", "Tennis26"),
    ],
    "Presentations and events": [
        ("Tele-Prompter", "An open-source teleprompter for live production. Follow the speaker with smooth scrolling, jump to any cue and track time remaining. Send mirrored text to camera glass or feed the studio over OMT or NDI.", "Tele-Prompter", "Tele-Prompter-macos"),
        ("Venue-Alert EvacScreen", "Display presentations and event alerts in a Firefox kiosk.", "Venue-Alert-EvacScreen"),
        ("Speech Timer", "Manage speaking time from a browser.", "speechtimer", None, "Raspberry Pi"),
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


def section(title, column, rows):
    return ['<table width="100%">', f'<thead><tr><th colspan="2" width="1600" align="left"><h3>{escape(title)}</h3></th>'
            f'<th width="12%">{column}</th></tr></thead>', "<tbody>", *rows,
            "</tbody></table>", ""]


def render(repos):
    lines = [
        "# Free tools for live video, sports graphics and events",
        "",
        "**All my programs are free to use. No subscriptions. No hidden costs.**",
        "",
        "I provide installers for most programs and publish the source code for nearly all of them. "
        "Choose your platform below for downloads and setup instructions.",
        "",
        "[FastVideo Tally](https://github.com/peteraellig/fastvideo-tally) is available as a download only. "
        "The Tally server is also free to use.",
        "",
    ]
    covered = {"sdi_converter", "SDI2OMD-CONVERTER"}  # Discontinued projects stay off the profile.
    for title, entries in GROUPS.items():
        rows = []
        for app, description, windows, *extra in entries:
            platforms = [("Windows", windows)]
            if extra and extra[0]:
                platforms.append(("macOS", extra[0]))
            if len(extra) > 1:
                platforms.append((extra[1], windows))
            links = []
            for label, name in platforms:
                if name in repos:
                    covered.add(name)
                    links.append(f'<a href="{BASE}/{name}">{escape(label)}</a>')
            if links:
                rows.append(f'<tr><td width="25%"><strong>{escape(app)}</strong></td>'
                            f'<td width="63%">{escape(description)}</td><td>{"<br>".join(links)}</td></tr>')
        if rows:
            lines += section(title, "Platform", rows)
    others = sorted(repos.keys() - covered, key=str.casefold)
    if others:
        rows = []
        for name in others:
            description = escape(" ".join(repos[name].split()))
            rows.append(f'<tr><td width="25%"><strong>{escape(name)}</strong></td><td width="63%">{description}</td>'
                         f'<td><a href="{BASE}/{name}">Repository</a></td></tr>')
        lines += section("More projects", "Link", rows)
    lines += [f"[All {len(repos)} project repositories]({BASE}?tab=repositories) &middot; "
              f"[Directory source]({BASE}/{OWNER}/blob/main/profile_readme.py)", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    Path("README.md").write_bytes(render(public_repos()).encode("utf-8"))
