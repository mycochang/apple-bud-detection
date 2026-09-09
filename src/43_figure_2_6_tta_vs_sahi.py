"""
[그림 2-6] Multi-Scale TTA 처리 흐름과 SAHI 슬라이싱 추론의 경계 분리 실패 모드 비교

Publication-quality grayscale figure (Nature / IEEE style):
  - Pure black/white/gray palette — no color
  - Solid lines    = success path  (Multi-Scale TTA, left)
  - Dashed lines + hatch fills = failure path  (SAHI, right)
  - Differentiation via line weight, stroke style, and hatching
  - Minimal decoration, generous whitespace, strong visual hierarchy

Output: figures/chapter2/F2-6_tta_vs_sahi.png  (300 DPI)
"""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "chapter2"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "F2-6_tta_vs_sahi.png"

# Korean font
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# ---------- Grayscale palette ----------
BLACK    = "#000000"
TEXT     = "#1A1A1A"      # near-black for body text
DARK     = "#3A3A3A"      # secondary text / dashed lines
MEDIUM   = "#7A7A7A"      # tertiary lines
LIGHT    = "#CFCFCF"      # subtle borders
FILL_TOP = "#F2F2F2"      # column header fill
FILL_BOX = "#FAFAFA"      # generic light box fill
FILL_EMP = "#E5E5E5"      # emphasis (key result) fill
WHITE    = "#FFFFFF"


def draw_box(ax, x, y, w, h, text,
             fill=WHITE, edge=BLACK, lw=1.2,
             linestyle="solid",
             fontsize=11, fontweight="normal",
             text_color=TEXT, hatch=None):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.10",
        linewidth=lw, edgecolor=edge, facecolor=fill,
        linestyle=linestyle,
        hatch=hatch,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text,
            ha="center", va="center", fontsize=fontsize,
            fontweight=fontweight, color=text_color,
            linespacing=1.35)


def arrow(ax, x1, y1, x2, y2, lw=1.4, style="-|>",
          color=BLACK, linestyle="solid"):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=18,
        linewidth=lw, color=color,
        linestyle=linestyle,
    ))


