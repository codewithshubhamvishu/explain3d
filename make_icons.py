"""Turns the line icons of Tabler (MIT licence, tabler.io/icons) into paths for the 3D engine: icons3d.json.
Run: python make_icons.py <folder with the svg files> <folder for the result>"""
import json, os, sys
from svgelements import SVG, Path, Shape, Move, Line, Close
NAMES = "api urgent refresh traffic-lights file-x hourglass dice-5 clock-hour-4 circuit-switch-open circuit-switch-closed arrows-split-2 mail hand-stop shield-check scissors chef-hat alert-triangle bell-ringing world server plug-connected circle-check database key eye lock git-branch coins gauge brain tool users stack-2 filter search chart-line robot messages bolt repeat file-text shopping-cart bug flame thumb-up thumb-down user-check git-merge rocket radar clipboard-check trash bookmark plug percentage trending-up trending-down gavel fingerprint ticket list-check history device-floppy adjustments puzzle ghost mask spy books book package truck activity heartbeat microscope test-pipe versions arrow-back-up arrows-shuffle zoom-check stairs target puzzle-2 door-enter door-off id-badge-2 clock-24 calendar-time building report-money cash moon player-play player-pause player-stop rotate-clockwise-2 schema sitemap topology-star-3 text-size box copy pencil terminal-2 code webhook cpu flag heart first-aid-kit ambulance eye-off school award certificate template language abc sparkles recycle layers-intersect subtask ruler-measure wall notebook note stack-push archive article messages-off lock-open shield-x shield-lock trophy map-pin compass bulb star direction-sign road ladder tournament scale crown microphone phone-call dashboard speakerphone chart-bar chart-dots zoom-exclamation report-search circles-relation hierarchy-2 binary-tree arrows-join-2 arrows-diff ban git-fork cloud alarm hand-grab login logout send inbox-off mail-opened folder folders hash percentage-50 filter-off plug-off wifi-off battery-1 plane world-search user-shield users-group user-off shield-half checks x circle-x arrow-right bucket wind mood-sad mood-happy clock-hour-9 calendar hourglass-low file-alert file-check database-export git-pull-request git-commit pin sort-descending select list-search quote seeding brand-speedtest cloud-computing cloud-rain ruler temperature server-2 device-desktop message-circle question-mark help info-circle shield pencil-off link unlink layout-dashboard car truck-delivery cookie salad soup bowl map route".split()
import glob, re
for _f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ccdv_*.txt")):      # every symbol that a lesson names
    _t = open(_f, encoding="utf-8").read(); NAMES += [x for x in re.findall(r"[:]i:([a-z0-9-]+)@", _t) + re.findall(r"[%$][a-z0-9]+,([a-z0-9-]+)", _t) if x not in NAMES]
def lines(f):
    out = []
    for s in SVG.parse(f).elements():
        if not isinstance(s, Shape) or (s.stroke is None or s.stroke.value is None): continue
        for sub in Path(s).as_subpaths():
            P = []; sub = Path(sub)
            for g in sub:
                if isinstance(g, Move): continue
                n = 1 if isinstance(g, (Line, Close)) else 10
                for i in range(n + 1):
                    p = g.point(i / n); q = [round((p.x - 12) / 24, 4), round((12 - p.y) / 24, 4)]
                    if not P or abs(P[-1][0] - q[0]) + abs(P[-1][1] - q[1]) > .0004: P.append(q)
            if len(P) == 1: P.append([P[0][0] + .0005, P[0][1]])
            if P: out.append(P)
    return out
if __name__ == "__main__":
    R = {n: lines(os.path.join(sys.argv[1], n + ".svg")) for n in NAMES if os.path.isfile(os.path.join(sys.argv[1], n + ".svg"))}; print(len(R), "icons, missing:", set(NAMES) - set(R), "empty:", [k for k, v in R.items() if not v])
    json.dump(R, open(os.path.join(sys.argv[2], "icons3d.json"), "w"), separators=(",", ":"))
