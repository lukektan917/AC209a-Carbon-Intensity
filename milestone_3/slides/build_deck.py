"""Build the Milestone 3 deck from the team's Google Slides template, in the Milestone 2 deck's style.

Slides are cloned from the template's own cover, agenda, section divider, black statement slide and white
content slide, so fonts, photos, header and footer match Milestone 2. Graphics come from make_graphics.py.
Every number is from Team_100_Milestone_3.ipynb.

    python make_graphics.py && python build_deck.py
"""
import copy
from io import BytesIO
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
TEMPLATE = ROOT / "amy/slides/template/Group 100 Slides - template.pptx"
OUT = HERE.parent / "Team 100 Milestone 3 Slides.pptx"
FIG = HERE / "figures"

ORANGE, WHITE, INK, BODY = RGBColor(0xFF, 0xAB, 0x40), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x1A, 0x1A, 0x2E), RGBColor(0x33, 0x33, 0x33)
GREEN, CARD, EDGE, MUTED = RGBColor(0x1E, 0x7B, 0x4F), RGBColor(0xFA, 0xFA, 0xF7), RGBColor(0xD9, 0xD9, 0xD9), RGBColor(0x59, 0x59, 0x59)
TERRA = RGBColor(0xC8, 0x55, 0x3D)
FONT = "Google Sans"
DECK_NAME = "Predicting Low-Carbon Hours for Data-Center Computing"

# ----------------------------------------------------------------------------- content (titles = the takeaway)
SECTIONS = ["Executive Summary", "Project Question", "Exploratory Data Analysis", "Modelling Pipeline",
            "Baseline Results", "Next Steps & Questions"]

EXEC_SUMMARY = (
    [("Using only what is known the day before, a simple ridge model picks hours ", 0), ("27% cleaner", 1),
     (" than a random hour in Texas and ", 0), ("beats the fixed 10 a.m. rule.", 1)],
    [("In PJM the ridge has lower error but only ties a fixed 1 p.m. rule, and its picks are just 6% cleaner than a random hour.", 0)])
QUESTION = (
    [("Can a day-ahead forecast of hourly carbon intensity pick a ", 0), ("cleaner hour", 1),
     (" to run a flexible 1-hour job than a ", 0), ("simple rule", 1), (" can?", 0)],
    [("We study Texas (ERCOT) and PJM, tune on 2023 to 2025 with cross-validation, and test once on January to October 2026.", 0)])

EDA = [
    ("g_variance", "Timing can only use within-day swings, which are 41% of Texas's variation but just 13% of PJM's.",
     "So we judge models by the hours they pick, not only by their prediction error."),
    ("g_texas_dip", "Texas's midday dip deepens every year, so simply running at 10 a.m. already saves a lot.",
     "A 10 a.m. rule chosen from 2023 and 2024 data still captured 80% of the best possible saving in 2025."),
    ("g_pjm_shift", "PJM's cleanest hour moved from 2 a.m. to noon, so a fixed hour learned from old data fails.",
     "A 2 a.m. rule chosen from 2023 and 2024 data did worse than a random hour in 2025, so we refit on the latest data."),
    ("g_acf", "The same hour yesterday is the strongest signal we have a day ahead, especially in PJM.",
     "The correlation with the same hour yesterday is 0.57 in Texas but 0.86 in PJM, so weather forecasts should help most in Texas."),
    ("g_demand", "When more demand is forecast, power is dirtier, and this link is much stronger in PJM.",
     "We pair the demand forecast with the hour of day, because in Texas the midday sun breaks the link between demand and carbon."),
]
PIPELINE = [
    ("1", "Input", ["Milestone 2's cleaned table", "Texas and PJM, Dec 2022 – Oct 2026", "One row per local date × hour"]),
    ("2", "Features", ["Same hour yesterday, last week", "Yesterday's mean, solar, wind", "Tomorrow's demand forecast",
                       "Hour, month, weekend"]),
    ("3", "Validate", ["8 expanding-window folds, one quarter each (2024 – 25)", "Choose α by mean CV error",
                             "Refit on 2023 – 2025", "Test once: Jan – Oct 2026"]),
    ("4", "Fit", ["Standardise numbers; one-hot hour and month", "Scaler fit on training data only",
                  "One model per region"]),
    ("5", "Evaluate", ["Error: MAE vs persistence", "Scheduling: CO₂ of the hour picked",
                       "vs random, fixed hour, oracle", "Block bootstrap of test weeks"]),
]
CVSLIDE = ("g_cv_folds", "We tune every model on eight time-ordered folds, because a shuffled split would train on the future.",
           "A shuffled five-fold split would understate PJM's error by 9%, because it trains on hours that come after the ones it predicts.")
