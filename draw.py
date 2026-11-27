#!/usr/bin/env python3
"""Front page for Friday 27 November 2026, drawn from the verified brief.

Fresh implementation for this entry only. Layout: masthead, lead story
with a schematic Gulf panel, four supporting cards, dark ticker strip.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
EDGE = 24
PAPER = (248, 245, 236)
INK = (20, 20, 20)
CRIMSON = (171, 26, 26)
DEEP = (15, 33, 62)
MUTED = (98, 98, 94)
LINE = (178, 173, 163)
WATER = (198, 224, 236)
SAND = (234, 216, 178)
WHITE = (255, 255, 255)

REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def split_lines(canvas, text, face, width):
    """Break text into lines that fit width, measured in pixels."""
    out = []
    current = ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if canvas.textlength(candidate, font=face) <= width:
            current = candidate
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


class FrontPage:
    def __init__(self):
        self.sheet = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
        self.pen = ImageDraw.Draw(self.sheet)

    def centred(self, y, text, face, colour):
        span = self.pen.textlength(text, font=face)
        self.pen.text(((PAGE_W - span) / 2, y), text, font=face, fill=colour)

    def rule(self, y, colour=LINE, thick=1):
        self.pen.line([(EDGE, y), (PAGE_W - EDGE, y)], fill=colour, width=thick)

    def write_block(self, x, y, width, text, face, colour=INK, gap=5):
        for line in split_lines(self.pen, text, face, width):
            self.pen.text((x, y), line, font=face, fill=colour)
            y += face.size + gap
        return y

    def masthead(self):
        self.centred(12, "THE WORLD", load(BOLD, 66), DEEP)
        self.centred(90, "FRIDAY 27 NOVEMBER 2026", load(BOLD, 21), CRIMSON)
        self.centred(120, "ONE PAGE  •  THE DAY'S NEWS, DRAWN",
                     load(REG, 13), MUTED)
        self.rule(144, DEEP, 3)
        self.rule(150, LINE, 1)

    def lead_headline(self):
        self.pen.text((EDGE, 162), "LEAD — THE GULF WAR WIDENS",
                      font=load(BOLD, 13), fill=CRIMSON)
        y = 184
        for line in ("GULF WAR WIDENS:",
                     "KUWAIT HIT, REFINERY STRUCK IN JAZAN"):
            self.pen.text((EDGE, y), line, font=load(BOLD, 40), fill=INK)
            y += 48

    def lead_body(self):
        x, w = EDGE, 512
        y = 294
        y = self.write_block(x, y, w,
            "A drone attack blamed on Iran by Kuwait and Italy — denied by "
            "Tehran — hit a Kuwaiti air-defence site on Thursday, killing "
            "two Italian technicians servicing a Skyguard radar antenna. "
            "A Pakistani worker and a Kuwaiti army captain were hurt.",
            load(REG, 14), gap=4)
        y += 6
        y = self.write_block(x, y, w,
            "Hours later a projectile hit Aramco's Jazan refinery in "
            "south-west Saudi Arabia: one Nepali worker was killed and "
            "several hurt; the fire was brought under control and part of "
            "the plant was shut. Riyadh confirmed the attack but named no "
            "culprit; the Saudi-led coalition blamed the Houthis.",
            load(REG, 14), gap=4)
        y += 6
        self.write_block(x, y, w,
            "Brent crude rose to about $96.61 a barrel on Friday, its "
            "highest since 6 November.",
            load(BOLD, 15), colour=DEEP, gap=5)

    def gulf_panel(self):
        x, y, w, h = 560, 294, 440, 234
        self.pen.rectangle([x, y, x + w, y + h], fill=WATER,
                           outline=LINE, width=1)
        self.pen.text((x + 10, y + 8), "THE GULF — SCHEMATIC MAP",
                      font=load(BOLD, 13), fill=DEEP)
        coast = [(x + 60, y + 48), (x + 180, y + 42), (x + 205, y + 78),
                 (x + 175, y + 118), (x + 145, y + 148), (x + 110, y + 118),
                 (x + 80, y + 88), (x + 55, y + 66)]
        self.pen.polygon(coast, fill=SAND, outline=(150, 130, 95))
        num_face = load(BOLD, 11)
        leg_face = load(REG, 12)

        def marker(px, py, label, colour=CRIMSON):
            self.pen.ellipse([px - 9, py - 9, px + 9, py + 9],
                             fill=colour, outline=WHITE)
            span = self.pen.textlength(label, font=num_face)
            self.pen.text((px - span / 2, py - 8), label,
                          font=num_face, fill=WHITE)

        marker(x + 185, y + 56, "1")
        marker(x + 200, y + 82, "2")
        marker(x + 118, y + 138, "3")
        marker(x + 212, y + 58, "4", DEEP)
        marker(x + 148, y + 150, "5", (120, 90, 20))
        key = [
            ("1", "KUWAIT — drone hit; 2 Italian technicians killed"),
            ("2", "RAS TANURA — smoke seen; damage unconfirmed"),
            ("3", "JAZAN — refinery hit; 1 Nepali worker killed"),
            ("4", "HORMUZ — tanker claim unverified"),
            ("5", "HODEIDAH — launch site hit (coalition claim)"),
        ]
        ly = y + 160
        for num, text in key:
            self.pen.text((x + 12, ly), num + ".", font=leg_face, fill=CRIMSON)
            self.pen.text((x + 28, ly), text, font=leg_face, fill=INK)
            ly += 13

    def story_card(self, x, y, w, h, tag, headline, body):
        self.pen.rectangle([x, y, x + w, y + h], fill=WHITE,
                           outline=LINE, width=1)
        self.pen.rectangle([x, y, x + w, y + 5], fill=CRIMSON)
        cx, cy = x + 14, y + 16
        self.pen.text((cx, cy), tag, font=load(BOLD, 12), fill=CRIMSON)
        cy += 20
        cy = self.write_block(cx, cy, w - 28, headline,
                              load(BOLD, 19), gap=3)
        cy += 4
        self.write_block(cx, cy, w - 28, body, load(REG, 14), gap=4)

    def grid(self):
        top = 540
        cw, ch = 476, 176
        left, right = EDGE, EDGE + cw + 24
        self.story_card(left, top, cw, ch, "ASIA — INDUSTRY",
            "BANGKOK REFINERY BLAST: 9 HURT",
            "Blast and fire at Bangchak's Phra Khanong refinery "
            "(120,000 barrels a day) on Thursday. Nine injured, three "
            "critically; all units shut. Cause under investigation. "
            "An industrial accident — not linked to the Gulf war.")
        self.story_card(right, top, cw, ch, "MARKETS",
            "CHINA STOCKS RALLY ON STATE SUPPORT",
            "Beijing pledged support for capital markets: Shanghai "
            "+3.7%, CSI 300 +3%, STAR 50 +12%. Nikkei +2.1% to 58,711; "
            "KOSPI +4.3%; STOXX 600 +1.8%.")
        bottom = top + ch + 16
        self.story_card(left, bottom, cw, ch, "EUROPE",
            "ECB PICK, EU BUDGET DEADLOCK",
            "Spain's Pablo Hernández de Cos was chosen as the next ECB "
            "president, succeeding Christine Lagarde. EU leaders ended "
            "the Brussels summit with no deal on the 2028–2034 budget; "
            "a €45bn Ukraine loan remains stalled.")
        self.story_card(right, bottom, cw, ch, "TECH",
            "NVIDIA HALTS SERVER SHIPMENTS TO S.E. ASIA",
            "Nvidia stopped shipping servers containing its chips to "
            "Malaysia, Singapore, Thailand and Indonesia, the Financial "
            "Times reported.")

    def ticker(self):
        y = 924
        self.pen.rectangle([0, y, PAGE_W, PAGE_H], fill=DEEP)
        self.pen.text((EDGE, y + 14),
            "BRENT $96.61  •  ZELENSKYY WARNS OF NEW STRIKES ON UKRAINE POWER GRID  •  EBOLA IN CONGO PASSES 12,000 CASES",
            font=load(BOLD, 13), fill=WHITE)
        self.pen.text((EDGE, y + 42),
            "GUKESH–SINDAROV DRAW GAME 3  •  800,000+ U.S. HOMES WITHOUT POWER  •  KIM JONG UN VOWS TO EXPAND NUCLEAR PROGRAMME",
            font=load(REG, 13), fill=(200, 210, 225))
        self.pen.text((EDGE, y + 70),
            "Sources: Reuters, CNN, WSJ, AP, Financial Times, Xinhua — 27 November 2026",
            font=load(REG, 11), fill=(150, 165, 190))

    def draw(self):
        self.masthead()
        self.lead_headline()
        self.lead_body()
        self.gulf_panel()
        self.grid()
        self.ticker()
        self.sheet.save(TARGET, format="PNG", optimize=True)
        print("saved", TARGET)


if __name__ == "__main__":
    FrontPage().draw()
