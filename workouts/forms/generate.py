#!/usr/bin/env python3
"""Original Pepttaya form illustrations: navy tiles, gold equipment, white figures."""
from __future__ import annotations
import math
from pathlib import Path

NAVY, NAVY2, NAVY3 = "#000f2a", "#071c3f", "#0d2752"
GOLD, GOLD2 = "#f9b31d", "#ffd36b"
WHITE, MUTED, FRAME = "#f4f7fb", "#8b9bb3", "#6d7c96"
PAD = "#c4a056"

OUT = Path(__file__).resolve().parent


def polar(origin, deg, length):
    a = math.radians(deg)
    return (origin[0] + length * math.cos(a), origin[1] + length * math.sin(a))


def mid(a, b, t=0.5):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


class D:
    def __init__(self):
        self.e = []

    def line(self, a, b, c=WHITE, w=6.5, cap="round", opacity=1, dash=None):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        self.e.append(
            f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
            f'stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}"{dash_attr}{op}/>'
        )

    def polyline(self, pts, c=WHITE, w=6.5, fill="none", opacity=1):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        self.e.append(
            f'<polyline points="{p}" fill="{fill}" stroke="{c}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{op}/>'
        )

    def path(self, d, fill="none", stroke=None, w=6, opacity=1):
        st = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        self.e.append(f'<path d="{d}" fill="{fill}"{st}{op}/>')

    def circle(self, p, r, fill="none", stroke=None, w=0, opacity=1):
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        st = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ' stroke="none"'
        self.e.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{fill}"{st}{op}/>')

    def ellipse(self, p, rx, ry, fill="none", stroke=None, w=0, opacity=1, rot=0):
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        st = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ' stroke="none"'
        tf = f' transform="rotate({rot} {p[0]:.1f} {p[1]:.1f})"' if rot else ""
        self.e.append(
            f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{rx}" ry="{ry}" fill="{fill}"{st}{op}{tf}/>'
        )

    def rect(self, x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, rot=0, ox=None, oy=None):
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ' stroke="none"'
        if rot:
            cx = ox if ox is not None else x
            cy = oy if oy is not None else y
            tf = f' transform="rotate({rot} {cx:.1f} {cy:.1f})"'
        else:
            tf = ""
        self.e.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}"{st}{op}{tf}/>'
        )

    def svg(self) -> str:
        inner = "\n  ".join(self.e)
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">\n'
            f'  <rect width="200" height="200" rx="28" fill="{NAVY}"/>\n'
            f'  <rect x="7" y="7" width="186" height="186" rx="22" fill="{NAVY2}" stroke="{GOLD}" '
            'stroke-width="1.4" opacity=".55"/>\n'
            f"  {inner}\n"
            "</svg>\n"
        )


def head(d, p, r=12.2):
    d.circle(p, r, fill=NAVY, stroke=WHITE, w=5.5)


def limb(d, pts, c=WHITE, w=6.3, opacity=1, joints=True):
    d.polyline(pts, c=c, w=w, opacity=opacity)
    if joints:
        for p in pts:
            d.circle(p, 3.0, fill=c, opacity=opacity)


def torso(d, sh, hip, w=8.2, c=WHITE):
    d.line(sh, hip, c, w)


def foot(d, ankle, deg=0, length=13, c=WHITE, w=6, opacity=1):
    d.line(ankle, polar(ankle, deg, length), c, w, opacity=opacity)


def dumbbell(d, p, deg=0, scale=1.0):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    h = 8.2 * scale
    p1 = (p[0] - ca * h, p[1] - sa * h)
    p2 = (p[0] + ca * h, p[1] + sa * h)
    d.line(p1, p2, GOLD, 3.4 * scale)
    for sign in (-1, 1):
        cx = p[0] + ca * (h + 1.2 * scale) * sign
        cy = p[1] + sa * (h + 1.2 * scale) * sign
        d.circle((cx, cy), 6.4 * scale, fill=NAVY3, stroke=GOLD, w=2.6)


def barbell(d, left, right, plate_r=11, thick=5.2):
    d.line(left, right, GOLD, thick)
    for end in (left, right):
        d.circle(end, plate_r, fill=NAVY3, stroke=GOLD, w=2.8)
        d.circle(end, plate_r * 0.55, fill="none", stroke=GOLD2, w=1.6)


def handle_bar(d, left, right, w=5.4, c=GOLD):
    d.line(left, right, c, w)


def bench(d, origin, length=86, angle=-32, thick=10, legs=True):
    end = polar(origin, angle, length)
    d.line(origin, end, FRAME, thick)
    d.line(origin, end, PAD, 2.2, opacity=0.85)
    if legs:
        g = 184
        d.line(origin, (origin[0], min(g, origin[1] + 36)), FRAME, 4.5)
        midp = mid(origin, end, 0.62)
        d.line(midp, (midp[0] + 4, min(g, midp[1] + 40)), FRAME, 4.5)
    return end


def uprights(d, x1=36, x2=164, y1=22, y2=178):
    d.line((x1, y1), (x1, y2), FRAME, 6)
    d.line((x2, y1), (x2, y2), FRAME, 6)
    d.line((x1 - 8, y1), (x2 + 8, y1), FRAME, 5)
    d.line((x1 - 8, y2), (x2 + 8, y2), FRAME, 5)


def pulley(d, p, r=5.5):
    d.circle(p, r, fill=NAVY3, stroke=GOLD, w=2.4)


def cable(d, a, b):
    d.line(a, b, GOLD2, 2.2, dash="3 3")


