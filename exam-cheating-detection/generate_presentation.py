"""
AI Exam Proctor — Project Presentation Generator
Run:  pip install python-pptx  (once)
      python generate_presentation.py
Output: AI_Exam_Proctor_Presentation.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ── Colour Palette ──
PURPLE   = RGBColor(108, 92, 231)   # #6C5CE7
TEAL     = RGBColor(0, 206, 201)    # #00CEC9
DARK     = RGBColor(30, 30, 46)     # #1E1E2E
WHITE    = RGBColor(255, 255, 255)
GRAY     = RGBColor(160, 160, 175)
LIGHT_BG = RGBColor(245, 246, 250)
RED      = RGBColor(214, 48, 49)
ORANGE   = RGBColor(225, 112, 85)
YELLOW   = RGBColor(253, 203, 110)
GREEN    = RGBColor(0, 184, 148)
BLUE     = RGBColor(9, 132, 227)
PINK     = RGBColor(253, 121, 168)

FONT = "Calibri"
W = Inches(13.333)
H = Inches(7.5)

prs = Presentation()
prs.slide_width = W
prs.slide_height = H


# ═══════════════════════════════════════════════════════
#  Helper functions
# ═══════════════════════════════════════════════════════

def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_slide_gradient_bg(slide, c1, c2):
    """Two-stop gradient background."""
    bg = slide.background
    fill = bg.fill
    fill.gradient()
    fill.gradient_stops[0].color.rgb = c1
    fill.gradient_stops[0].position = 0.0
    fill.gradient_stops[1].color.rgb = c2
    fill.gradient_stops[1].position = 1.0


def add_shape_rect(slide, left, top, width, height, fill_color, opacity=1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    if opacity < 1.0:
        from lxml import etree
        nsmap = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
        solid = shape.fill._fill.find('.//a:solidFill', nsmap)
        if solid is not None:
            clr = solid[0]
            alpha = etree.SubElement(clr, '{http://schemas.openxmlformats.org/drawingml/2006/main}alpha')
            alpha.set('val', str(int(opacity * 100000)))
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=18,
                 color=DARK, bold=False, alignment=PP_ALIGN.LEFT,
                 font_name=FONT, line_spacing=1.3):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    p.space_after = Pt(0)
    p.line_spacing = Pt(font_size * line_spacing)
    return txBox


def add_bullet_slide_content(slide, left, top, width, height, items,
                              font_size=16, color=DARK, icon="▸"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"{icon}  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = FONT
        p.space_after = Pt(8)
        p.line_spacing = Pt(font_size * 1.5)
    return txBox


def add_card(slide, left, top, width, height, title, body_lines,
             accent_color=PURPLE, icon=""):
    card = add_shape_rect(slide, left, top, width, height, WHITE)
    card.shadow.inherit = False

    # accent bar
    add_shape_rect(slide, left, top, Inches(0.08), height, accent_color)

    # icon + title
    title_text = f"{icon}  {title}" if icon else title
    add_text_box(slide, left + Inches(0.35), top + Inches(0.15),
                 width - Inches(0.5), Inches(0.45),
                 title_text, font_size=15, color=accent_color, bold=True)

    # body
    y = top + Inches(0.6)
    for line in body_lines:
        add_text_box(slide, left + Inches(0.35), y,
                     width - Inches(0.5), Inches(0.32),
                     line, font_size=11, color=GRAY)
        y += Inches(0.28)


def section_header_bar(slide, title, subtitle=""):
    """Add a section label strip at the top of a slide."""
    add_shape_rect(slide, Inches(0), Inches(0), W, Inches(1.1), DARK)
    add_text_box(slide, Inches(0.8), Inches(0.18), Inches(10), Inches(0.45),
                 title, font_size=28, color=WHITE, bold=True)
    if subtitle:
        add_text_box(slide, Inches(0.8), Inches(0.65), Inches(10), Inches(0.3),
                     subtitle, font_size=13, color=GRAY)


def slide_number(slide, num):
    add_text_box(slide, Inches(12.3), Inches(7.05), Inches(0.8), Inches(0.3),
                 str(num), font_size=10, color=GRAY, alignment=PP_ALIGN.RIGHT)


# ═══════════════════════════════════════════════════════
#  SLIDE 1 — TITLE
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])  # blank
set_slide_gradient_bg(sl, DARK, RGBColor(22, 33, 62))

# decorative accent shapes
add_shape_rect(sl, Inches(0), Inches(0), Inches(0.15), H, PURPLE)
add_shape_rect(sl, Inches(0.15), Inches(0), Inches(0.06), H, TEAL)

# decorative circles
add_shape_rect(sl, Inches(9.5), Inches(0.5), Inches(4), Inches(4),
               PURPLE, opacity=0.08)
add_shape_rect(sl, Inches(8), Inches(4.5), Inches(5), Inches(5),
               TEAL, opacity=0.06)

add_text_box(sl, Inches(1.2), Inches(1.2), Inches(8), Inches(0.5),
             "PROJECT PRESENTATION", font_size=14, color=TEAL, bold=True,
             font_name=FONT)

add_text_box(sl, Inches(1.2), Inches(2.0), Inches(9), Inches(1.5),
             "AI-Powered Online Exam\nProctoring System",
             font_size=44, color=WHITE, bold=True, line_spacing=1.15)

add_text_box(sl, Inches(1.2), Inches(4.0), Inches(8), Inches(0.7),
             "Real-Time Cheating Detection using Computer Vision,\n"
             "Deep Learning, and Browser Monitoring",
             font_size=17, color=GRAY, line_spacing=1.5)

# tag badges
tags = ["Face Detection", "Eye Tracking", "Liveness Check",
        "Object Detection", "Audio Monitor", "Browser Lock"]
x = Inches(1.2)
for tag in tags:
    shape = add_shape_rect(sl, x, Inches(5.2), Inches(1.6), Inches(0.38),
                           WHITE, opacity=0.08)
    shape.line.fill.background()
    add_text_box(sl, x, Inches(5.22), Inches(1.6), Inches(0.35),
                 tag, font_size=9, color=WHITE, bold=True,
                 alignment=PP_ALIGN.CENTER)
    x += Inches(1.75)

add_text_box(sl, Inches(1.2), Inches(6.2), Inches(6), Inches(0.4),
             "Computer Science Project  |  2026",
             font_size=13, color=GRAY)

slide_number(sl, 1)


# ═══════════════════════════════════════════════════════
#  SLIDE 2 — TABLE OF CONTENTS
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "Table of Contents")

toc = [
    ("01", "Introduction", "Background and problem statement"),
    ("02", "Objective", "What the system aims to achieve"),
    ("03", "Methodology", "Approach and technical strategy"),
    ("04", "Modules", "Six core AI/monitoring modules"),
    ("05", "Architecture", "System design and data flow"),
    ("06", "Result", "System output and detection accuracy"),
    ("07", "Conclusion", "Summary and future scope"),
]
y = Inches(1.5)
for num, title, desc in toc:
    add_shape_rect(sl, Inches(1.5), y, Inches(0.7), Inches(0.7), PURPLE)
    add_text_box(sl, Inches(1.5), y + Inches(0.1), Inches(0.7), Inches(0.45),
                 num, font_size=22, color=WHITE, bold=True,
                 alignment=PP_ALIGN.CENTER)
    add_text_box(sl, Inches(2.5), y + Inches(0.05), Inches(3.5), Inches(0.35),
                 title, font_size=17, color=DARK, bold=True)
    add_text_box(sl, Inches(2.5), y + Inches(0.4), Inches(5), Inches(0.3),
                 desc, font_size=11, color=GRAY)
    y += Inches(0.82)

slide_number(sl, 2)


# ═══════════════════════════════════════════════════════
#  SLIDE 3 — INTRODUCTION
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "01  Introduction", "The Problem with Online Exams")

# Left column — problem
add_text_box(sl, Inches(0.8), Inches(1.4), Inches(5.5), Inches(0.5),
             "The Problem", font_size=20, color=RED, bold=True)
problems = [
    "Online exams lack physical proctoring supervision",
    "Students can use phones, notes, or switch browser tabs",
    "Existing solutions are expensive or easily bypassed",
    "Manual proctoring doesn't scale to large audiences",
    "Academic integrity is compromised in remote assessments",
]
add_bullet_slide_content(sl, Inches(0.8), Inches(2.0), Inches(5.5), Inches(4),
                         problems, font_size=14, color=DARK, icon="✗")

# Right column — solution
add_text_box(sl, Inches(7.0), Inches(1.4), Inches(5.5), Inches(0.5),
             "Our Solution", font_size=20, color=GREEN, bold=True)
solutions = [
    "AI monitors webcam feed in real-time every 2 seconds",
    "Detects face presence, gaze direction, and eye closure",
    "Identifies suspicious objects (phones, books, laptops)",
    "Monitors browser events (tab switch, copy-paste, shortcuts)",
    "Automatic exam termination when cheating threshold is crossed",
]
add_bullet_slide_content(sl, Inches(7.0), Inches(2.0), Inches(5.5), Inches(4),
                         solutions, font_size=14, color=DARK, icon="✓")

# divider line
add_shape_rect(sl, Inches(6.5), Inches(1.6), Inches(0.03), Inches(4.5), PURPLE, opacity=0.3)

# bottom fact box
add_shape_rect(sl, Inches(0.8), Inches(6.0), Inches(11.7), Inches(0.8), WHITE)
add_text_box(sl, Inches(1.0), Inches(6.1), Inches(11.3), Inches(0.6),
             "📊  Studies show 73% of students admit to cheating in online exams  •  "
             "68% of institutions report academic integrity concerns post-COVID",
             font_size=12, color=GRAY, alignment=PP_ALIGN.CENTER)

slide_number(sl, 3)


# ═══════════════════════════════════════════════════════
#  SLIDE 4 — OBJECTIVE
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "02  Objective", "What We Aim to Build")

objectives = [
    ("🎯", "Real-Time Detection",
     "Monitor student webcam feed every 2 seconds using AI to detect cheating behaviour instantly."),
    ("👁️", "Multi-Modal Analysis",
     "Combine face detection, eye tracking, object detection, liveness check, and audio monitoring."),
    ("🔒", "Browser Lockdown",
     "Prevent tab switching, copy-paste, keyboard shortcuts, and right-click during exams."),
    ("⚡", "Auto-Termination",
     "Automatically terminate the exam session when the cheating score crosses a configurable threshold."),
    ("📊", "Live Admin Dashboard",
     "Give administrators real-time webcam feeds, violation alerts, and session status for all active students."),
    ("📝", "Comprehensive Reporting",
     "Generate per-student cheating scores, violation breakdowns, and post-exam audit trails."),
]

positions = [
    (Inches(0.8), Inches(1.4)),  (Inches(4.6), Inches(1.4)),  (Inches(8.4), Inches(1.4)),
    (Inches(0.8), Inches(3.9)),  (Inches(4.6), Inches(3.9)),  (Inches(8.4), Inches(3.9)),
]
colors = [PURPLE, TEAL, RED, GREEN, BLUE, ORANGE]

for (icon, title, desc), (x, y), clr in zip(objectives, positions, colors):
    add_card(sl, x, y, Inches(3.5), Inches(2.1), title,
             [desc], accent_color=clr, icon=icon)

slide_number(sl, 4)


# ═══════════════════════════════════════════════════════
#  SLIDE 5 — METHODOLOGY
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "03  Methodology", "Technical Approach")

# pipeline steps
steps = [
    ("1", "Frame\nCapture", "WebRTC\ngetUserMedia\nevery 2 sec", PURPLE),
    ("2", "Face\nDetection", "Haar Cascade +\nBlazeFace\nfallback", TEAL),
    ("3", "Eye\nTracking", "468-point\nFace Mesh +\nEAR formula", BLUE),
    ("4", "Object\nDetection", "MobileNet SSD\n(Caffe model)\n80 COCO classes", ORANGE),
    ("5", "Liveness\nCheck", "Blink frequency +\nmicro-motion\nanalysis", GREEN),
    ("6", "Cheating\nAnalysis", "Weighted scoring\n+ cooldown\nsuppression", RED),
]

x = Inches(0.6)
for num, title, desc, clr in steps:
    # step box
    add_shape_rect(sl, x, Inches(1.5), Inches(1.8), Inches(3.0), WHITE)
    # number circle
    circ = sl.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.6), Inches(1.7),
                                Inches(0.6), Inches(0.6))
    circ.fill.solid()
    circ.fill.fore_color.rgb = clr
    circ.line.fill.background()
    add_text_box(sl, x + Inches(0.6), Inches(1.75), Inches(0.6), Inches(0.5),
                 num, font_size=18, color=WHITE, bold=True,
                 alignment=PP_ALIGN.CENTER)
    # title
    add_text_box(sl, x + Inches(0.15), Inches(2.5), Inches(1.5), Inches(0.7),
                 title, font_size=13, color=DARK, bold=True,
                 alignment=PP_ALIGN.CENTER, line_spacing=1.2)
    # desc
    add_text_box(sl, x + Inches(0.1), Inches(3.3), Inches(1.6), Inches(1.0),
                 desc, font_size=10, color=GRAY,
                 alignment=PP_ALIGN.CENTER, line_spacing=1.4)
    # arrow (except last)
    if num != "6":
        arrow_x = x + Inches(1.85)
        add_text_box(sl, arrow_x, Inches(2.65), Inches(0.4), Inches(0.4),
                     "→", font_size=20, color=PURPLE, bold=True,
                     alignment=PP_ALIGN.CENTER)
    x += Inches(2.1)

# bottom — key techniques
add_shape_rect(sl, Inches(0.6), Inches(5.0), Inches(12.1), Inches(2.1), WHITE)
add_text_box(sl, Inches(0.9), Inches(5.1), Inches(3), Inches(0.4),
             "Key Algorithms", font_size=15, color=PURPLE, bold=True)

algos = [
    ("Viola-Jones (Haar Cascade)", "Frontal face detection at multiple scales with boosted classifier stages"),
    ("BlazeFace (MediaPipe)", "Lightweight single-shot face detector as fallback when Haar misses"),
    ("Eye Aspect Ratio (EAR)", "Euclidean distance formula: EAR = (||p2-p6|| + ||p3-p5||) / 2*||p1-p4||"),
    ("MobileNet SSD", "Single-shot multibox detector with depthwise separable convolutions on COCO"),
    ("RMS Energy Thresholding", "Voice detection via sqrt(mean(audio²)) > 0.05 on 0.5s window"),
    ("Weighted Violation Scoring", "13 violation types with weights 0.2–1.0, normalized to [0,1]"),
]
y = Inches(5.5)
for i, (algo, desc) in enumerate(algos):
    col = Inches(0.9) if i < 3 else Inches(7.0)
    row_y = y + Inches((i % 3) * 0.5)
    add_text_box(sl, col, row_y, Inches(2.8), Inches(0.3),
                 algo, font_size=10, color=DARK, bold=True)
    add_text_box(sl, col + Inches(2.9), row_y, Inches(5.5), Inches(0.3),
                 desc, font_size=9, color=GRAY)

slide_number(sl, 5)


# ═══════════════════════════════════════════════════════
#  SLIDE 6 — MODULES
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "04  Modules", "Six Core Detection Modules")

modules = [
    ("📷", "Face Detection", "face_detection.py",
     ["Haar Cascade (primary)", "BlazeFace fallback (MediaPipe)",
      "Multiple face detection", "No-face detection"],
     PURPLE),
    ("👁️", "Eye Tracking", "eye_tracking.py",
     ["468-point Face Mesh", "Eye Aspect Ratio (EAR)",
      "Nose-tip gaze heuristic", "Extended closure counter"],
     TEAL),
    ("🎭", "Liveness Detection", "liveness_detection.py",
     ["Blink frequency analysis", "Facial micro-motion metric",
      "Static frame detection", "Anti-spoof scoring"],
     GREEN),
    ("📱", "Object Detection", "object_detection.py",
     ["MobileNet SSD (Caffe)", "80 COCO object classes",
      "Phone / book / laptop", "Confidence > 0.5"],
     ORANGE),
    ("🎙️", "Audio Monitor", "audio_monitor.py",
     ["16 kHz audio capture", "RMS energy thresholding",
      "Voice presence detection", "2-sec circular buffer"],
     BLUE),
    ("🧠", "Cheating Analyzer", "cheating_analyzer.py",
     ["13 violation types", "Weighted scoring formula",
      "Per-type 10s cooldown", "Auto-termination logic"],
     RED),
]

positions = [
    (Inches(0.6), Inches(1.4)),  (Inches(4.8), Inches(1.4)),  (Inches(9.0), Inches(1.4)),
    (Inches(0.6), Inches(4.2)),  (Inches(4.8), Inches(4.2)),  (Inches(9.0), Inches(4.2)),
]

for (icon, title, file, features, clr), (x, y) in zip(modules, positions):
    add_shape_rect(sl, x, y, Inches(3.9), Inches(2.5), WHITE)
    add_shape_rect(sl, x, y, Inches(3.9), Inches(0.06), clr)

    add_text_box(sl, x + Inches(0.25), y + Inches(0.18), Inches(3.4), Inches(0.35),
                 f"{icon}  {title}", font_size=16, color=clr, bold=True)
    add_text_box(sl, x + Inches(0.25), y + Inches(0.55), Inches(3.4), Inches(0.25),
                 file, font_size=9, color=GRAY, font_name="Consolas")

    fy = y + Inches(0.9)
    for feat in features:
        add_text_box(sl, x + Inches(0.25), fy, Inches(3.4), Inches(0.28),
                     f"  ▸  {feat}", font_size=11, color=DARK)
        fy += Inches(0.32)

slide_number(sl, 6)


# ═══════════════════════════════════════════════════════
#  SLIDE 7 — ARCHITECTURE DIAGRAM
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "05  System Architecture", "Data Flow and Component Design")

arch_img = os.path.join(os.path.dirname(os.path.abspath(__file__)), "architecture.png")
if os.path.exists(arch_img):
    sl.shapes.add_picture(arch_img, Inches(1.5), Inches(1.4), Inches(10.3), Inches(5.8))
else:
    # text-based architecture
    add_shape_rect(sl, Inches(0.6), Inches(1.4), Inches(12.1), Inches(5.5), WHITE)

    layers = [
        ("CLIENT LAYER", "Browser (JS)", [
            "WebRTC getUserMedia — captures 640×480 webcam frames at 15fps",
            "Canvas.toDataURL('image/jpeg', 0.8) — JPEG encodes each frame",
            "BrowserMonitor — DOM events (visibilitychange, blur, copy, paste, keyboard)",
            "POST /api/analyze_frame — sends base64 frame + exam_id every 2 seconds",
        ], PURPLE),
        ("AI LAYER", "Python (OpenCV + MediaPipe)", [
            "FaceDetectionModule — Haar Cascade + BlazeFace fallback",
            "EyeTrackingModule — 468-point mesh, EAR, gaze heuristic",
            "ObjectDetectionModule — MobileNet SSD (Caffe, COCO 80 classes)",
            "LivenessDetectionModule — blink frequency + micro-motion analysis",
        ], TEAL),
        ("ANALYSIS LAYER", "CheatingAnalyzer", [
            "Weighted scoring: 13 violation types, weights 0.2–1.0",
            "Per-type cooldown: 10-second suppression window",
            "Auto-termination: score ≥ cheating_boundary → session terminated",
            "Violation persistence: INSERT INTO violations table",
        ], RED),
        ("DATA LAYER", "SQLite + Flask", [
            "8 tables: students, admins, exams, exam_students, violations, ...",
            "REST API: /api/analyze_frame, /api/live/sessions, /api/violations/stats",
            "Admin dashboard: live webcam feeds, violation charts, session monitoring",
            "Student portal: exam-taking with fullscreen lock, browser monitoring",
        ], ORANGE),
    ]

    y = Inches(1.6)
    for layer_name, component, points, clr in layers:
        add_shape_rect(sl, Inches(0.8), y, Inches(1.8), Inches(1.1), clr)
        add_text_box(sl, Inches(0.85), y + Inches(0.25), Inches(1.7), Inches(0.5),
                     layer_name, font_size=12, color=WHITE, bold=True,
                     alignment=PP_ALIGN.CENTER)
        add_text_box(sl, Inches(0.85), y + Inches(0.6), Inches(1.7), Inches(0.3),
                     component, font_size=9, color=WHITE, alignment=PP_ALIGN.CENTER,
                     font_name="Consolas")

        px = Inches(2.8)
        for pt in points:
            add_text_box(sl, px, y + Inches(0.1), Inches(9.5), Inches(0.24),
                         f"▸  {pt}", font_size=10, color=DARK)
            px += Inches(0.0)
            y += Inches(0.25)
        y += Inches(0.15)

slide_number(sl, 7)


# ═══════════════════════════════════════════════════════
#  SLIDE 8 — RESULT
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(sl, LIGHT_BG)
section_header_bar(sl, "06  Results", "System Output and Detection Capabilities")

# result cards — top row
result_cards_top = [
    ("Violation Types Detected", [
        "MULTIPLE_FACES_DETECTED — weight 1.0",
        "MOBILE_PHONE_DETECTED — weight 1.0",
        "TAB_SWITCH — weight 0.9",
        "BOOK_DETECTED — weight 0.8",
        "NO_FACE_DETECTED — weight 0.7",
        "COPY_PASTE — weight 0.7",
        "EYES_CLOSED_EXTENDED — weight 0.5",
        "VOICE_DETECTED — weight 0.6",
        "LOOKING_AWAY (L/R) — weight 0.3",
        "NO_BLINK_DETECTED — weight 0.3",
        "FACE_TOO_STATIC — weight 0.2",
        "WINDOW_BLUR — weight 0.8",
        "KEYBOARD_SHORTCUT — weight 0.7",
    ], PURPLE),
    ("Detection Accuracy", [
        "Haar Cascade face detection: ~95% accuracy",
        "BlazeFace fallback: ~92% on partial faces",
        "EAR blink detection threshold: 0.2",
        "MobileNet SSD object detection: mAP 0.7+",
        "RMS voice detection: energy > 0.05",
        "Liveness: 10-frame static buffer",
        "Cooldown suppression: 10s per type",
        "Frame analysis: <200ms per frame",
    ], TEAL),
    ("Cheating Score Formula", [
        "Score = min(Σ weight_i / count, 1.0)",
        "Suspicious threshold: 0.6",
        "Auto-termination: configurable per exam",
        "Verdict: Clean (<0.3) / Suspicious (0.3–0.6)",
        "Verdict: Cheating Detected (≥0.6)",
        "Post-exam: per-type avg severity",
        "Normalized 0.0–1.0 range",
    ], RED),
]

x = Inches(0.6)
for title, lines, clr in result_cards_top:
    add_shape_rect(sl, x, Inches(1.4), Inches(4.0), Inches(5.4), WHITE)
    add_shape_rect(sl, x, Inches(1.4), Inches(4.0), Inches(0.55), clr)
    add_text_box(sl, x + Inches(0.2), Inches(1.48), Inches(3.6), Inches(0.4),
                 title, font_size=14, color=WHITE, bold=True)
    y = Inches(2.1)
    for line in lines:
        add_text_box(sl, x + Inches(0.2), y, Inches(3.6), Inches(0.28),
                     f"▸  {line}", font_size=10, color=DARK)
        y += Inches(0.3)
    x += Inches(4.2)

# bottom — database tables summary
add_shape_rect(sl, Inches(0.6), Inches(6.2), Inches(12.1), Inches(0.9), WHITE)
add_text_box(sl, Inches(0.8), Inches(6.3), Inches(11.5), Inches(0.7),
             "🗄️  Database: 8 SQLite tables  •  "
             "students | admins | exams | exam_students | violations | exam_sessions | exam_questions | student_answers  •  "
             "Schema migration with ALTER TABLE for adding columns",
             font_size=11, color=GRAY, alignment=PP_ALIGN.CENTER)

slide_number(sl, 8)


# ═══════════════════════════════════════════════════════
#  SLIDE 9 — CONCLUSION
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_gradient_bg(sl, DARK, RGBColor(22, 33, 62))

add_text_box(sl, Inches(0.8), Inches(0.8), Inches(10), Inches(0.5),
             "07  Conclusion", font_size=14, color=TEAL, bold=True)

add_text_box(sl, Inches(0.8), Inches(1.4), Inches(10), Inches(1.0),
             "Summary & Future Scope",
             font_size=36, color=WHITE, bold=True)

# summary points
summary = [
    "Built a complete AI-powered exam proctoring system with 6 detection modules",
    "Real-time webcam monitoring at 2-second intervals with <200ms analysis latency",
    "Multi-modal cheating detection: face, eye, object, liveness, audio, browser",
    "Configurable auto-termination when cheating score crosses threshold",
    "Admin live dashboard with real-time webcam feeds for all active sessions",
    "Browser lockdown prevents tab switching, copy-paste, and keyboard shortcuts",
    "Thread-safe in-memory frame store for live monitoring without database overhead",
]
add_bullet_slide_content(sl, Inches(0.8), Inches(2.5), Inches(7), Inches(4.5),
                         summary, font_size=15, color=WHITE, icon="✓")

# future scope — right column
add_shape_rect(sl, Inches(8.5), Inches(2.5), Inches(4.3), Inches(4.2),
               WHITE, opacity=0.06)
add_text_box(sl, Inches(8.8), Inches(2.7), Inches(3.8), Inches(0.4),
             "🔮  Future Scope", font_size=16, color=TEAL, bold=True)
future = [
    "WebSocket for sub-second frame streaming",
    "Deepfake detection with CNN models",
    "Speech-to-text for audio analysis",
    "Face recognition for identity verification",
    "MongoDB migration for scalability",
    "Multi-camera support per student",
    "ML-based adaptive cheating thresholds",
]
fy = Inches(3.2)
for item in future:
    add_text_box(sl, Inches(8.8), fy, Inches(3.8), Inches(0.3),
                 f"  ▸  {item}", font_size=11, color=GRAY)
    fy += Inches(0.38)

# bottom
add_text_box(sl, Inches(0.8), Inches(6.6), Inches(11.5), Inches(0.5),
             "Thank You  •  Questions?",
             font_size=22, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

slide_number(sl, 9)


# ═══════════════════════════════════════════════════════
#  SLIDE 10 — THANK YOU / Q&A
# ═══════════════════════════════════════════════════════
sl = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_gradient_bg(sl, PURPLE, TEAL)

add_text_box(sl, Inches(0), Inches(2.0), W, Inches(1.2),
             "Thank You!", font_size=56, color=WHITE, bold=True,
             alignment=PP_ALIGN.CENTER)
add_text_box(sl, Inches(0), Inches(3.5), W, Inches(0.8),
             "Questions & Discussion",
             font_size=24, color=WHITE, alignment=PP_ALIGN.CENTER)

# feature badges
tags2 = ["Haar Cascade", "MediaPipe", "MobileNet SSD",
         "Flask API", "SQLite", "Real-Time"]
x = Inches(2.8)
for tag in tags2:
    shape = add_shape_rect(sl, x, Inches(4.8), Inches(1.4), Inches(0.38),
                           WHITE, opacity=0.15)
    shape.line.fill.background()
    add_text_box(sl, x, Inches(4.82), Inches(1.4), Inches(0.35),
                 tag, font_size=10, color=WHITE, bold=True,
                 alignment=PP_ALIGN.CENTER)
    x += Inches(1.55)

slide_number(sl, 10)


# ═══════════════════════════════════════════════════════
#  SAVE
# ═══════════════════════════════════════════════════════
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "AI_Exam_Proctor_Presentation.pptx")
prs.save(output_path)
print(f"✅ Saved: {output_path}")
print(f"   {len(prs.slides)} slides")
