"""Build data/course.json from the Unity project's authored timelines, transcripts and standards."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(r"E:/VR项目/疾控中心项目/VR_Web/department_of_stomatology")
VOICES = set(json.loads((ROOT / "data/voices.json").read_text(encoding="utf-8")))
SUBS = json.loads((ROOT / "data/subtitles.json").read_text(encoding="utf-8"))
INSTRUMENTS = json.loads((ROOT / "data/instruments.json").read_text(encoding="utf-8"))


def cues(name):
    return json.loads((SRC / "Assets/Voices" / name).read_text(encoding="utf-8")).get("cues", [])


def check_audio(room_id, files):
    for f in files:
        if f and f not in VOICES:
            print("  [warn] missing voice:", room_id, f)


def step(sid, x, y, title, audio=None, points=None, image=None, imageTitle=None,
         video=None, gallery=None, substeps=None, caption=None, **extra):
    result = {
        "id": sid, "x": x, "y": y, "title": title,
        "audio": audio, "audioList": audio if isinstance(audio, list) else ([audio] if audio else []),
        "points": points or [], "image": image, "imageTitle": imageTitle,
        "video": video, "gallery": gallery, "substeps": substeps or [], "caption": caption
    }
    result.update(extra)
    return result


opening = cues("OpeningNarrationTimeline.json")
packaging = cues("PackagingLessonTimeline.json")
cleaning = cues("CleaningLessonTimeline.json")
storage = cues("StorageLessonTimeline.json")
risk = cues("DentalClinicRiskTimeline.json")
clinic = cues("DentalClinicTimeline.json")
closing = cues("DentalClinicClosingTimeline.json")
implant = cues("ImplantSurgeryTimeline.json")

course = {
    "meta": {
        "title": "口腔科医院感染管理",
        "subtitle": "手机热点导览学习版",
        "source": "由 department_of_stomatology Unity 项目内容生成（原工程零改动）",
        "standard": "WS 506—2016《口腔器械消毒灭菌技术操作规范》"
    },
    "floorplan": {
        "image": "media/map/floorplan.jpg",
        "regions": [
            {"region": 0, "name": "口腔科办公室", "room": "office", "x": 19, "y": 35},
            {"region": 1, "name": "物品存放区", "room": "storage", "x": 11, "y": 12},
            {"region": 2, "name": "保养包装灭菌区", "room": "packaging", "x": 29, "y": 12},
            {"region": 3, "name": "回收清洗区", "room": "cleaning", "x": 51, "y": 12},
            {"region": 4, "name": "技工室", "room": None, "x": 75, "y": 12},
            {"region": 5, "name": "污物打包区", "room": None, "x": 40, "y": 35},
            {"region": 6, "name": "种植手术室", "room": "implant", "x": 16, "y": 52},
            {"region": 7, "name": "口腔诊室", "room": "clinic", "x": 68, "y": 35},
            {"region": 8, "name": "候诊区", "room": None, "x": 50, "y": 50}
        ]
    },
    "rooms": []
}

# ---------------- 0. 大厅导览 ----------------
course["rooms"].append({
    "id": "hall",
    "name": "大厅导览",
    "tag": "导览",
    "summary": "跟随 73 秒开场旁白认识口腔科整体布局与器械处理流程，区域随时间轴高亮，并展示附录 B 分类表。",
    "scene": {"image": "media/panorama/lobby.jpg", "type": "panorama"},
    "mapImage": "media/map/floorplan.jpg",
    "audio": "口腔室开场.mp3",
    "regionCues": opening,
    "reference": {"start": 47.38, "end": 68.94, "image": "media/docs/appendix_b.jpg",
                  "title": "附录 B · 口腔器械危险程度分类与消毒灭菌要求"},
    "hotspots": [
        step("hall-map", 50, 62, "科室平面图 · 九大功能区", points=[
            "口腔科办公室、物品存放区、保养包装灭菌区、回收清洗区、技工室、污物打包区",
            "口腔诊室、种植手术室与候诊区",
            "红色高亮区域随开场旁白同步提示"
        ], caption="点击「平面图」切换，随旁白查看高亮区域"),
        step("hall-appendix", 50, 44, "附录 B · 器械危险程度分类", points=[
            "高度危险器械：灭菌；中度危险器械：灭菌或高水平消毒；低度危险器械：中/低水平消毒",
            "一次性使用的口腔器械和医疗用品不得重复使用"
        ], image="media/docs/appendix_b.jpg", imageTitle="口腔器械危险程度分类与消毒灭菌要求"),
        step("hall-start", 50, 26, "开始课程：口腔科办公室", points=["按「大厅 → 办公室 → 清洗区 → 保养包装灭菌区 → 物品存放区 → 口腔诊室/种植手术室」顺序学习"], caption="完成本段导览后即可进入第一站")
    ],
    "next": "office"
})

# ---------------- 1. 口腔科办公室 ----------------
office_audio = [
    "办公室语音2-文件柜语音.mp3",
    "办公室语音3-工作人员培训记录提示语音.mp3",
    "办公室语音4-培训登记语音.mp3",
    "办公室语音5-培训内容语音.mp3",
    "办公室语音6-关闭窗口.mp3",
    "办公室语音8-消毒产品语音.mp3",
    "办公室语音7-消毒产品资料查看内容.mp3",
    "办公室语音9-附录A语音1.mp3",
    "办公室语音10-附录A语音介绍.mp3",
    "办公室语音11-电脑显示器语音.mp3",
    "办公室语音12-湿热消毒记录日账语音.mp3",
    "办公室语音13-化学消毒语音.mp3",
    "办公室语音14-报告单语音.mp3",
    "办公室语音15-灭菌监测记录介绍.mp3",
    "办公室语音16-化学指示卡语音.mp3",
    "办公室语音17-生物监测报告单语音.mp3",
    "办公室语音18-口腔用水染菌量监测报告单语音.mp3",
    "办公室语音19-外科手消毒效果监测语音.mp3",
    "办公室语音20-空气消毒效果监测语音.mp3",
    "办公室语音21-环境表面消毒效果监测语音.mp3"
]
course["rooms"].append({
    "id": "office",
    "name": "口腔科办公室",
    "tag": "办公室",
    "summary": "核查档案管理、人员培训记录与信息系统中的 6 类电子监测记录是否完整。",
    "scene": {"image": "media/map/scene_office.jpg", "type": "image"},
    "audio": "办公室语音1-口腔科办公室开场语音.mp3",
    "hotspots": [
        step("office-cabinet", 12, 60, "文件柜 · 档案分类归档", "办公室语音2-文件柜语音.mp3", points=[
            "进入办公室后，首先核查档案管理情况",
            "查看档案是否分类存放",
            "重点检查各类监测报告和培训记录是否完整归档"
        ]),
        step("office-training", 82, 62, "工作人员培训记录", [
            "办公室语音3-工作人员培训记录提示语音.mp3",
            "办公室语音4-培训登记语音.mp3",
            "办公室语音5-培训内容语音.mp3",
            "办公室语音6-关闭窗口.mp3"
        ], points=[
            "培训记录表需确认培训时间、地点、培训内容和记录人填写完整，参训人员签名齐全",
            "培训内容应涵盖清洗、消毒、灭菌与储存，以及个人防护、效果监测和记录管理",
            "核对实际开展的培训与所列内容是否一致"
        ], image="media/docs/appendix_a.jpg", imageTitle="附录 A · 人员培训要求"),
        step("office-appendix-a", 82, 32, "附录 A · 人员培训要求", [
            "办公室语音9-附录A语音1.mp3", "办公室语音10-附录A语音介绍.mp3"
        ], points=[
            "口腔器械消毒灭菌人员每年至少参加一次专业技术培训，并保留培训记录或证明",
            "培训重点：回收清洗、消毒、保养包装、灭菌与效果监测、储存和记录管理",
            "同时掌握感染防控与职业防护要求"
        ], image="media/docs/appendix_a.jpg", imageTitle="附录 A · 人员培训要求"),
        step("office-computer", 55, 52, "电脑显示器 · 电子监测记录", [
            "办公室语音11-电脑显示器语音.mp3",
            "办公室语音12-湿热消毒记录日账语音.mp3",
            "办公室语音13-化学消毒语音.mp3",
            "办公室语音14-报告单语音.mp3"
        ], points=[
            "湿热消毒记录日账：消毒日期、批次号、装载器械类别、温度、时间、A0 值、结果、操作人与审核人",
            "消毒后直接使用的器械：≥93℃ 不少于 2.5 min，或 ≥90℃ 不少于 5 min",
            "消毒液浓度监测：记录上午/下午配置浓度与签名",
            "医疗用品消毒效果监测：菌落总数 ≤200 CFU，消毒后直接使用的物品每季度监测一次"
        ], image="media/docs/office_computer.jpg", imageTitle="口腔科信息系统 · 电子监测记录"),
        step("office-records", 45, 28, "扩展监测记录（灭菌 / 水路 / 手 / 空气 / 表面）", [
            "办公室语音15-灭菌监测记录介绍.mp3",
            "办公室语音16-化学指示卡语音.mp3",
            "办公室语音17-生物监测报告单语音.mp3",
            "办公室语音18-口腔用水染菌量监测报告单语音.mp3",
            "办公室语音19-外科手消毒效果监测语音.mp3",
            "办公室语音20-空气消毒效果监测语音.mp3",
            "办公室语音21-环境表面消毒效果监测语音.mp3"
        ], points=[
            "每个灭菌周期做物理监测；小型灭菌器每月生物监测，>60L 每周，植入物每批次",
            "牙科椅每月至少检测一次三用枪出水与手机出水，共两个出水点",
            "外科手消毒后 ≤5 CFU/cm²；环境表面 ≤5 CFU/cm²；空气 ≤4 CFU/皿（Φ90mm，暴露 15 min）",
            "监测不合格需分析原因、采取干预措施并保留复检合格记录"
        ], image="media/docs/wet_heat_equipment.jpg", imageTitle="湿热消毒与监测记录"),
        step("office-disinfectant", 28, 42, "消毒产品资料核查", [
            "办公室语音8-消毒产品语音.mp3", "办公室语音7-消毒产品资料查看内容.mp3"
        ], points=["核查消毒产品资质、有效成分、浓度与适用范围是否符合规范要求"])
    ],
    "finishAudio": "办公室语音22-办公室结束语音.mp3",
    "guideAudio": "器械处理回收清洗区语音1.mp3",
    "next": "cleaning"
})

# ---------------- 2. 器械处理回收清洗区 ----------------
course["rooms"].append({
    "id": "cleaning",
    "name": "器械处理回收清洗区",
    "tag": "清洗区",
    "summary": "核查污物回收器具、手工清洗池、毛刷、超声清洗器与清洁剂，并观看消毒流程教学视频。",
    "scene": {"image": "media/map/scene_cleaning.jpg", "type": "image"},
    "audio": "清洗区开场语音.mp3",
    "hotspots": [
        step("cleaning-check", 28, 62, "清洗工具与设备配备核查", "回收清洗区语音2.mp3", points=[
            "核查器械回收清洗区的清洗工具与设备配备状态"
        ]),
        step("cleaning-facilities", 28, 42, "回收器具 · 手工清洗池 · 毛刷", "回收清洗区语音3.mp3",
             points=[c["text"] for c in cleaning if c.get("id") in ("sinkFlash", "brushFlash", "brushInspect")]),
        step("cleaning-ultrasonic", 56, 58, "超声清洗器与清洁剂", points=[
            "超声清洗器应处于正常工作状态",
            "清洗方法应符合 WS 506—2016 第 6 章及附录 C、D 的要求",
            "清洁剂按器械材质与污染情况规范选用"
        ]),
        step("cleaning-video", 52, 80, "教学视频 · 口腔器械消毒流程",
             points=["观看完整消毒操作演示，可暂停、重播与拖动进度条"],
             video="media/video/cleaning_flow.mp4")
    ],
    "finishAudio": "回收清洗区结束语音.mp3",
    "guideAudio": "保养包装及灭菌区语音1.mp3",
    "next": "packaging"
})

# ---------------- 3. 保养包装及灭菌区 ----------------
sterilizer_steps = [
    {"title": "灭菌器运行检查", "audio": "保养包装及灭菌区语音6.mp3"},
    {"title": "物理监测 · 灭菌参数判定", "audio": "保养包装及灭菌区语音7.mp3", "image": "media/docs/packaging_7.jpg"},
    {"title": "物理监测 · 工艺变量记录", "audio": "保养包装及灭菌区语音8.mp3", "image": "media/docs/packaging_8.jpg"},
    {"title": "化学监测方法", "audio": "保养包装及灭菌区语音9.mp3"},
    {"title": "化学监测 · 显色判定", "audio": "保养包装及灭菌区语音10.mp3", "image": "media/docs/packaging_10.jpg"},
    {"title": "生物监测周期", "audio": "保养包装及灭菌区语音11.mp3"},
    {"title": "生物监测方式", "audio": "保养包装及灭菌区语音12.mp3", "image": "media/docs/packaging_12.jpg"},
    {"title": "阳性对照判定", "audio": "保养包装及灭菌区语音13.mp3", "image": "media/docs/packaging_13.jpg"},
    {"title": "第三方监测报告", "audio": "保养包装及灭菌区语音14.mp3", "image": "media/docs/packaging_14.jpg"},
    {"title": "其他记录与性能确认", "audio": "保养包装及灭菌区语音15.mp3"}
]
course["rooms"].append({
    "id": "packaging",
    "name": "保养包装及灭菌区",
    "tag": "灭菌区",
    "summary": "完成干燥、检查、保养、包装、灭菌与物理/化学/生物三项灭菌监测的判定核查。",
    "scene": {"image": "media/map/scene_packaging.jpg", "type": "image"},
    "audio": "保养包装及灭菌区语音2.mp3",
    "hotspots": [
        step("packaging-prep", 35, 62, "干燥 · 检查 · 保养 · 包装", "保养包装及灭菌区语音3.mp3", points=[
            "清洗好的器械在本区进行干燥、检查、保养、包装、灭菌",
            "同步做好物理、化学、生物三项灭菌监测"
        ]),
        step("packaging-inspect", 58, 62, "诊疗器械包 · 封包与标识判定", "保养包装及灭菌区语音4.mp3",
             points=[c["text"] for c in packaging if c.get("id", "").endswith("Inspect") and c["id"] != "visualWindowNote"]
             or [c["text"] for c in packaging[:4]],
             image="media/docs/packaging_8.jpg", imageTitle="包装检查与标识规范"),
        step("packaging-sterilizer", 84, 52, "灭菌器与灭菌周期运行表", "保养包装及灭菌区语音5.mp3",
             points=["核查灭菌器运行状态、灭菌批次、温度、压力与时间记录"],
             image="media/docs/sterilizer_cycle.jpg", imageTitle="灭菌器灭菌周期运行表"),
        step("packaging-monitoring", 84, 75, "三项灭菌监测 · 10 步逐项学习",
             points=["按步骤依次播放语音并核对对应监测图表：物理监测、化学监测、生物监测"],
             substeps=sterilizer_steps)
    ],
    "finishAudio": "保养包装及灭菌区结束语音.mp3",
    "guideAudio": "物品存放区语音1.mp3",
    "next": "storage"
})

# ---------------- 4. 物品存放区 ----------------
course["rooms"].append({
    "id": "storage",
    "name": "物品存放区",
    "tag": "存放区",
    "summary": "核查灭菌与消毒物品分区标识、每周清洁消毒记录、高度危险器械存放时限及有效期。",
    "scene": {"image": "media/map/scene_storage.jpg", "type": "image"},
    "audio": "物品存放区语音2.mp3",
    "hotspots": [
        step("storage-zones", 52, 52, "分区标识 · 灭菌 / 消毒物品分开放置", points=[
            "适用于存放灭菌物品和消毒物品",
            "两类物品应分开放置，标识清晰",
            "灭菌物品和消毒物品应分开放置，并有明显标识"
        ]),
        step("storage-cleaning", 25, 68, "存放柜清洁消毒记录", "物品存放区语音3.mp3", points=[
            c["text"] for c in storage if c.get("id") in ("separationSigns", "cleaningRecord", "expiryPackage")
        ]),
        step("storage-expiry", 75, 38, "效期与高度危险器械存放", points=[
            "裸露灭菌及一般容器包装的高度危险口腔器械，灭菌后立即使用，最长不超过 4 小时",
            "存放物品均应在有效期内"
        ])
    ],
    "finishAudio": "物品存放区结束语音.mp3",
    "guideAudio": None,
    "next": "clinic"
})

# ---------------- 5. 口腔诊室 ----------------
risk_groups = [
    {"risk": "高度危险", "treatment": "灭菌", "items": ["拔牙器械", "牙周器械", "根管器械", "手术器械", "牙科手机", "牙科车针"]},
    {"risk": "中度危险", "treatment": "灭菌或高水平消毒", "items": ["口镜", "镊子", "印模托盘", "牙科手机（中度情形）"]},
    {"risk": "低度危险", "treatment": "中水平或低水平消毒", "items": ["调刀", "牙锤", "技工钳", "修复模型、正畸模型"]},
    {"risk": "一次性", "treatment": "用后按医疗废物处理，不得重复使用", "items": ["一次性使用的口腔器械和医疗用品"]}
]
course["rooms"].append({
    "id": "clinic",
    "name": "口腔诊室",
    "tag": "诊室",
    "summary": "核查流动水洗手设施与感应水龙头、手卫生、器械危险程度分类、诊疗用水与医疗废物处置。",
    "scene": {"image": "media/map/scene_clinic.jpg", "type": "image"},
    "audio": "口腔诊室语音1.mp3",
    "hotspots": [
        step("clinic-faucet", 25, 62, "流动水洗手设施与感应水龙头", "口腔诊室语音3.mp3", points=[
            "每间诊室都应设置流动水洗手设施，并配备手消毒剂，配置数量要满足诊疗工作需要",
            "水龙头为非手触式，手消毒剂出液器采用非手触式",
            "配有洗手液、干手用品、速干手消毒剂与手卫生流程图"
        ]),
        step("clinic-gloves", 74, 62, "手套与手卫生", "口腔诊室语音6.mp3", points=[
            "戴手套操作时，每位患者都应使用一副新手套",
            "更换手套时，也要洗手或进行手消毒",
            "戴手套不能代替手卫生"
        ]),
        step("clinic-risk", 50, 40, "口腔器械危险程度分类 · 照片对照",
             ["口腔诊室语音7.mp3", "口腔诊室语音7.1.mp3"],
             points=["点击器械名称查看实物照片，按高度/中度/低度危险分类核对处理要求"],
             image="media/docs/appendix_b.jpg", imageTitle="附录 B · 器械危险程度分类",
             gallery=INSTRUMENTS, riskGroups=risk_groups),
        step("clinic-water", 88, 58, "牙科综合治疗台水路要求",
             ["口腔诊室语音10.mp3", "口腔诊室语音10.1.mp3", "口腔诊室语音10.2.mp3"],
             points=["每台牙椅每月至少检测一次三用枪出水和手机出水，共两个出水点",
                     "不合格需原因分析与复检记录"]),
        step("clinic-waste", 58, 82, "诊疗设施与医疗废物处置",
             ["口腔诊室语音11.mp3", "口腔诊室语音12.mp3"],
             points=[
                 "用于屏障保护的塑料薄膜、铝箔等覆盖物，应每次使用后更换",
                 "溅污量不足 10 mL：先清洁再消毒；达到或超过 10 mL：先用吸湿材料去除可见污染物，再清洁消毒",
                 "医疗废物分类收集、容器密闭，一次性器械投入专用医疗废物袋"
             ])
    ],
    "finishAudio": "口腔诊室语音12.mp3",
    "next": "implant"
})

# ---------------- 6. 种植手术室 ----------------
course["rooms"].append({
    "id": "implant",
    "name": "种植手术室",
    "tag": "手术室",
    "summary": "核查独立诊室设置、外侧非手触洗手设施、外科手卫生流程与手术室管理要求。",
    "scene": {"image": "media/map/scene_implant.jpg", "type": "image"},
    "audio": "种植手术室语音1.mp3",
    "hotspots": [
        step("implant-door", 55, 45, "独立设置与手术室要求",
             ["种植手术室语音1.mp3", "种植手术室语音2.mp3", "种植手术室语音4.1.mp3"],
             points=["种植治疗诊室应独立设置", "复杂种植手术应在符合要求的手术室内开展"]),
        step("implant-faucet", 24, 48, "外侧洗手区 · 非手触式水龙头", "种植手术室语音4.mp3",
             points=["设置流动水洗手和外科手消毒设施",
                     "水龙头为非手触式，手消毒剂出液器采用非手触式"]),
        step("implant-supplies", 78, 48, "计时装置 · 干手 · 指甲清洁 · 流程图",
             ["种植手术室语音5.mp3", "种植手术室语音6.mp3"],
             points=["配备计时装置、干手用品、清洁指甲用品、外科手卫生流程图",
                     "医务人员在手术前或接台手术前进行手卫生或外科手消毒并符合要求"]),
        step("implant-summary", 55, 78, "种植手术室小结", "种植手术室语音7.mp3",
             points=["完成全部区域学习，可返回平面图自由复习各房间"])
    ],
    "finishAudio": "种植手术室语音7.mp3",
    "next": "hall"
})

# ---- Validate references ----
refs = set()
for room in course["rooms"]:
    for f in room.get("audioList", [room["audio"]] if room.get("audio") else []):
        refs.add(f)
    if room.get("finishAudio"):
        refs.add(room["finishAudio"])
    if room.get("guideAudio"):
        refs.add(room["guideAudio"])
    for h in room["hotspots"]:
        for f in h["audioList"]:
            refs.add(f)
        for img in (h.get("image"), room.get("mapImage"), room["scene"].get("image"),
                    room.get("reference", {}).get("image")):
            if img and not (ROOT / img).exists():
                print("  [warn] missing image:", room["id"], img)
        for s in h.get("substeps", []):
            if s.get("audio"):
                refs.add(s["audio"])
            if s.get("image") and not (ROOT / s["image"]).exists():
                print("  [warn] missing substep image:", s["image"])
        if h.get("video") and not (ROOT / h["video"]).exists():
            print("  [warn] missing video:", h["video"])
check_audio("all", refs)

(ROOT / "data/course.json").write_text(json.dumps(course, ensure_ascii=False, indent=1), encoding="utf-8")
print("rooms:", len(course["rooms"]), "hotspots:", sum(len(r["hotspots"]) for r in course["rooms"]),
      "audio refs:", len(refs), "subtitles:", len(SUBS))