def pad_rect(d, x, y, w, h, rx=5, rot=0, ox=None, oy=None):
    d.rect(x, y, w, h, rx=rx, fill=NAVY3, stroke=PAD, sw=2.4, rot=rot, ox=ox, oy=oy)


def ground(d, y=184, x1=28, x2=172):
    d.line((x1, y), (x2, y), FRAME, 3, opacity=0.55)


def person_side(d, head_p, sh, hip, arms, legs, feet=None, far=1):
    """arms/legs lists, far limb first in the list when far=1."""
    if len(arms) > 1:
        limb(d, arms[far], opacity=0.42)
    if len(legs) > 1:
        limb(d, legs[far], opacity=0.42)
        if feet and len(feet) > far:
            foot(d, feet[far][0], feet[far][1], opacity=0.42)
    torso(d, sh, hip)
    head(d, head_p)
    near = 0 if far == 1 else 1
    if legs:
        limb(d, legs[near] if len(legs) > 1 else legs[0])
        if feet:
            ft = feet[near] if len(feet) > 1 else feet[0]
            foot(d, ft[0], ft[1])
    if arms:
        limb(d, arms[near] if len(arms) > 1 else arms[0])


def person_front(d, hd, sh_l, sh_r, hip, arms, legs, feet=None):
    """arms: [left chain, right chain]. legs: [left, right]."""
    d.line(sh_l, sh_r, WHITE, 7.2)
    mid_sh = mid(sh_l, sh_r)
    torso(d, mid_sh, hip)
    head(d, hd)
    for i, chain in enumerate(legs):
        limb(d, chain)
        if feet and i < len(feet):
            foot(d, feet[i][0], feet[i][1])
    for chain in arms:
        limb(d, chain)


# --- Day 1 Chest ---------------------------------------------------------

def incline_db_press(d):
    # feet on the floor, back on the incline, mid-press
    ground(d)
    seat = (78, 142)
    bench(d, seat, length=88, angle=-36, thick=11)
    hip, sh = (86, 130), (124, 100)
    hd = polar(sh, -40, 24)
    el, wr = (148, 92), (158, 70)
    el_f, wr_f = (138, 98), (152, 78)
    kn, an = (70, 160), (54, 178)
    kn_f, an_f = (78, 162), (62, 178)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 190), (an_f, 190)],
    )
    dumbbell(d, wr, deg=-20)
    dumbbell(d, wr_f, deg=-18)


def chest_focused_dips(d):
    ground(d)
    d.line((40, 78), (160, 78), FRAME, 7)
    d.line((52, 78), (52, 178), FRAME, 5)
    d.line((148, 78), (148, 178), FRAME, 5)
    sh, hip, hd = (100, 82), (118, 118), (88, 62)
    el, wr = (78, 110), (100, 80)
    el_f, wr_f = (86, 112), (108, 80)
    kn, an = (124, 150), (118, 176)
    kn_f, an_f = (132, 148), (128, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 80), (an_f, 80)],
    )


def seated_cable_fly(d):
    ground(d, y=186)
    d.line((28, 24), (28, 184), FRAME, 6)
    d.line((172, 24), (172, 184), FRAME, 6)
    d.line((22, 24), (34, 24), FRAME, 5)
    d.line((166, 24), (178, 24), FRAME, 5)
    pulley(d, (28, 70))
    pulley(d, (172, 70))
    pad_rect(d, 78, 128, 44, 12, rx=4)
    d.line((88, 140), (88, 178), FRAME, 4.5)
    d.line((112, 140), (112, 178), FRAME, 4.5)
    hd, sh_l, sh_r, hip = (100, 58), (80, 82), (120, 82), (100, 124)
    el_l, wr_l = (58, 94), (38, 88)
    el_r, wr_r = (142, 94), (162, 88)
    kn_l, an_l = (86, 156), (80, 180)
    kn_r, an_r = (114, 156), (120, 180)
    cable(d, (28, 70), wr_l)
    cable(d, (172, 70), wr_r)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )
    d.circle(wr_l, 4.2, fill=NAVY3, stroke=GOLD, w=2)
    d.circle(wr_r, 4.2, fill=NAVY3, stroke=GOLD, w=2)


def hammer_plate_press_flat(d):
    # side view: seated chest-press machine, pressing handles forward
    ground(d)
    # seat and back
    pad_rect(d, 40, 112, 36, 11, rx=4)
    pad_rect(d, 38, 58, 12, 62, rx=4)
    d.line((48, 123), (48, 176), FRAME, 5)
    d.line((70, 123), (64, 176), FRAME, 5)
    # machine arm / pivot in front
    d.line((118, 40), (118, 176), FRAME, 5)
    d.line((110, 40), (126, 40), FRAME, 5)
    # plate horn
    d.line((118, 70), (150, 62), GOLD, 4)
    d.circle((154, 60), 14, fill=NAVY3, stroke=GOLD, w=2.8)
    d.circle((154, 60), 8, fill="none", stroke=GOLD2, w=1.6)
    hd, sh, hip = (58, 48), (64, 72), (62, 112)
    el, wr = (96, 86), (126, 88)
    el_f, wr_f = (92, 78), (124, 80)
    kn, an = (96, 148), (112, 176)
    kn_f, an_f = (90, 150), (104, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )
    # handles
    d.line((122, 84), (134, 84), GOLD, 4)
    d.line((122, 76), (134, 76), GOLD, 4)


