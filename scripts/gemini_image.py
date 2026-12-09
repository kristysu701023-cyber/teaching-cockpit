"""用 Gemini API 生圖／改圖（金鑰讀環境變數 GEMINI_API_KEY，不寫進檔案）。

用法：
  python gemini_image.py "提示詞" 輸出.png [--ref 參考圖.jpg ...] [--model 模型] [--aspect 16:9]
"""
import argparse
import os
import sys

from google import genai
from google.genai import types
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("out")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--model", default="gemini-3.1-flash-image")
    ap.add_argument("--aspect", default=None)
    a = ap.parse_args()

    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("找不到環境變數 GEMINI_API_KEY")

    client = genai.Client()
    contents = [Image.open(p) for p in a.ref] + [a.prompt]
    cfg = types.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"])
    if a.aspect:
        cfg.image_config = types.ImageConfig(aspect_ratio=a.aspect)

    resp = client.models.generate_content(model=a.model, contents=contents, config=cfg)
    saved = False
    for part in resp.candidates[0].content.parts:
        if part.inline_data and part.inline_data.data:
            with open(a.out, "wb") as f:
                f.write(part.inline_data.data)
            saved = True
        elif part.text:
            print("模型說明：", part.text)
    if not saved:
        sys.exit("這次沒有回傳圖片")
    im = Image.open(a.out)
    print("已存：", a.out, im.size)


if __name__ == "__main__":
    main()
