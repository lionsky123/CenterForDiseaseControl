"""Read-only extraction of media from the Unity project into this standalone web folder."""
import glob
import json
import os
import re
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(r"E:/VR项目/疾控中心项目/VR_Web/department_of_stomatology")
OUT = ROOT / "media"

# Traditional -> Simplified corrections for ASR transcripts
TRAD = {
    "處": "处", "過": "过", "進": "进", "滅": "灭", "軍": "军", "攝": "摄",
    "溫": "温", "時": "时", "間": "间", "應": "应", "設": "设", "備": "备",
    "檢": "检", "測": "测", "記": "记", "錄": "录", "標": "标", "識": "识",
    "無": "无", "鬆": "松", "縫": "缝", "嚴": "严", "閉": "闭", "裝": "装",
    "醫": "医", "療": "疗", "氣": "气", "械": "械", "護": "护", "理": "理",
    "潔": "洁", "淨": "净", "乾": "干", "淨": "净", "殺": "杀", "菌": "菌",
    "離": "离", "異": "异", "體": "体", "係": "系", "統": "统", "級": "级",
    "別": "别", "類": "类", "準": "准", "則": "则", "規": "规", "範": "范",
    "導": "导", "護": "护", "員": "员", "產": "产", "聲": "声", "與": "与",
    "並": "并", "或": "或", "於": "于", "為": "为", "將": "将", "從": "从",
    "須": "须", "需": "需", "達": "达", "標": "标", "護": "护", "館": "馆",
    "診": "诊", "室": "室", "術": "术", "種": "种", "植": "植", "維": "维",
    "修": "修", "養": "养", "滅": "灭", "鍵": "键", "盤": "盘", "顯": "显",
    "示": "示", "螢": "荧", "幕": "幕", "資": "资", "訊": "讯", "系": "系",
    "統": "统", "檔": "档", "案": "案", "歸": "归", "類": "类", "單": "单",
    "據": "据", "複": "复", "核": "核", "簽": "签", "名": "名", "審": "审",
    "批": "批", "紀": "纪", "綠": "绿", "藍": "蓝", "紅": "红", "黃": "黄",
    "級": "级", "風": "风", "險": "险", "評": "评", "估": "估", "標": "标",
    "準": "准", "執": "执", "業": "业", "證": "证", "書": "书", "記": "记",
    "載": "载", "檔": "档", "案": "案", "保": "保", "存": "存", "期": "期",
    "限": "限", "效": "效", "期": "期", "消": "消", "毒": "毒", "滅": "灭",
    "菌": "菌", "包": "包", "裝": "装", "密": "密", "封": "封", "寬": "宽",
    "度": "度", "距": "距", "離": "离", "硬": "硬", "質": "质", "容": "容",
    "器": "器", "障": "障", "礙": "碍", "破": "破", "損": "损", "注": "注",
    "明": "明", "失": "失", "單": "单", "台": "台", "轨": "轨",
}


def to_simplified(text: str) -> str:
    return "".join(TRAD.get(ch, ch) for ch in text)


def clean_text(text: str) -> str:
    text = to_simplified(text.replace("\r", " ").replace("\n", " ")).strip()
    return re.sub(r"\s+", " ", text)


def save_jpeg(im: Image.Image, dest: Path, max_size: int, quality: int = 84):
    im = im.convert("RGB")
    if max(im.size) > max_size:
        im.thumbnail((max_size, max_size), Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)
    return dest.stat().st_size


def build_subtitles():
    subs = {}

    def add(name, duration, segments):
        if not name or not segments:
            return
        cleaned = []
        for s in segments:
            text = clean_text(s.get("text", ""))
            if not text:
                continue
            cleaned.append({"start": round(float(s.get("start", 0)), 2),
                            "end": round(float(s.get("end", 0)), 2),
                            "text": text})
        if not cleaned:
            return
        prev = subs.get(name)
        if prev is None or len(cleaned) > len(prev["segments"]):
            subs[name] = {"duration": round(float(duration or cleaned[-1]["end"]), 2), "segments": cleaned}

    for f in sorted(glob.glob(str(SRC / "Tools/Audio/*.summary.json"))):
        for item in json.load(open(f, encoding="utf-8")):
            add(item.get("filename"), item.get("duration"), item.get("segments", []))

    for f in sorted(glob.glob(str(SRC / "Tools/Audio/*.transcript.json"))):
        d = json.load(open(f, encoding="utf-8"))
        add(d.get("filename"), d.get("duration"), d.get("segments", []))

    for f in sorted(glob.glob(str(SRC / "Tools/Audio/*.words.json"))):
        d = json.load(open(f, encoding="utf-8"))
        name = os.path.basename(d.get("source", ""))
        add(name, d.get("duration"), d.get("segments", []))

    # Plain transcripts without timestamps: show full text while audio plays
    for f in sorted(glob.glob(str(SRC / "Tools/Audio/*.transcript.txt"))):
        lines = [re.sub(r"^\[[^\]]+\]\s*", "", ln).strip() for ln in open(f, encoding="utf-8") if ln.strip()]
        joined = clean_text(" ".join(lines))
        stem = os.path.basename(f).replace(".transcript.txt", "")
        for name in subs:
            if name.startswith(stem + ".mp3") and not subs[name]["segments"][0]["text"]:
                subs[name]["segments"] = [{"start": 0, "end": subs[name]["duration"], "text": joined}]

    return subs