def incline_smith_press(d):
    uprights(d, 30, 170, 20, 180)
    ground(d)
    seat = (78, 146)
    bench(d, seat, length=86, angle=-36, thick=11)
    # feet on the floor, back on the pad, bar over mid-chest
    hip, sh = (86, 134), (124, 104)
    hd = polar(sh, -40, 24)
    wr, wr_f = (112, 64), (140, 64)
    el, el_f = (114, 88), (138, 88)
    kn, an = (70, 162), (54, 178)
    kn_f, an_f = (78, 164), (62, 178)
    barbell(d, (22, 62), (178, 62), plate_r=10, thick=5)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 190), (an_f, 190)],
    )


def press_ups_torso_elevated(d):
    ground(d)
    # elevated box / bench for hands
    d.rect(28, 118, 58, 28, rx=4, fill=NAVY3, stroke=FRAME, sw=3)
    d.line((28, 146), (86, 146), PAD, 2)
    # body sloping down to feet on floor
    wr, wr_f = (48, 116), (62, 116)
    el, el_f = (62, 104), (74, 106)
    sh = (86, 96)
    hip = (128, 118)
    hd = (70, 86)
    kn, an = (148, 148), (160, 176)
    kn_f, an_f = (140, 150), (150, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


# --- Day 2 Legs ----------------------------------------------------------

def smith_bulgarian_split_squat(d):
    uprights(d, 30, 170, 20, 180)
    # rear bench for back foot
    d.rect(142, 128, 36, 16, rx=3, fill=NAVY3, stroke=FRAME, sw=3)
    d.line((150, 144), (150, 176), FRAME, 4)
    d.line((170, 144), (170, 176), FRAME, 4)
    # bar on shoulders
    barbell(d, (24, 70), (176, 70), plate_r=10, thick=5)
    hd, sh, hip = (86, 48), (90, 72), (94, 112)
    # front (near) leg bent in split squat, rear foot on bench
    kn, an = (78, 148), (64, 176)
    kn_f, an_f = (124, 136), (150, 126)
    el, wr = (108, 96), (112, 70)
    el_f, wr_f = (78, 96), (80, 70)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 10), (an_f, 0)],
    )


def pendulum_squat(d):
    ground(d)
    # pendulum pivot high behind, swinging back pad, foot platform
    pivot = (46, 36)
    d.circle(pivot, 7, fill=NAVY3, stroke=FRAME, w=3)
    # swinging arm
    d.line(pivot, (86, 150), FRAME, 6)
    # back pad on arm
    pad_rect(d, 70, 70, 14, 58, rx=6, rot=18, ox=77, oy=99)
    # platform
    d.rect(88, 150, 64, 10, rx=3, fill=NAVY3, stroke=GOLD, sw=2.4)
    d.line((96, 160), (96, 178), FRAME, 4)
    d.line((144, 160), (144, 178), FRAME, 4)
    # person in squat, back on pad, knees bent
    hd, sh, hip = (92, 52), (88, 76), (90, 116)
    kn, an = (124, 140), (130, 152)
    kn_f, an_f = (116, 142), (118, 152)
    el, wr = (112, 104), (108, 132)
    el_f, wr_f = (104, 102), (100, 128)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 0), (an_f, 0)],
    )


def seated_leg_curl(d):
    ground(d)
    # seat and back, slightly reclined
    pad_rect(d, 48, 96, 54, 12, rx=4)
    pad_rect(d, 40, 48, 12, 58, rx=4, rot=12, ox=46, oy=77)
    d.line((60, 108), (56, 176), FRAME, 5)
    d.line((90, 108), (92, 176), FRAME, 5)
    # thigh pad and ankle roller
    d.ellipse((112, 108), 10, 6, fill=NAVY3, stroke=PAD, w=2.2)
    d.circle((148, 150), 9, fill=NAVY3, stroke=GOLD, w=2.6)
    d.line((120, 108), (148, 148), FRAME, 3.5)
    hd, sh, hip = (52, 40), (58, 64), (78, 98)
    # thighs on seat, lower legs curling down
    kn, an = (118, 108), (146, 148)
    kn_f, an_f = (112, 110), (140, 150)
    el, wr = (84, 88), (102, 108)
    el_f, wr_f = (78, 86), (94, 106)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 100), (an_f, 100)],
    )


def leg_extension(d):
    ground(d)
    pad_rect(d, 48, 108, 50, 12, rx=4)
    pad_rect(d, 42, 52, 12, 64, rx=4)
    d.line((58, 120), (54, 176), FRAME, 5)
    d.line((86, 120), (90, 176), FRAME, 5)
    # shin pad, legs almost extended
    d.circle((158, 112), 9, fill=NAVY3, stroke=GOLD, w=2.6)
    d.line((118, 114), (158, 112), FRAME, 3.5)
    hd, sh, hip = (52, 40), (58, 64), (74, 108)
    kn, an = (118, 114), (158, 108)
    kn_f, an_f = (114, 118), (154, 114)
    el, wr = (86, 92), (102, 112)
    el_f, wr_f = (80, 90), (96, 110)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, -10), (an_f, -10)],
    )


def hip_thrust_machine(d):
    ground(d)
    # shoulder pad behind, hip pad, foot platform
    pad_rect(d, 36, 86, 16, 36, rx=6)
    d.line((44, 122), (44, 176), FRAME, 5)
    # hip pad
    d.ellipse((100, 96), 16, 8, fill=NAVY3, stroke=GOLD, w=2.6)
    d.line((100, 104), (100, 150), FRAME, 3.5)
    # foot platform
    d.rect(128, 150, 40, 9, rx=3, fill=NAVY3, stroke=FRAME, sw=2.5)
    d.line((136, 159), (136, 176), FRAME, 4)
    d.line((160, 159), (160, 176), FRAME, 4)
    # bridge: shoulders on pad, hips high
    hd, sh, hip = (32, 72), (52, 92), (100, 88)
    kn, an = (132, 128), (148, 150)
    kn_f, an_f = (126, 132), (140, 150)
    el, wr = (70, 114), (64, 136)
    el_f, wr_f = (62, 112), (56, 134)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