SCORE = ("g_score_day", "We judge a forecast by the actual CO₂ of the hour it chooses.",
         "We report the share of the best possible saving each rule captures; on this day the ridge captured all of it, and the 10 a.m. rule 43%.")
MODELS = [
    ("", "Mean", ["Training average, every hour", "Sanity floor"]),
    ("", "Climatology", ["Average for that month × hour", "What the calendar alone knows"]),
    ("", "Persistence", ["Same hour yesterday", "The error to beat"]),
    ("", "Fixed hour", ["Always the hour cleanest on average", "Texas 10 a.m., PJM 1 p.m.", "The schedule to beat"]),
    ("BASELINE", "Ridge", ["8 day-ahead features + hour and month dummies", "L2 penalty α = 100, chosen by time-series CV",
                                       "Interpretable coefficients"]),
]
RESULTS = [
    ("g_mae", "Our ridge baseline makes smaller errors than every simple rule in both grids.",
     "The ridge's error is 4% lower than copying yesterday in Texas and 12.5% lower in PJM, on the same 301 test days."),
    ("g_sched", "In Texas the ridge picks cleaner hours than a fixed 10 a.m. rule, but in PJM it only ties the rule.",
     "In Texas the ridge's picks beat the 10 a.m. rule in all 2,000 bootstrap resamples, but in PJM in only 70%, close to a coin flip."),
    ("g_season", "On summer days the ridge loses to simply copying yesterday, because each day looks like the last.",
     "Cross-validation shows the same summer weakness, so next we will let the weight on yesterday change with the season."),
]
MODEL_PLAN = [
    ["Model (course topic)", "What it adds here", "Tuned by CV"],
    ["Lasso / ridge with interactions", "Hour × yesterday, season × yesterday, hour × demand", "α; lasso vs ridge"],
    ["Polynomial / spline terms", "Smooth hour and demand effects, fewer parameters", "Degree, knots"],
    ["k-nearest neighbours (+ PCA)", "“Analog days”: average the k most similar past days", "k, weighting"],
    ["Logistic regression", "Is this hour among the day's 3 cleanest?", "C, class weights"],
    ["Decision tree → random forest", "Interactions learned automatically; importance", "Depth, leaf size, trees"],
    ["Gradient boosting", "Usually strongest on tabular data", "Learning rate, trees, depth"],
    ["Neural network (MLP)", "Predicts all 24 hours of tomorrow jointly", "Units, L2, early stopping"],
]
NEXT = [
    ("1", "Weather features", ["NOAA wind, cloud and temperature forecasts", "Texas's errors are weather-driven",
                               "Tested with and without, same folds"]),
    ("2", "Publication lag", ["Lag 48 in place of lag 24", "In case yesterday's data is late"]),
    ("3", "Longer jobs", ["Best 2 – 4 hour window", "Ranking within the day"]),
    ("4", "All 13 regions", ["Same pipeline and folds", "Where is timing worth it?"]),
]
QUESTIONS = ("Two questions for you.  ",
             "Is the share of the best possible saving the right headline metric? "
             "Should we go deeper on Texas and PJM, or extend to all 13 regions?")
APPENDIX = [
    ("a_coefs", "Yesterday's values drive Texas's forecast, while tomorrow's demand drives PJM's.",
     "Texas's wind-share interval crosses zero because wind share and yesterday's average move almost exactly opposite, so they split one effect."),
    ("a_besthour", "The cleanest hour of the day has moved to midday in both grids.",
     "Because a few midday hours are the cleanest on most days, we score the CO₂ saved rather than classification accuracy."),
]
BOOT = ("The ridge's cleaner picks in Texas and its lower error in PJM are both beyond chance.",
        [["Ridge minus …  (kg CO₂/MWh)", "Texas (ERCOT)", "PJM"],
         ["MAE − persistence MAE", "−1.6  [−4.4, +1.0]", "−2.2  [−3.4, −1.0]"],
         ["Picked hour − fixed-hour rule", "−4.8  [−6.8, −3.1]", "−0.3  [−1.6, +1.0]"],
         ["Picked hour − persistence's pick", "−2.9  [−5.3, −0.7]", "+0.1  [−1.7, +1.8]"],
         ["Share of resamples where ridge's picks beat the fixed rule", "100%", "70%"]],
        "Each interval comes from 2,000 resamples of week-long runs of 2026 test days, and a negative number means the ridge did better.")


