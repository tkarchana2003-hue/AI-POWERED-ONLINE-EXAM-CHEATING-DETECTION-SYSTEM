"""Generate System Architecture Diagram for AI Exam Cheating Detection System."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import os

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "architecture.png")

fig, ax = plt.subplots(1, 1, figsize=(18, 12))
ax.set_xlim(0, 18)
ax.set_ylim(0, 12)
ax.axis('off')

def draw_box(x, y, w, h, color, label, sub_labels=None, fontsize=10, title_fontsize=12):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1",
                         facecolor=color, edgecolor='#333333', linewidth=1.5, zorder=2)
    ax.add_patch(box)
    cx, cy = x + w/2, y + h - 0.35
    ax.text(cx, cy, label, ha='center', va='center', fontsize=title_fontsize,
            fontweight='bold', color='white')
    if sub_labels:
        for i, sl in enumerate(sub_labels):
            ax.text(cx, y + h - 0.85 - i*0.4, sl, ha='center', va='center',
                    fontsize=fontsize, color='white')

def draw_arrow(x1, y1, x2, y2, color='#555555', lw=2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=1)

def draw_arrow_bidir(x1, y1, x2, y2, color='#555555', lw=2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='<->', color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=1)

# ---- Title ----
ax.text(9, 11.6, 'AI-Based Online Exam Cheating Detection System',
        ha='center', va='center', fontsize=20, fontweight='bold', color='#1a237e')
ax.text(9, 11.2, 'System Architecture Diagram',
        ha='center', va='center', fontsize=14, color='#555555')

# ---- Layer 1: Users ----
draw_box(1, 9.8, 3.2, 1.0, '#1565C0', 'STUDENT',
         ['Takes Exam via Web Browser'])
draw_box(13.8, 9.8, 3.2, 1.0, '#1565C0', 'ADMIN',
         ['Manages Exams & Monitor'])

ax.text(0.5, 10.3, 'USER\nLAYER', ha='center', va='center',
        fontsize=9, fontweight='bold', color='#666', rotation=90)

# ---- Layer 2: Frontend ----
draw_box(1, 7.8, 3.2, 1.4, '#0D47A1', 'STUDENT PORTAL',
         ['Exam Dashboard', 'Live Exam Interface', 'View Results'])
draw_box(13.8, 7.8, 3.2, 1.4, '#0D47A1', 'ADMIN PORTAL',
         ['Exam Management', 'Live Monitoring', 'Dashboard Charts'])

# Frontend middle section (shared)
draw_box(5.2, 7.8, 7.6, 1.4, '#1976D2', 'FRONTEND (Bootstrap 5 + Chart.js + WebRTC)',
         ['HTML5 Templates', 'Monitoring JS (Tab/Key/Copy)', 'Live Webcam Feed', 'Responsive UI'])

ax.text(0.5, 8.5, 'FRONTEND\nLAYER', ha='center', va='center',
        fontsize=9, fontweight='bold', color='#666', rotation=90)

# Arrows: Users -> Frontend
draw_arrow(2.6, 9.8, 2.6, 9.2, '#888')
draw_arrow(15.4, 9.8, 15.4, 9.2, '#888')

# ---- Layer 3: Flask Backend ----
draw_box(1, 5.6, 16, 1.6, '#E65100', 'FLASK WEB SERVER (Python)',
         ['Route Handlers  |  Session Management  |  REST API  |  Authentication  |  File Upload'])

ax.text(0.5, 6.4, 'BACKEND\nLAYER', ha='center', va='center',
        fontsize=9, fontweight='bold', color='#666', rotation=90)

# Sub-boxes in backend
subs = [('Auth Routes', 1.6, '#BF360C'), ('Exam Routes', 5.1, '#BF360C'),
        ('Result Routes', 8.6, '#BF360C'), ('Monitor API', 12.1, '#BF360C'),
        ('File Upload', 15.1, '#BF360C')]
for label, sx, sc in subs:
    sb = FancyBboxPatch((sx, 5.8), 2.8, 0.7, boxstyle="round,pad=0.05",
                         facecolor=sc, edgecolor='#333', linewidth=1, zorder=3)
    ax.add_patch(sb)
    ax.text(sx+1.4, 6.15, label, ha='center', va='center', fontsize=8, color='white')

# Arrows: Frontend -> Backend
draw_arrow(9, 7.8, 9, 7.2, '#888', lw=2.5)
ax.text(9.3, 7.5, 'HTTP', fontsize=7, color='#888')

# ---- Layer 4: AI Monitoring Modules ----
draw_box(1, 2.8, 16, 2.2, '#2E7D32', 'AI MONITORING MODULES',
         ['Real-time Analysis During Exams'])

modules = [
    ('Face Detection\n(OpenCV / MediaPipe)', 1.8),
    ('Eye Gaze\nDetection', 5.0),
    ('Object Detection\n(Phone / Book)', 8.2),
    ('Liveness\nDetection\n(Blink / Motion)', 11.0),
    ('Audio Monitoring\n(SoundDevice)', 13.5),
    ('Browser\nMonitoring\n(JS Events)', 15.8),
]
for label, mx in modules:
    mb = FancyBboxPatch((mx, 3.0), 2.2, 1.5, boxstyle="round,pad=0.08",
                         facecolor='#388E3C', edgecolor='#333', linewidth=1, zorder=3)
    ax.add_patch(mb)
    ax.text(mx+1.1, 3.75, label, ha='center', va='center', fontsize=7.5,
            color='white', fontweight='bold')

ax.text(0.5, 3.9, 'AI\nMONITOR\nLAYER', ha='center', va='center',
        fontsize=9, fontweight='bold', color='#666', rotation=90)

# Cheating Analyzer box
ca = FancyBboxPatch((5.5, 0.8), 7, 1.0, boxstyle="round,pad=0.08",
                     facecolor='#1B5E20', edgecolor='#333', linewidth=1.5, zorder=3)
ax.add_patch(ca)
ax.text(9, 1.3, 'CHEATING ANALYZER ENGINE', ha='center', va='center',
        fontsize=11, fontweight='bold', color='white')
ax.text(9, 0.95, 'Weighted Scoring | Violation Aggregation | Flagging', ha='center', va='center',
        fontsize=8, color='#c8e6c9')

# Arrows: Backend -> AI Modules
draw_arrow(9, 5.6, 9, 5.0, '#888', lw=2.5)
ax.text(9.3, 5.3, 'Frame / Audio', fontsize=7, color='#888')

# Arrows: AI Modules -> Cheating Analyzer
for mx in [2.9, 6.1, 9.3, 12.1, 14.6, 16.9]:
    draw_arrow(mx, 3.0, mx, 1.8, '#666', lw=1.5)

# Arrows: Cheating Analyzer -> Database
draw_arrow(12, 0.8, 12, 0.3)
draw_arrow(14.5, 0.8, 14.5, 0.3)

# ---- Layer 5: Database ----
db = FancyBboxPatch((1, 0.0), 16, 0.5, boxstyle="round,pad=0.08",
                     facecolor='#4A148C', edgecolor='#333', linewidth=1.5, zorder=3)
ax.add_patch(db)
ax.text(9, 0.25, 'DATA LAYER  |  SQLite Database  |  Tables: Users, Exams, Questions, Attempts, Violations, Results',
        ha='center', va='center', fontsize=9, color='white', fontweight='bold')

# Arrow: Backend <-> Database
draw_arrow_bidir(9, 5.6, 9, 0.5, '#888', lw=2)
ax.text(8.3, 3.0, 'SQL Queries', fontsize=7, color='#888', rotation=90)

# ---- Legend ----
legend_elements = [
    mpatches.Patch(facecolor='#1565C0', edgecolor='#333', label='User Layer'),
    mpatches.Patch(facecolor='#1976D2', edgecolor='#333', label='Frontend Layer'),
    mpatches.Patch(facecolor='#E65100', edgecolor='#333', label='Backend Layer'),
    mpatches.Patch(facecolor='#2E7D32', edgecolor='#333', label='AI Monitoring Layer'),
    mpatches.Patch(facecolor='#4A148C', edgecolor='#333', label='Data Layer'),
]
ax.legend(handles=legend_elements, loc='lower center', bbox_to_anchor=(9, -0.08),
          ncol=5, fontsize=9, frameon=True, facecolor='#f5f5f5')

plt.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.08)
plt.savefig(OUTPUT, dpi=200, facecolor='white')
plt.close()

print(f"Architecture diagram saved to: {OUTPUT}")