def leg_press_single(d):
    ground(d)
    # reclined seat ~40° and sled platform
    pad_rect(d, 36, 86, 58, 14, rx=5, rot=-40, ox=36, oy=100)
    d.line((50, 130), (44, 176), FRAME, 5)
    d.line((28, 110), (40, 176), FRAME, 4.5)
    # rails and platform
    d.line((90, 48), (170, 100), FRAME, 5)
    d.line((82, 62), (162, 114), FRAME, 5)
    d.rect(136, 78, 36, 28, rx=4, fill=NAVY3, stroke=GOLD, sw=2.6, rot=32, ox=154, oy=92)
    hd, sh, hip = (40, 70), (54, 90), (78, 122)
    # one working leg extended onto platform, other tucked
    kn, an = (118, 118), (154, 100)
    kn_f, an_f = (96, 148), (84, 164)
    el, wr = (70, 116), (64, 138)
    el_f, wr_f = (62, 114), (58, 136)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, -40), (an_f, 70)],
    )


def standing_calf_raise(d):
    # side view so the raised heel is obvious
    ground(d)
    d.rect(84, 168, 44, 10, rx=2, fill=NAVY3, stroke=GOLD, sw=2.4)
    # shoulder-pad machine
    d.line((92, 26), (92, 62), FRAME, 5)
    d.line((108, 26), (108, 62), FRAME, 5)
    d.line((84, 26), (116, 26), FRAME, 5)
    d.ellipse((100, 70), 14, 7, fill=NAVY3, stroke=PAD, w=2.2)
    hd, sh, hip = (100, 44), (100, 72), (102, 112)
    # straight legs, balls of feet on the block, heels clearly up
    kn, an = (106, 146), (112, 168)
    kn_f, an_f = (96, 146), (100, 168)
    el, wr = (118, 100), (116, 128)
    el_f, wr_f = (84, 100), (86, 128)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],  # toes forward on the block
    )
    # heels lifted above the block
    d.line(an, (102, 154), WHITE, 6.2)
    d.line(an_f, (90, 154), WHITE, 6.2, opacity=0.42)



# --- Day 3 Shoulders -----------------------------------------------------

def smith_shoulder_press(d):
    uprights(d, 34, 166, 20, 180)
    # seated bench
    pad_rect(d, 80, 128, 40, 12, rx=4)
    pad_rect(d, 78, 78, 12, 54, rx=4)
    d.line((90, 140), (86, 176), FRAME, 4.5)
    d.line((112, 140), (116, 176), FRAME, 4.5)
    barbell(d, (26, 52), (174, 52), plate_r=10, thick=5)
    hd, sh_l, sh_r, hip = (100, 68), (80, 90), (120, 90), (100, 128)
    # arms pressing up, hands on bar
    el_l, wr_l = (70, 78), (74, 54)
    el_r, wr_r = (130, 78), (126, 54)
    kn_l, an_l = (86, 156), (80, 176)
    kn_r, an_r = (114, 156), (120, 176)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )


def machine_lateral_raise(d):
    ground(d)
    pad_rect(d, 80, 126, 40, 12, rx=4)
    pad_rect(d, 90, 78, 20, 50, rx=5)
    d.line((90, 138), (86, 176), FRAME, 4.5)
    d.line((110, 138), (114, 176), FRAME, 4.5)
    # arm pads out to sides
    d.ellipse((48, 96), 12, 7, fill=NAVY3, stroke=GOLD, w=2.4)
    d.ellipse((152, 96), 12, 7, fill=NAVY3, stroke=GOLD, w=2.4)
    d.line((70, 90), (48, 96), FRAME, 3.5)
    d.line((130, 90), (152, 96), FRAME, 3.5)
    hd, sh_l, sh_r, hip = (100, 52), (80, 76), (120, 76), (100, 124)
    el_l, wr_l = (50, 92), (36, 88)
    el_r, wr_r = (150, 92), (164, 88)
    kn_l, an_l = (86, 156), (80, 176)
    kn_r, an_r = (114, 156), (120, 176)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )


def standing_reverse_cable_fly(d):
    # side-3/4: slight hinge, arms opening backward (rear delts)
    ground(d)
    d.line((28, 24), (28, 184), FRAME, 6)
    d.line((172, 24), (172, 184), FRAME, 6)
    pulley(d, (28, 70))
    pulley(d, (172, 96))
    hd, sh, hip = (86, 52), (96, 74), (112, 116)
    # near arm reaching back; far arm reaching forward-out to the other cable
    el, wr = (128, 86), (158, 96)
    el_f, wr_f = (70, 86), (42, 74)
    kn, an = (104, 150), (96, 176)
    kn_f, an_f = (124, 150), (132, 176)
    cable(d, (172, 96), wr)
    cable(d, (28, 70), wr_f)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 10), (an_f, 10)],
    )
    d.circle(wr, 4.2, fill=NAVY3, stroke=GOLD, w=2)
    d.circle(wr_f, 4.2, fill=NAVY3, stroke=GOLD, w=2)


