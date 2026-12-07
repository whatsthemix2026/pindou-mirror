"""客戶的裝飾 GIF（大專檔案/網頁/UntitledArtwork1.gif）拆成兩塊、縮回原始像素大小，輸出成橫向序列圖：
  assets/deco_l.png  左上：冰淇淋＋一排星星＋左側小星星（5 格）
  assets/deco_r.png  右下：兩個白色對話泡泡角色（5 格）
  assets/deco.json   每塊的格數、單格大小、錨點（冰淇淋中心／泡泡右下角，原始像素座標）
拼豆鏡子的外框裝飾用（12/7 客戶：網站不用）。原 GIF 每個像素畫成 4×4，所以先縮 1/4。
執行：python tools/make_deco.py
"""
import json
import os

import numpy as np
from PIL import Image, ImageSequence

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "..", "..", "大專檔案", "網頁", "UntitledArtwork1.gif")
OUT = os.path.join(ROOT, "assets")
UNIT = 4                      # 原 GIF 一個像素 = 4×4
SPLIT_X, SPLIT_Y = 1760, 500  # 泡泡角色在 x≥1760、y≥500（原 GIF 座標），其他都是左上那塊

frames = [np.array(f.convert("RGBA")) for f in ImageSequence.Iterator(Image.open(SRC))]
small = [f[::UNIT, ::UNIT] for f in frames]          # 每 4×4 取一點（原本就是整塊同色）
H, W = small[0].shape[:2]
sx, sy = SPLIT_X // UNIT, SPLIT_Y // UNIT

masks = {"r": np.zeros((H, W), bool)}
masks["r"][sy:, sx:] = True
masks["l"] = ~masks["r"]

meta = {"frames": len(small), "ms": 100}
for name, m in masks.items():
    any_a = np.zeros((H, W), bool)
    for f in small:
        any_a |= (f[..., 3] > 0) & m
    ys, xs = np.where(any_a)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cw, ch = int(x1 - x0), int(y1 - y0)
    sheet = np.zeros((ch, cw * len(small), 4), np.uint8)
    for i, f in enumerate(small):
        part = f[y0:y1, x0:x1].copy()
        part[~m[y0:y1, x0:x1]] = 0
        sheet[:, i * cw:(i + 1) * cw] = part
    Image.fromarray(sheet).save(os.path.join(OUT, f"deco_{name}.png"), optimize=True)
    if name == "l":   # 錨點：冰淇淋球的中心（原 GIF 約 x 230、y 85 像素處）
        anchor = (int(365 // UNIT - x0), int(340 // UNIT - y0))
    else:             # 錨點：泡泡的右下角
        anchor = (cw, ch)
    meta[name] = {"w": cw, "h": ch, "anchor": anchor}
    print(name, "size", cw, ch, "anchor", anchor)

json.dump(meta, open(os.path.join(OUT, "deco.json"), "w"), indent=1)