def build_media():
    # 1. Panorama & floor plan
    pano = Image.open(SRC / "Assets/Images/Lobby360.png")
    save_jpeg(pano, OUT / "panorama/lobby.jpg", 4096, 82)
    floor = Image.open(SRC / "Assets/Images/平面图改.jpg")
    floor.save(OUT / "map/floorplan.jpg", "JPEG", quality=88, optimize=True, progressive=True)

    # Room crops from the floor plan (x0, y0, x1, y1 in 951x900 source pixels)
    crops = {
        "scene_office": (18, 245, 315, 410),
        "scene_cleaning": (388, 15, 585, 212),
        "scene_packaging": (192, 15, 390, 212),
        "scene_storage": (18, 15, 198, 212),
        "scene_clinic": (455, 245, 855, 425),
        "scene_implant": (18, 400, 320, 630),
    }
    for name, box in crops.items():
        save_jpeg(floor.crop(box), OUT / "map" / (name + ".jpg"), 1200, 90)

    # 2. Teaching documents / images
    docs = {
        "附录A人员培训要求.png": "appendix_a.jpg",
        "口腔器械危险程度分类与消毒灭菌要求.png": "appendix_b.jpg",
        "OfficeComputerScreen.png": "office_computer.jpg",
        "WetHeatEquipment.png": "wet_heat_equipment.jpg",
        "灭菌器灭菌周期运行表.png": "sterilizer_cycle.jpg",
        "保养包装及灭菌区语音7同时.png": "packaging_7.jpg",
        "保养包装及灭菌区语音8同时.png": "packaging_8.jpg",
        "保养包装及灭菌区语音10同时.png": "packaging_10.jpg",
        "保养包装及灭菌区语音12同时.png": "packaging_12.jpg",
        "保养包装及灭菌区语音13同时.png": "packaging_13.jpg",
        "保养包装及灭菌区语音14同时.png": "packaging_14.jpg",
    }
    for src_name, dest_name in docs.items():
        p = SRC / "Assets/Images" / src_name
        if p.exists():
            save_jpeg(Image.open(p), OUT / "docs" / dest_name, 1600, 86)

    # 3. Instrument photos
    instruments = []
    for p in sorted((SRC / "Assets/Resources/DentalInstrumentPhotos").iterdir()):
        if p.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            continue
        dest = OUT / "instruments" / (p.stem + ".jpg")
        try:
            save_jpeg(Image.open(p), dest, 640, 82)
            instruments.append({"name": p.stem, "file": "media/instruments/" + dest.name})
        except Exception as e:
            print("skip", p.name, e)

    # 4. Voice MP3
    voices = []
    for folder in (SRC / "Assets/Voices", SRC / "Assets/Resources/DentalClinicVoices"):
        for p in sorted(folder.glob("*.mp3")):
            dest = OUT / "voice" / p.name
            if not dest.exists():
                shutil.copy2(p, dest)
            if p.name not in voices:
                voices.append(p.name)

    # 5. Teaching video (mobile H.264 constrained baseline)
    src_video = SRC / "Assets/Videos/196b25901f7878f9a956960fc619fdd9.mp4"
    dest_video = OUT / "video/cleaning_flow.mp4"
    if not dest_video.exists():
        shutil.copy2(src_video, dest_video)

    return instruments, voices


if __name__ == "__main__":
    subs = build_subtitles()
    instruments, voices = build_media()
    (ROOT / "data/subtitles.json").write_text(
        json.dumps(subs, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "data/instruments.json").write_text(
        json.dumps(instruments, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "data/voices.json").write_text(
        json.dumps(voices, ensure_ascii=False, indent=1), encoding="utf-8")
    print("subtitles:", len(subs), "instruments:", len(instruments), "voices:", len(voices))
    for sub in sorted(OUT.rglob("*")):
        if sub.is_file():
            print(f"  {sub.relative_to(ROOT)}  {sub.stat().st_size // 1024} KB")