def chest_supported_db_lateral_raise(d):
    ground(d)
    # chest on an incline, arms raised out to both sides (T-shape)
    seat = (132, 164)
    bench(d, seat, length=104, angle=-142, thick=12)
    hip, sh, hd = (118, 140), (80, 100), (62, 84)
    # arms perpendicular to the torso
    el_l, wr_l = polar(sh, -48, 28), None
    wr_l = polar(el_l, -42, 24)
    el_r, wr_r = polar(sh, 128, 28), None
    wr_r = polar(el_r, 134, 24)
    kn, an = (142, 158), (162, 176)
    kn_f, an_f = (132, 160), (150, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el_l, wr_l), (sh, el_r, wr_r)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )
    dumbbell(d, wr_l, deg=-40)
    dumbbell(d, wr_r, deg=40)


def seated_db_shoulder_press(d):
    ground(d)
    pad_rect(d, 80, 128, 40, 12, rx=4)
    pad_rect(d, 90, 78, 20, 52, rx=5)
    d.line((90, 140), (86, 176), FRAME, 4.5)
    d.line((110, 140), (114, 176), FRAME, 4.5)
    hd, sh_l, sh_r, hip = (100, 56), (80, 80), (120, 80), (100, 126)
    el_l, wr_l = (66, 68), (74, 46)
    el_r, wr_r = (134, 68), (126, 46)
    kn_l, an_l = (86, 156), (80, 176)
    kn_r, an_r = (114, 156), (120, 176)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )
    dumbbell(d, wr_l, deg=90, scale=0.95)
    dumbbell(d, wr_r, deg=90, scale=0.95)


def reverse_pec_deck(d):
    ground(d)
    # chest pad facing us? Person faces the pad (away from us slightly) or
    # we see them from the side. 3/4 from front: vertical chest pad, arms back.
    pad_rect(d, 88, 70, 24, 50, rx=6)
    pad_rect(d, 80, 126, 40, 12, rx=4)
    d.line((90, 138), (86, 176), FRAME, 4.5)
    d.line((110, 138), (114, 176), FRAME, 4.5)
    # machine arms behind
    d.ellipse((40, 92), 11, 7, fill=NAVY3, stroke=GOLD, w=2.4)
    d.ellipse((160, 92), 11, 7, fill=NAVY3, stroke=GOLD, w=2.4)
    hd, sh_l, sh_r, hip = (100, 50), (82, 74), (118, 74), (100, 124)
    el_l, wr_l = (52, 86), (36, 90)
    el_r, wr_r = (148, 86), (164, 90)
    kn_l, an_l = (86, 156), (80, 176)
    kn_r, an_r = (114, 156), (120, 176)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )


def db_bent_over_rear_delt_fly(d):
    ground(d)
    # bent over ~90°, arms out to sides with DBs — use a 3/4-front of the hinge
    # Side view is clearer for the hinge; show near arm out to the side (toward
    # viewer) and far arm out the back.
    hd, sh, hip = (128, 78), (110, 92), (90, 118)
    # flat back
    el, wr = (110, 130), (108, 154)  # near arm abducted down-ish... 
    # For rear delt fly side view, the arms go left/right so they stack.
    # Better front-from-behind, torso horizontal:
    # I'll use a high-angle-ish front: head closer to top, back flat, arms wide.
    # Redraw as "behind/above" front of a hinged body:
    # Actually keep side view with both arms slightly offset and DBs visible,
    # elbows slightly bent, arms away from torso (perpendicular to back).
    el, wr = (86, 122), (70, 140)
    el_f, wr_f = (132, 108), (148, 122)
    kn, an = (78, 152), (70, 176)
    kn_f, an_f = (100, 152), (108, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 10), (an_f, 10)],
    )
    dumbbell(d, wr, deg=20)
    dumbbell(d, wr_f, deg=20)


# --- Day 4 Back ----------------------------------------------------------

def bb_bent_over_row(d):
    ground(d)
    # mid-row: flat back, elbows bent, bar pulled to the hip
    hd, sh, hip = (140, 64), (122, 82), (94, 114)
    el, wr = (118, 108), (106, 116)
    el_f, wr_f = (110, 104), (98, 114)
    kn, an = (80, 150), (66, 176)
    kn_f, an_f = (108, 150), (118, 176)
    barbell(d, (48, 118), (160, 118), plate_r=13, thick=5.2)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


def wide_grip_pull_up(d):
    # high bar
    d.line((24, 36), (176, 36), FRAME, 7)
    d.line((32, 36), (32, 70), FRAME, 4)
    d.line((168, 36), (168, 70), FRAME, 4)
    hd, sh_l, sh_r, hip = (100, 64), (74, 82), (126, 82), (100, 126)
    # wide hands on bar, mid-pull (elbows down/out)
    el_l, wr_l = (50, 70), (40, 38)
    el_r, wr_r = (150, 70), (160, 38)
    kn_l, an_l = (88, 154), (84, 176)
    kn_r, an_r = (112, 154), (116, 176)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 90), (an_r, 90)],
    )