def main():
    fig, ax = plt.subplots(figsize=(15.5, 10.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # =====================================================================
    # TITLE  (kept minimal — caption goes UNDER figure in Word)
    # =====================================================================
    ax.text(50, 96.6,
            "Multi-Scale TTA  vs  SAHI 슬라이싱 추론",
            ha="center", va="center", fontsize=15.5,
            fontweight="bold", color=BLACK)
    ax.text(50, 93.4,
            "객체 크기 분포에 따른 적용성 차이",
            ha="center", va="center", fontsize=11.5,
            color=DARK, style="italic")

    # Central vertical divider — single thin line
    ax.add_line(Line2D([50, 50], [4.0, 90.0],
                       linestyle="solid", color=LIGHT, linewidth=1.0))

    # Column header strips (rectangles, plain fills, no roundedness)
    ax.add_patch(Rectangle((4, 87), 42, 4, facecolor=FILL_TOP,
                           edgecolor=BLACK, linewidth=1.4))
    ax.add_patch(Rectangle((54, 87), 42, 4, facecolor=FILL_TOP,
                           edgecolor=BLACK, linewidth=1.4,
                           linestyle="dashed"))
    ax.text(25, 89, "(A)  Multi-Scale TTA   |   성공 경로",
            ha="center", va="center", fontsize=12,
            fontweight="bold", color=BLACK)
    ax.text(75, 89, "(B)  SAHI 슬라이싱   |   부정적 결과",
            ha="center", va="center", fontsize=12,
            fontweight="bold", color=BLACK)

    # =====================================================================
    # LEFT  —  Multi-Scale TTA  (SOLID line style throughout)
    # =====================================================================
    # 1. Input image
    draw_box(ax, 17, 77.5, 16, 6,
             "①  입력 영상\n(1920 × 1080)",
             fill=FILL_BOX, lw=1.4, fontsize=10.5)
    arrow(ax, 25, 77.5, 25, 73)

    # 2. Three scales
    draw_box(ax,  5,  64, 12, 7,
             "Scale 0.9 ×\n전체 영상 리사이즈",
             fill=WHITE, lw=1.2, fontsize=9.5)
    draw_box(ax, 19,  64, 12, 7,
             "Scale 1.0 ×\n전체 영상 리사이즈",
             fill=FILL_BOX, lw=1.6, fontsize=9.5, fontweight="bold")
    draw_box(ax, 33,  64, 12, 7,
             "Scale 1.1 ×\n전체 영상 리사이즈",
             fill=WHITE, lw=1.2, fontsize=9.5)
    # arrows from input to 3 scales
    arrow(ax, 22, 73, 11, 71, lw=1.1)
    arrow(ax, 25, 73, 25, 71, lw=1.1)
    arrow(ax, 28, 73, 39, 71, lw=1.1)

    # 3. Three prediction streams (smaller, secondary)
    draw_box(ax,  5,  53, 12, 5.5, "②  예측 스트림 ①",
             fill=WHITE, lw=1.1, fontsize=9.5)
    draw_box(ax, 19,  53, 12, 5.5, "②  예측 스트림 ②",
             fill=WHITE, lw=1.1, fontsize=9.5)
    draw_box(ax, 33,  53, 12, 5.5, "②  예측 스트림 ③",
             fill=WHITE, lw=1.1, fontsize=9.5)
    for x in [11, 25, 39]:
        arrow(ax, x, 64, x, 58.5, lw=1.1)

    # 4. WBF Fusion
    draw_box(ax, 13, 42, 24, 7,
             "③  WBF Fusion\n(가중 평균으로 박스 통합)",
             fill=FILL_BOX, lw=1.6, fontsize=11, fontweight="bold")
    arrow(ax, 11, 53, 19, 49, lw=1.1)
    arrow(ax, 25, 53, 25, 49, lw=1.4)
    arrow(ax, 39, 53, 31, 49, lw=1.1)

    # 5. Stable detection
    draw_box(ax, 13, 29, 24, 8,
             "④  안정적 검출\n(전체 객체 정상 인식)",
             fill=FILL_EMP, lw=1.8, fontsize=11, fontweight="bold")
    arrow(ax, 25, 42, 25, 37, lw=1.6)

    # 6. Outcome
    draw_box(ax, 13, 18, 24, 7,
             "결과:  +1.05 pp\nmAP@0.5  향상  (단일 시드 대비)",
             fill=WHITE, lw=1.4, fontsize=10.5, fontweight="bold")
    arrow(ax, 25, 29, 25, 25, lw=1.4)

    # =====================================================================
    # RIGHT  —  SAHI Slicing  (DASHED line style + HATCH fills)
    # =====================================================================
    # 1. Input image
    draw_box(ax, 67, 77.5, 16, 6,
             "①  입력 영상\n(1920 × 1080)",
             fill=FILL_BOX, lw=1.4, fontsize=10.5)
    arrow(ax, 75, 77.5, 75, 73, lw=1.4)

    # 2. Tile split visualization panel  (with dashed border)
    panel_x, panel_y, panel_w, panel_h = 56, 55, 38, 17
    ax.add_patch(Rectangle((panel_x, panel_y), panel_w, panel_h,
                           fill=False, edgecolor=DARK, linewidth=1.2,
                           linestyle=(0, (4, 3))))
    ax.text(panel_x + panel_w / 2, panel_y + panel_h - 1.6,
            "②  타일 분할  (640 × 640,  중첩 20 %)",
            ha="center", va="center", fontsize=10.5,
            fontweight="bold", color=BLACK)

    # 2 x 2 overlapping tiles
    tile_size = 6.0
    overlap   = 1.2
    tx0 = panel_x + 9
    ty0 = panel_y + 2.5
    tile_labels = ["Tile A", "Tile B", "Tile C", "Tile D"]
    for i in range(2):
        for j in range(2):
            tx = tx0 + j * (tile_size - overlap)
            ty = ty0 + i * (tile_size - overlap)
            ax.add_patch(Rectangle(
                (tx, ty), tile_size, tile_size,
                fill=False, edgecolor=BLACK, linewidth=1.1,
                linestyle=(0, (3, 2))))
            ax.text(tx + 0.6, ty + 0.5,
                    tile_labels[i * 2 + j],
                    ha="left", va="bottom", fontsize=7.5,
                    color=DARK, fontweight="bold")

    # large Bloom object centered across all 4 tiles, hatched
    bloom_cx = tx0 + (tile_size - overlap)
    bloom_cy = ty0 + (tile_size - overlap)
    bloom_w  = 7.5
    bloom_h  = 6.0
    ax.add_patch(Rectangle(
        (bloom_cx - bloom_w / 2, bloom_cy - bloom_h / 2),
        bloom_w, bloom_h,
        fill=True, facecolor=FILL_EMP, alpha=0.95,
        edgecolor=BLACK, linewidth=1.6,
        hatch="///"))
    ax.text(bloom_cx, bloom_cy + 0.4, "Bloom",
            ha="center", va="center", fontsize=9.0,
            fontweight="bold", color=BLACK)
    ax.text(bloom_cx, bloom_cy - 1.1, "(~400 px)",
            ha="center", va="center", fontsize=7.5,
            color=DARK, style="italic")

    arrow(ax, 75, 77.5, 75, 72, lw=1.4)
    arrow(ax, 75, 55, 75, 51.5, lw=1.4, linestyle="solid")

    # 3. Per-tile independent inference
    draw_box(ax, 60, 44.5, 30, 6,
             "③  타일별 독립 추론\n(각 타일에서 부분 검출만 산출)",
             fill=FILL_BOX, lw=1.2, fontsize=10.5,
             linestyle="solid")
    arrow(ax, 75, 44.5, 75, 41.5, lw=1.4)

    # 4. Boundary Fragmentation callout (the failure mode) — clean dashed border, no hatch
    draw_box(ax, 56, 31, 38, 9,
             "④  경계 절단  (Boundary Fragmentation)\n"
             "큰 Bloom 객체가 4 개 타일에 걸쳐 분할되어\n"
             "각 타일에서 부분 검출 + 낮은 신뢰도만 산출",
             fill=FILL_EMP, lw=2.2, fontsize=10,
             fontweight="bold",
             linestyle=(0, (4, 2)))
    arrow(ax, 75, 31, 75, 28, lw=1.4)

    # 5. Merge error
    draw_box(ax, 60, 20, 30, 7,
             "⑤  병합 오류\n(부분 검출 다중화 또는 신뢰도 부족으로 제거)",
             fill=WHITE, lw=1.4, fontsize=10,
             linestyle=(0, (4, 2)))

    # 6. Outcome (negative)
    draw_box(ax, 60, 9, 30, 8,
             "결과:  -3.81 pp  (640 × 타일)\n"
             "-2.03 pp  (1280 × 타일)\n"
             "mAP@0.5  회귀",
             fill=FILL_EMP, lw=1.8, fontsize=10.5, fontweight="bold")
    arrow(ax, 75, 20, 75, 17, lw=1.4)

    # =====================================================================
    # LEGEND  (bottom)
    # =====================================================================
    leg_y = 1.5
    ax.add_patch(Rectangle((4, leg_y), 92, 4.5,
                           facecolor=WHITE,
                           edgecolor=MEDIUM, linewidth=1.0))
    # solid line sample
    ax.add_line(Line2D([7, 11], [leg_y + 2.8, leg_y + 2.8],
                       color=BLACK, linewidth=1.6, linestyle="solid"))
    ax.text(12, leg_y + 2.8, "실선 = 전체 영상 기반 처리 흐름 (TTA)",
            ha="left", va="center", fontsize=10, color=TEXT)
    # dashed line sample
    ax.add_line(Line2D([48, 52], [leg_y + 2.8, leg_y + 2.8],
                       color=BLACK, linewidth=1.6, linestyle=(0, (4, 2))))
    ax.text(53, leg_y + 2.8, "파선 = 타일 기반 처리 흐름 (SAHI)",
            ha="left", va="center", fontsize=10, color=TEXT)
    # hatch sample
    ax.add_patch(Rectangle((83, leg_y + 1.8), 3, 2, facecolor=FILL_EMP,
                           edgecolor=BLACK, linewidth=1.0, hatch="///"))
    ax.text(87, leg_y + 2.8, "해칭 = 핵심 강조 영역",
            ha="left", va="center", fontsize=10, color=TEXT)

    plt.tight_layout()
    plt.savefig(OUT_PATH, dpi=300, bbox_inches="tight",
                facecolor="white", pad_inches=0.18)
    plt.close(fig)

    print(f"[DONE] Saved: {OUT_PATH}")


if __name__ == "__main__":
    main()