# ----------------------------------------------------------------------------- slide helpers
def clone(prs, src):
    """Copy a template slide: background, shapes (pictures re-embedded), and hyperlinks."""
    s = prs.slides.add_slide(src.slide_layout)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    bg = src._element.cSld.bg
    if bg is not None:
        s._element.cSld.insert(0, copy.deepcopy(bg))
    for sh in src.shapes:
        if sh.shape_type == 13:
            s.shapes.add_picture(BytesIO(sh.image.blob), sh.left, sh.top, sh.width, sh.height)
            continue
        el = copy.deepcopy(sh._element)
        for node in el.iter():
            rid = node.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
            if rid and rid in src.part.rels:
                rel = src.part.rels[rid]
                new = s.part.relate_to(rel.target_ref, rel.reltype, is_external=rel.is_external)
                node.set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", new)
        s.shapes._spTree.append(el)
    return s


def find(slide, starts):
    return next(sh for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip().startswith(starts))


def set_text(shape, text):
    """Replace a text box's text, keeping its first run's formatting."""
    tf = shape.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    runs = p0.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def rich(tf, parts, size, base, bold_hi=True, align=PP_ALIGN.CENTER):
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    for text, hi in parts:
        r = p.add_run()
        r.text = text
        r.font.name, r.font.size = FONT, Pt(size)
        r.font.bold = bool(hi) and bold_hi
        r.font.color.rgb = ORANGE if hi else base