def lat_pulldown_wide(d):
    ground(d)
    d.line((40, 20), (160, 20), FRAME, 6)
    d.line((46, 20), (46, 70), FRAME, 5)
    d.line((154, 20), (154, 70), FRAME, 5)
    pulley(d, (100, 22))
    pad_rect(d, 78, 132, 44, 12, rx=4)
    d.ellipse((82, 126), 12, 6, fill=NAVY3, stroke=PAD, w=2.2)
    d.ellipse((118, 126), 12, 6, fill=NAVY3, stroke=PAD, w=2.2)
    d.line((88, 144), (84, 176), FRAME, 4.5)
    d.line((112, 144), (116, 176), FRAME, 4.5)
    # mid-rep: wide bar at the upper chest / chin
    handle_bar(d, (36, 96), (164, 96), w=5.2)
    d.line((100, 22), (100, 96), GOLD, 2.4)
    hd, sh_l, sh_r, hip = (100, 70), (76, 92), (124, 92), (100, 132)
    el_l, wr_l = (50, 104), (44, 96)
    el_r, wr_r = (150, 104), (156, 96)
    kn_l, an_l = (86, 158), (80, 176)
    kn_r, an_r = (114, 158), (120, 176)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )


def t_bar_row(d):
    ground(d)
    # landmine pivot on floor, bar angling up to hands, plates at far end near pivot? 
    # Typical T-bar: pivot at one end on floor, plates next to pivot, handles mid-bar.
    pivot = (46, 176)
    d.circle(pivot, 6, fill=NAVY3, stroke=FRAME, w=2.6)
    d.line(pivot, (150, 128), GOLD, 5.2)
    # plates near pivot
    d.circle((68, 166), 16, fill=NAVY3, stroke=GOLD, w=2.8)
    d.circle((68, 166), 10, fill="none", stroke=GOLD2, w=1.6)
    # handles
    d.line((118, 116), (140, 148), GOLD, 4)
    hd, sh, hip = (142, 72), (126, 88), (102, 118)
    el, wr = (122, 120), (128, 134)
    el_f, wr_f = (114, 118), (120, 132)
    kn, an = (86, 150), (74, 176)
    kn_f, an_f = (114, 150), (124, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


def rack_deadlift(d):
    ground(d)
    # pins just above the knee; start of the pull
    d.line((36, 20), (36, 180), FRAME, 6)
    d.line((164, 20), (164, 180), FRAME, 6)
    d.line((30, 20), (42, 20), FRAME, 5)
    d.line((158, 20), (170, 20), FRAME, 5)
    d.line((36, 136), (54, 136), FRAME, 5)
    d.line((146, 136), (164, 136), FRAME, 5)
    barbell(d, (32, 134), (168, 134), plate_r=16, thick=5.4)
    hd, sh, hip = (128, 58), (114, 80), (100, 108)
    el, wr = (108, 112), (102, 134)
    el_f, wr_f = (96, 110), (90, 134)
    kn, an = (92, 140), (76, 176)
    kn_f, an_f = (114, 140), (126, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


def single_arm_lat_pulldown(d):
    ground(d)
    d.line((40, 20), (160, 20), FRAME, 6)
    d.line((150, 20), (150, 70), FRAME, 5)
    pulley(d, (132, 22))
    pad_rect(d, 74, 128, 44, 12, rx=4)
    d.ellipse((82, 122), 12, 6, fill=NAVY3, stroke=PAD, w=2.2)
    d.ellipse((118, 122), 12, 6, fill=NAVY3, stroke=PAD, w=2.2)
    d.line((86, 140), (82, 176), FRAME, 4.5)
    d.line((110, 140), (114, 176), FRAME, 4.5)
    hd, sh_l, sh_r, hip = (96, 72), (76, 94), (118, 94), (98, 128)
    # right arm pulling a single handle down to upper chest
    el_r, wr_r = (136, 90), (128, 68)
    el_l, wr_l = (70, 122), (66, 146)
    kn_l, an_l = (84, 156), (78, 176)
    kn_r, an_r = (114, 156), (120, 176)
    cable(d, (132, 22), wr_r)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )
    d.circle(wr_r, 4.4, fill=NAVY3, stroke=GOLD, w=2.2)


def seated_cable_row_wide_neutral(d):
    ground(d)
    # row platform, foot plate, low pulley
    d.line((28, 168), (160, 168), FRAME, 5)
    d.rect(28, 128, 14, 44, rx=3, fill=NAVY3, stroke=FRAME, sw=2.5)
    pulley(d, (34, 150))
    pad_rect(d, 128, 132, 36, 12, rx=4)
    d.line((138, 144), (138, 168), FRAME, 4)
    d.line((154, 144), (154, 168), FRAME, 4)
    # wide neutral handle at belly
    d.line((84, 116), (84, 132), GOLD, 4)
    d.line((108, 116), (108, 132), GOLD, 4)
    d.line((84, 124), (108, 124), GOLD, 4)
    cable(d, (34, 150), (96, 124))
    hd, sh, hip = (154, 72), (142, 94), (140, 132)
    el, wr = (116, 114), (108, 124)
    el_f, wr_f = (118, 106), (108, 116)
    kn, an = (86, 148), (50, 150)
    kn_f, an_f = (92, 152), (56, 156)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 180), (an_f, 180)],
    )


# --- Day 5 Arms ----------------------------------------------------------

