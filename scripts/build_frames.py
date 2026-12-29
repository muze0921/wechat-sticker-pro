#!/usr/bin/env python3
"""批量：透明主体 + 中文表情文字 -> frames/NN.png（带文字静态帧）。

用法：python3 build_frames.py [工作目录]
工作目录下需有 pack.json、programmatic/NN.png。
pack.json 可选 text 字段：
  "text": {"scheme": "black_white"|"red_gold", "font": "字体路径(可空)"}
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from add_text import add_text

work = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
pack = json.loads((work / "pack.json").read_text(encoding="utf-8"))
text_cfg = pack.get("text", {})
scheme = text_cfg.get("scheme", "black_white")
font_path = text_cfg.get("font") or None

src_dir = work / "programmatic"
dst_dir = work / "frames"
dst_dir.mkdir(exist_ok=True)

for i, s in enumerate(pack["stickers"], 1):
    src = src_dir / f"{i:02d}.png"
    dst = dst_dir / f"{i:02d}.png"
    if not src.exists():
        print(f"缺主体 {src.name}")
        continue
    add_text(str(src), str(dst), s.get("caption") or s["word"], scheme=scheme, font_path=font_path)
