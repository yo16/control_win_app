
import pyautogui
import subprocess
import json

def yomitoku_window_text(left: int, top: int, right: int, bottom: int, do_ocr_text: bool = True):
    # 指定されたrectangleの画像を取得
    width = right - left
    height = bottom - top
    img = pyautogui.screenshot(region=(left, top, width, height))
    img.save(f"temp/img_{left}_{top}_{right}_{bottom}.png")

    # yomitokuを実行
    # yomitoku $(path_data) -f md -o results
    img_file_path = f"temp/img_{left}_{top}_{right}_{bottom}.png"
    if do_ocr_text:
        subprocess.run(["yomitoku", img_file_path, "-f", "json", "-o", "temp"])
    else:
        print("skipping ocr text")
    #print("yomitokuを実行しました")

    # resultsの中のjsonファイルを読み込む
    json_file_path = f"temp/temp_img_{left}_{top}_{right}_{bottom}_p1.json"
    with open(json_file_path, "r", encoding="utf-8") as f:
        json_data = json.load(f)
    #print(json_data)
    # json_dataの中の、figures>paragraphs配列のcontentsとboxを取得
    paragraphs = []
    for figure in json_data["figures"]:
        for paragraph in figure["paragraphs"]:
            paragraphs.append({
                "contents": paragraph["contents"],
                "box": paragraph["box"],
                "figure_box": figure["box"]
            })
    for paragraph in json_data["paragraphs"]:
        paragraphs.append({
            "contents": paragraph["contents"],
            "box": paragraph["box"],
            "figure_box": None
        })
    #print(paragraphs)

    return paragraphs
