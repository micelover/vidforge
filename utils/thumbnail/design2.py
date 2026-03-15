from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.thumbnail.render import crop_to_visible_alpha, apply_vignette, draw_text_box, add_box_shadow

from torch import diff
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import math






ROW_MAP = {
    1: [1],
    2: [2],
    3: [2, 1],
    4: [2, 2],
    5: [3, 2],
    # 6: [3, 3],
}

W, H = (1280, 720)

CONTENT_TOP    = 5
CONTENT_BOTTOM = H - 5
CONTENT_HEIGHT = CONTENT_BOTTOM - CONTENT_TOP
CONTENT_WIDTH  = W - 10
CONTENT_LEFT   = (W - CONTENT_WIDTH) // 2
TOP_SAFE_MARGIN = CONTENT_TOP

BADGE_WIDTH  = int(W * 0.075)
BADGE_HEIGHT = int(H * 0.225)
BADGE_RADIUS = 5

inter_font = f"{SOURCE_PATH}/font/inter/Inter-SemiBold.otf"

TOP_GRAY    = (205, 205, 205)
BOTTOM_GRAY = (155, 155, 155)

HEIGHT_SCALE_BY_COUNT = {
    1: 0.80,
    2: 0.75,
    3: 0.50,
    4: 0.49,
    5: 0.48,
}

def compute_row_baselines(row_count):
    if row_count == 1:
        return [CONTENT_BOTTOM]

    if row_count == 2:
        # Split full height exactly in half
        mid = CONTENT_TOP + (CONTENT_BOTTOM - CONTENT_TOP) // 2
        return [mid, CONTENT_BOTTOM]
    
def normalize_images(imgs, max_height):
    out = []
    for img in imgs:
        w, h = img.size
        scale = max_height / h
        nw, nh = int(w * scale), int(h * scale)
        out.append(img.resize((nw, nh), Image.Resampling.LANCZOS))
    return out

def layout_row(images, baseline_y):
    n = len(images)

    total_img_width = sum(img.width for img in images)

    # perfectly even spacing INCLUDING edges
    gap = (CONTENT_WIDTH - total_img_width) / (n + 1)

    placements = []
    x = CONTENT_LEFT + gap

    for img in images:
        y = baseline_y - img.height
        placements.append((img, int(x), int(y)))
        x += img.width + gap

    return placements

def compute_layout(imgs):
    MAX_ITEMS = max(ROW_MAP.keys())
    n = min(len(imgs), MAX_ITEMS)
    imgs = imgs[:n]

    row_spec = ROW_MAP[n]
    row_count = len(row_spec)

    baselines = compute_row_baselines(row_count)

    placements = []
    idx = 0

    for row_idx, count in enumerate(row_spec):
        row_imgs = imgs[idx: idx + count]
        baseline_y = baselines[row_idx]

        # 🔒 HARD HEIGHT LIMIT (this is the fix)
        max_allowed_height = baseline_y - TOP_SAFE_MARGIN

        # 🎨 DESIGN TARGET (soft rule)
        if row_count == 1:
            row_top = CONTENT_TOP
        else:
            # divide available height evenly
            row_height = (CONTENT_BOTTOM - CONTENT_TOP) // row_count
            row_top = CONTENT_TOP + row_idx * row_height

        max_height = baseline_y - row_top
        
        # normalize THIS ROW safely
        row_imgs = normalize_images(row_imgs, max_height)

        # layout row
        placements.extend(layout_row(row_imgs, baseline_y))

        idx += count

    return placements

def draw_gray_gradient_bg(W, H):
    bg = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(bg)

    for y in range(H):
        t = y / (H - 1)
        r = int(TOP_GRAY[0] * (1 - t) + BOTTOM_GRAY[0] * t)
        g = int(TOP_GRAY[1] * (1 - t) + BOTTOM_GRAY[1] * t)
        b = int(TOP_GRAY[2] * (1 - t) + BOTTOM_GRAY[2] * t)
        draw.line((0, y, W, y), fill=(r, g, b))

    return bg.convert("RGBA")

import math

def draw_top_badge(canvas, text="TOP 5"):
    draw = ImageDraw.Draw(canvas)

    font = ImageFont.truetype(
        inter_font,
        int(BADGE_HEIGHT * 1.1)
    )

    # center of screen
    cx = W // 2
    cy = H // 2

    # measure text
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    # padding (define once here)
    pad_x = int(BADGE_WIDTH * 0.25)
    pad_y = int(BADGE_HEIGHT * 0.20)

    # rectangle bounds
    x1 = cx - tw // 2 - pad_x
    y1 = cy - th // 2 - pad_y
    x2 = cx + tw // 2 + pad_x
    y2 = cy + th // 2 + pad_y

    # 🔥 SHADOW FIRST
    add_box_shadow(
        canvas,
        box_coords=(x1, y1, x2, y2),
        radius=BADGE_RADIUS,
        offset=(4, 10),      # shorter drop
        shadow_alpha=180,    # darker
        blur=14              # tighter, stronger
    )

    # 🔥 BADGE RECTANGLE
    draw_text_box(
        canvas,
        text_bbox=(cx - tw // 2, cy - th // 2, tw, th),
        color=(220, 185, 90),
        pad_x=pad_x,
        pad_y=pad_y,
        radius=BADGE_RADIUS,
        has_border=False,
        border_color=(0, 0, 0),
        thickness=int(BADGE_HEIGHT * 0.06)
    )

    # 🔥 CENTERED TEXT
    draw.text(
        (cx, cy),
        text,
        font=font,
        fill=(0, 0, 0, 255),
        anchor="mm"
    )

def create_design2(product_images, count, output_path="thumbnail.png"):
    print("Creating design 2 with", len(product_images), "images")

    if not product_images:
        print("⚠ No product images")
        return False

    # ---- canvas ----
    canvas = draw_gray_gradient_bg(W, H)

    # ✅ APPLY VIGNETTE HERE
    canvas = apply_vignette(canvas)

    # ---- load + prep images ----
    imgs = []
    for p in product_images[:5]:
        try:
            img = Image.open(p).convert("RGBA")
            img = crop_to_visible_alpha(img)

            imgs.append(img)
        except Exception as e:
            print("⚠ Skipping image:", e)

    if not imgs:
        print("⚠ No valid images loaded")
        return False

    # ---- layout ----
    placements = compute_layout(imgs)

    # ---- shared shadow band ----
    row_count = len(ROW_MAP[len(imgs)])
    baselines = compute_row_baselines(row_count)
    lowest_baseline = max(baselines)

    canvas.save(f"{DATA_PATH}/debug_layout.png")  # debug: see layout before shadow

    # ---- paste products ----
    for img, x, y in placements:
        canvas.paste(img, (x, y), img)

    draw_top_badge(canvas, text=f"TOP {count}")

    # ---- save ----
    canvas.save(output_path)
    canvas.close()

    for img in imgs:
        img.close()

    print(f"✅ Saved thumbnail: {output_path}")
    return True