def machine_preacher_curl(d):
    ground(d)
    # sloped preacher pad, seat, machine lever
    pad_rect(d, 78, 96, 54, 14, rx=5, rot=-28, ox=78, oy=103)
    pad_rect(d, 46, 132, 36, 12, rx=4)
    d.line((58, 144), (52, 176), FRAME, 4.5)
    d.line((74, 144), (78, 176), FRAME, 4.5)
    # cam / handle
    d.path("M128 118 Q150 130 146 160", fill="none", stroke=FRAME, w=4)
    handle_bar(d, (118, 116), (142, 124), w=4.5)
    hd, sh, hip = (56, 64), (68, 86), (64, 130)
    # upper arms on pad, curling up
    el, wr = (110, 104), (126, 96)
    el_f, wr_f = (104, 108), (122, 102)
    kn, an = (96, 152), (108, 176)
    kn_f, an_f = (88, 154), (98, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


def close_grip_smith_press(d):
    uprights(d, 34, 166, 20, 180)
    # flat bench
    pad_rect(d, 60, 118, 80, 12, rx=4)
    d.line((74, 130), (70, 176), FRAME, 4.5)
    d.line((126, 130), (130, 176), FRAME, 4.5)
    # close-grip bar over mid-chest, elbows tucked
    barbell(d, (28, 92), (172, 92), plate_r=10, thick=5)
    # narrow hand marks
    d.circle((88, 92), 3.2, fill=GOLD2)
    d.circle((112, 92), 3.2, fill=GOLD2)
    hd, sh, hip = (126, 86), (108, 108), (86, 122)
    el, wr = (104, 128), (100, 94)
    el_f, wr_f = (96, 128), (92, 94)
    kn, an = (74, 148), (60, 176)
    kn_f, an_f = (100, 148), (112, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 10), (an_f, 10)],
    )


def single_arm_db_preacher(d):
    ground(d)
    pad_rect(d, 78, 96, 54, 14, rx=5, rot=-28, ox=78, oy=103)
    pad_rect(d, 46, 132, 36, 12, rx=4)
    d.line((58, 144), (52, 176), FRAME, 4.5)
    d.line((74, 144), (78, 176), FRAME, 4.5)
    hd, sh, hip = (56, 64), (68, 86), (64, 130)
    # working arm curls DB; far arm rests
    el, wr = (110, 104), (128, 90)
    el_f, wr_f = (82, 118), (78, 138)
    kn, an = (96, 152), (108, 176)
    kn_f, an_f = (88, 154), (98, 176)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )
    dumbbell(d, wr, deg=-20)


def cable_tricep_crossover(d):
    ground(d)
    d.line((28, 22), (28, 184), FRAME, 6)
    d.line((172, 22), (172, 184), FRAME, 6)
    d.line((22, 22), (34, 22), FRAME, 5)
    d.line((166, 22), (178, 22), FRAME, 5)
    pulley(d, (28, 28))
    pulley(d, (172, 28))
    hd, sh_l, sh_r, hip = (100, 64), (80, 88), (120, 88), (100, 128)
    # elbows high-out, hands down and slightly in (extension)
    el_l, wr_l = (58, 80), (72, 118)
    el_r, wr_r = (142, 80), (128, 118)
    kn_l, an_l = (88, 154), (82, 176)
    kn_r, an_r = (112, 154), (118, 176)
    cable(d, (28, 28), el_l)
    cable(d, (172, 28), el_r)
    # short cable to hands
    cable(d, el_l, wr_l)
    cable(d, el_r, wr_r)
    person_front(
        d, hd, sh_l, sh_r, hip,
        arms=[(sh_l, el_l, wr_l), (sh_r, el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )
    d.circle(wr_l, 4.2, fill=NAVY3, stroke=GOLD, w=2)
    d.circle(wr_r, 4.2, fill=NAVY3, stroke=GOLD, w=2)


def incline_db_hammer_curl(d):
    ground(d)
    seat = (58, 150)
    bench(d, seat, length=90, angle=-32, thick=11)
    hip, sh = (72, 136), (108, 110)
    hd = polar(sh, -50, 22)
    kn, an = (88, 162), (118, 176)
    kn_f, an_f = (80, 166), (108, 178)
    # arms hanging, mid hammer curl (forearms up, neutral)
    el, wr = (122, 140), (118, 112)
    el_f, wr_f = (108, 144), (104, 116)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 10), (an_f, 10)],
    )
    # vertical DBs (hammer / neutral)
    dumbbell(d, wr, deg=90, scale=0.95)
    dumbbell(d, wr_f, deg=90, scale=0.95)


def single_arm_db_tricep_ext_incline(d):
    ground(d)
    seat = (58, 150)
    bench(d, seat, length=90, angle=-32, thick=11)
    hip, sh = (74, 136), (114, 108)
    hd = polar(sh, -50, 22)
    kn, an = (88, 162), (118, 176)
    kn_f, an_f = (80, 166), (108, 178)
    # single-arm incline extension: upper arm fixed up, elbow bent,
    # DB lowering toward the head (mid-rep)
    el, wr = (134, 86), (122, 68)
    el_f, wr_f = (100, 128), (92, 146)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 10), (an_f, 10)],
    )
    dumbbell(d, wr, deg=-10)


def overhead_rope_tricep_extension(d):
    ground(d)
    d.line((40, 20), (40, 180), FRAME, 6)
    pulley(d, (40, 36))
    # person facing away from low-or-high pulley, rope overhead
    # typically: pulley behind, rope up and over, hands above/in front of head
    hd, sh, hip = (118, 50), (112, 74), (108, 116)
    # elbows high, forearms up, rope ends in hands
    el, wr = (128, 62), (126, 40)
    el_f, wr_f = (100, 64), (98, 42)
    kn, an = (100, 148), (90, 176)
    kn_f, an_f = (120, 148), (128, 176)
    # rope
    cable(d, (40, 36), (80, 28))
    d.line((80, 28), (112, 34), GOLD, 3)
    d.line((112, 34), wr, GOLD, 3)
    d.line((112, 34), wr_f, GOLD, 3)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )


def standing_curls_21s(d):
    ground(d)
    hd, sh, hip = (100, 40), (100, 66), (100, 112)
    # mid curl, bar at waist/chest mid-range
    el_l, wr_l = (76, 92), (70, 70)
    el_r, wr_r = (124, 92), (130, 70)
    kn_l, an_l = (88, 148), (82, 176)
    kn_r, an_r = (112, 148), (118, 176)
    barbell(d, (48, 70), (152, 70), plate_r=11, thick=5)
    person_front(
        d, hd, (80, 66), (120, 66), hip,
        arms=[((80, 66), el_l, wr_l), ((120, 66), el_r, wr_r)],
        legs=[(hip, kn_l, an_l), (hip, kn_r, an_r)],
        feet=[(an_l, 100), (an_r, 80)],
    )


def tricep_rope_extension(d):
    ground(d)
    d.line((40, 20), (40, 180), FRAME, 6)
    d.line((34, 20), (80, 20), FRAME, 5)
    pulley(d, (64, 22))
    hd, sh, hip = (118, 48), (110, 72), (108, 114)
    # elbows pinned at sides, forearms down, rope split
    el, wr = (124, 96), (132, 122)
    el_f, wr_f = (98, 96), (90, 122)
    kn, an = (100, 148), (90, 176)
    kn_f, an_f = (120, 148), (128, 176)
    cable(d, (64, 22), (110, 80))
    # rope split
    d.line((110, 80), wr, GOLD, 3)
    d.line((110, 80), wr_f, GOLD, 3)
    person_side(
        d, hd, sh, hip,
        arms=[(sh, el, wr), (sh, el_f, wr_f)],
        legs=[(hip, kn, an), (hip, kn_f, an_f)],
        feet=[(an, 8), (an_f, 8)],
    )
    d.circle(wr, 3.6, fill=GOLD)
    d.circle(wr_f, 3.6, fill=GOLD)


FORMS = [
    ("incline-db-press", "Incline DB Press", incline_db_press),
    ("chest-focused-dips", "Chest Focused Dips", chest_focused_dips),
    ("seated-cable-fly", "Seated Cable Fly", seated_cable_fly),
    ("hammer-plate-press-flat", "Hammer Plate Press (Flat)", hammer_plate_press_flat),
    ("incline-smith-press", "Incline Smith Machine Press", incline_smith_press),
    ("press-ups-torso-elevated", "Press Ups - Torso Elevated", press_ups_torso_elevated),
    ("smith-bulgarian-split-squat", "Smith Machine Bulgarian Split Squat", smith_bulgarian_split_squat),
    ("pendulum-squat", "Pendulum Squat", pendulum_squat),
    ("seated-leg-curl", "Seated Leg Curl", seated_leg_curl),
    ("leg-extension", "Leg Extension", leg_extension),
    ("hip-thrust-machine", "Hip Thrust Machine", hip_thrust_machine),
    ("leg-press-single", "Leg Press (Single Leg)", leg_press_single),
    ("standing-calf-raise", "Standing Calf Raise", standing_calf_raise),
    ("smith-shoulder-press", "Smith Machine Shoulder Press", smith_shoulder_press),
    ("machine-lateral-raise", "Machine Lateral Raise", machine_lateral_raise),
    ("standing-reverse-cable-fly", "Standing Reverse Cable Fly", standing_reverse_cable_fly),
    ("chest-supported-db-lateral-raise", "Chest Supported DB Lateral Raise", chest_supported_db_lateral_raise),
    ("seated-db-shoulder-press", "Seated DB Shoulder Press", seated_db_shoulder_press),
    ("reverse-pec-deck", "Reverse Pec Deck", reverse_pec_deck),
    ("db-bent-over-rear-delt-fly", "DB Bent Over Rear Delt Fly", db_bent_over_rear_delt_fly),
    ("bb-bent-over-row", "BB Bent Over Row", bb_bent_over_row),
    ("wide-grip-pull-up", "Wide Grip Pull Up", wide_grip_pull_up),
    ("lat-pulldown-wide", "Lat Pulldown (Wide Grip)", lat_pulldown_wide),
    ("t-bar-row", "T-Bar Row", t_bar_row),
    ("rack-deadlift", "Rack Deadlift", rack_deadlift),
    ("single-arm-lat-pulldown", "Single Arm Lat Pulldown", single_arm_lat_pulldown),
    ("seated-cable-row-wide-neutral", "Seated Cable Row - Wide Neutral Grip", seated_cable_row_wide_neutral),
    ("machine-preacher-curl", "Machine Preacher Curl", machine_preacher_curl),
    ("close-grip-smith-press", "Close Grip BB Press (Smith Machine)", close_grip_smith_press),
    ("single-arm-db-preacher", "Single Arm DB Preacher Curls", single_arm_db_preacher),
    ("cable-tricep-crossover", "Cable Tricep Crossover", cable_tricep_crossover),
    ("incline-db-hammer-curl", "Incline DB Hammer Curl", incline_db_hammer_curl),
    ("single-arm-db-tricep-ext-incline", "Single Arm DB Tricep Ext (Incline)", single_arm_db_tricep_ext_incline),
    ("overhead-rope-tricep-extension", "Overhead Rope Tricep Extension", overhead_rope_tricep_extension),
    ("standing-curls-21s", "Standing Curls - 21s", standing_curls_21s),
    ("tricep-rope-extension", "Tricep Rope Extension", tricep_rope_extension),
]


def write_all():
    for slug, _name, fn in FORMS:
        d = D()
        fn(d)
        (OUT / f"{slug}.svg").write_text(d.svg())
    print(f"wrote {len(FORMS)} svgs to {OUT}")


if __name__ == "__main__":
    write_all()