def textbox(slide, left, top, width, height, text, size, color, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(91425)
    rich(tf, [(text, 0)], size, color, align=align)
    for r in tf.paragraphs[0].runs:
        r.font.bold = bold
    return tb


def retarget_footer(slide):
    for sh in slide.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.text = r.text.replace("Milestone 2", "Milestone 3")


def page_number(slide, n, dark):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.left == 8711078 and sh.top == 4749200:
            set_text(sh, str(n))
            return
    tb = textbox(slide, Emu(8711078), Emu(4749200), Emu(472200), Emu(305400), str(n), 8, WHITE if dark else MUTED,
                 align=PP_ALIGN.RIGHT)
    tb.text_frame.margin_right = Emu(91425)


class Deck:
    def __init__(self):
        self.prs = Presentation(TEMPLATE)
        t = list(self.prs.slides)
        self.originals = t
        self.src = {"cover": t[1], "agenda": t[2], "divider": t[4], "statement": t[5], "content": t[9]}
        self.W, self.H = self.prs.slide_width, self.prs.slide_height
        self.section_page = {}
        self.dark = set()

    # -- slide types
    def cover(self):
        s = clone(self.prs, self.src["cover"])
        retarget_footer(s)
        for sh in s.shapes:
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    for r in para.runs:
                        r.text = r.text.replace("November 15, 2026", "December 2026")
        self.dark.add(s.slide_id)
        return s

    def agenda(self):
        s = clone(self.prs, self.src["agenda"])
        box = find(s, "Executive Summary")
        for p, name in zip(box.text_frame.paragraphs, SECTIONS):
            p.runs[0].text = name
            for r in p.runs[1:]:
                r.text = ""
        self.agenda_slide = s
        self.dark.add(s.slide_id)
        return s

    def divider(self, number, label):
        s = clone(self.prs, self.src["divider"])
        set_text(find(s, "Project Question"), label)
        set_text(next(sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip() == "1"), number)
        if number:
            self.section_page[label] = len(self.prs.slides)
        self.dark.add(s.slide_id)
        return s

    def statement(self, section, main, sub):
        s = clone(self.prs, self.src["statement"])
        retarget_footer(s)
        set_text(find(s, DECK_NAME), f"{DECK_NAME} | {section}")
        big, small = find(s, "Can the lowest"), find(s, "Using only")
        big.top, big.height = Emu(1450000), Emu(1700000)
        rich(big.text_frame, main, 22, WHITE)
        small.left, small.top, small.width, small.height = Emu(584175), Emu(3300000), Emu(7975650), Emu(700000)
        rich(small.text_frame, sub, 14, RGBColor(0xEE, 0xEE, 0xEE), align=PP_ALIGN.CENTER)
        self.dark.add(s.slide_id)
        return s

    def content(self, section, title):
        s = clone(self.prs, self.src["content"])
        for sh in list(s.shapes):                         # template guidance note and an empty text box
            if sh.has_text_frame and (sh.text_frame.text.startswith("Data - 1") or not sh.text_frame.text.strip()):
                sh._element.getparent().remove(sh._element)
        retarget_footer(s)
        set_text(find(s, DECK_NAME), f"{DECK_NAME} | {section}")
        t = find(s, "xxxx")
        t.height = Emu(700000)
        set_text(t, title)
        self.two_lines = len(title) > 66
        t.height = Emu(900000) if self.two_lines else Emu(700000)
        self.body_top = Inches(1.42 if self.two_lines else 1.1)
        return s

    def figure_slide(self, section, fig, title, takeaway):
        s = self.content(section, title)
        top = Inches(1.3 if self.two_lines else 0.98)
        bottom = Inches(4.14)
        pw, ph = Image.open(FIG / f"{fig}.png").size
        h = bottom - top
        w = int(h * pw / ph)
        if w > Inches(9.4):
            w = Inches(9.4)
            h = int(w * ph / pw)
        s.shapes.add_picture(str(FIG / f"{fig}.png"), (self.W - w) // 2, top, w, h)
        self.takeaway(s, takeaway)
        return s

    def takeaway(self, s, text):
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.3), Inches(4.25), Inches(0.05), Inches(0.44))
        bar.fill.solid()
        bar.fill.fore_color.rgb = ORANGE
        bar.line.fill.background()
        textbox(s, Inches(0.38), Inches(4.2), Inches(9.3), Inches(0.54), text, 12, INK, anchor=MSO_ANCHOR.MIDDLE)

    def cards(self, s, cards, top, height, arrows, highlight=None):
        n = len(cards)
        gap = Inches(0.42 if arrows else 0.16)
        left0 = Inches(0.3)
        w = int((self.W - 2 * left0 - gap * (n - 1)) / n)
        for i, (num, head, items) in enumerate(cards):
            x = left0 + i * (w + gap)
            card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, top, w, height)
            card.adjustments[0] = 0.04
            card.fill.solid()
            card.fill.fore_color.rgb = CARD
            card.line.color.rgb = TERRA if head == highlight else EDGE
            card.line.width = Pt(1.75 if head == highlight else 0.75)
            card.shadow.inherit = False
            pad = Inches(0.12)
            if num:
                textbox(s, x + pad, top + Inches(0.1), w - 2 * pad, Inches(0.25), num, 9,
                        TERRA if head == highlight else GREEN, bold=True)
            textbox(s, x + pad, top + Inches(0.32), w - 2 * pad, Inches(0.5), head, 13, INK, bold=True)
            ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x + pad + Emu(91425), top + Inches(0.8),
                                        x + w - pad - Emu(91425), top + Inches(0.8))
            ln.line.color.rgb = EDGE
            ln.line.width = Pt(0.75)
            body = s.shapes.add_textbox(x + pad, top + Inches(0.86), w - 2 * pad, height - Inches(0.95))
            tf = body.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = Emu(91425)
            for k, item in enumerate(items):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                p.space_after = Pt(6)
                r = p.add_run()
                r.text = item
                r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(10), BODY
            if arrows and i < n - 1:
                a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + w + Inches(0.1), top + height // 2 - Inches(0.08),
                                       Inches(0.22), Inches(0.16))
                a.fill.solid()
                a.fill.fore_color.rgb = GREEN
                a.line.fill.background()
                a.shadow.inherit = False

    def table_slide(self, section, title, rows, note, widths=(4.4, 2.4, 2.4), size=12, row_h=0.42, center=True):
        s = self.content(section, title)
        nr, nc = len(rows), len(rows[0])
        tbl = s.shapes.add_table(nr, nc, Inches(0.3), self.body_top, Inches(sum(widths)), Inches(row_h) * nr).table
        for j, wdt in enumerate(widths):
            tbl.columns[j].width = Inches(wdt)
        for i in range(nr):
            tbl.rows[i].height = Inches(row_h)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = tbl.cell(i, j)
                c.fill.solid()
                c.fill.fore_color.rgb = RGBColor(0xF2, 0xF2, 0xF2) if i == 0 else WHITE
                tf = c.text_frame
                rich(tf, [(val, 0)], size, INK, align=PP_ALIGN.CENTER if (j and center and nc == 3 and size == 12) else PP_ALIGN.LEFT)
                tf.margin_top = tf.margin_bottom = Emu(30000)
                for r in tf.paragraphs[0].runs:
                    r.font.bold = i == 0
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
        self.takeaway(s, note)
        return s

    # -- finish
    def finish(self):
        for sl in self.originals:                         # drop the template's own slides
            sid = next(x for x in self.prs.slides._sldIdLst if x.id == sl.slide_id)
            self.prs.part.drop_rel(sid.rId)
            self.prs.slides._sldIdLst.remove(sid)
        for n, s in enumerate(self.prs.slides, 1):
            page_number(s, n, s.slide_id in self.dark)
        pages = [str(self.section_page[x] - len(self.originals)) for x in SECTIONS]
        old = next(sh for sh in self.agenda_slide.shapes if sh.has_text_frame and sh.left == 7800567)
        old._element.getparent().remove(old._element)
        names = find(self.agenda_slide, SECTIONS[0])
        el = copy.deepcopy(names._element)
        self.agenda_slide.shapes._spTree.append(el)
        nums = self.agenda_slide.shapes[-1]
        nums.left, nums.width = Emu(8300000), Emu(500000)
        for para, num in zip(nums.text_frame.paragraphs, pages):
            para.runs[0].text = num
            for r in para.runs[1:]:
                r.text = ""
            para.alignment = PP_ALIGN.RIGHT
        self.prs.save(OUT)
        print("wrote", OUT, "·", len(self.prs.slides), "slides")


def main():
    d = Deck()
    d.cover()
    d.agenda()
    d.section_page["Executive Summary"] = len(d.prs.slides) + 1
    d.statement("Executive Summary", *EXEC_SUMMARY)
    d.divider("1", "Project Question")
    d.statement("Project Question", *QUESTION)
    d.divider("2", "Exploratory Data Analysis")
    for fig, title, take in EDA:
        d.figure_slide("EDA", fig, title, take)
    d.divider("3", "Modelling Pipeline")
    s = d.content("Modelling Pipeline", "Every model uses only day-before information and goes through the same five steps.")
    d.cards(s, PIPELINE, d.body_top, Inches(4.1) - d.body_top, arrows=True)
    d.takeaway(s, "Nothing measured on the day we predict is used as an input, so every input is known by the end of the day before.")
    d.figure_slide("Modelling Pipeline", *CVSLIDE)
    d.figure_slide("Modelling Pipeline", *SCORE)
    d.divider("4", "Baseline Results")
    s = d.content("Baseline Results", "Our ridge baseline has to beat four simple rules, including always running at one fixed hour.")
    d.cards(s, MODELS, d.body_top, Inches(4.1) - d.body_top, arrows=False, highlight="Ridge")
    d.takeaway(s, "Copying yesterday is the forecast to beat on error, and the fixed hour is the rule to beat on scheduling.")
    for fig, title, take in RESULTS:
        d.figure_slide("Baseline Results", fig, title, take)
    d.divider("5", "Next Steps & Questions")
    d.table_slide("Next Steps & Questions", "Next, we will test seven models from class on the same folds to see which beats the ridge.", MODEL_PLAN,
                  "Each model will be compared with the ridge on the same eight folds, then tested once on 2026 with bootstrap intervals.",
                  widths=(2.75, 4.35, 2.3), size=10.5, row_h=0.34)
    s = d.content("Next Steps & Questions", "We will also add weather forecasts, longer jobs and all 13 regions.")
    d.cards(s, NEXT, d.body_top, Inches(2.5), arrows=False)
    tb = d.prs.slides[-1].shapes.add_textbox(Inches(0.3), d.body_top + Inches(2.65), Inches(9.4), Inches(0.5))
    tb.text_frame.word_wrap = True
    rich(tb.text_frame, [(QUESTIONS[0], 1), (QUESTIONS[1], 0)], 11, INK, align=PP_ALIGN.LEFT)
    d.divider("", "THANK YOU")
    d.divider("A", "Appendix")
    for fig, title, take in APPENDIX:
        d.figure_slide("Appendix", fig, title, take)
    d.table_slide("Appendix", *BOOT)
    d.finish()


if __name__ == "__main__":
    main()
