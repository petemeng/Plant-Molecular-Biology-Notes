"""Programmatically render all 27 original, publication-grade vector SVG figures
for Plant-Molecular-Biology-Notes.

Uses pure Python math + clean SVG primitives for deterministic, dependency-free,
offline-ready crisp typography and quantitative biophysical plots.
"""
from __future__ import annotations
from html import escape
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets/images/textbook"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "system-ui,-apple-system,'Microsoft YaHei','Noto Sans SC',sans-serif"
MONO = "'JetBrains Mono','Consolas',monospace"


class Canvas:
    def __init__(self, width: int, height: int, title: str, subtitle: str = ""):
        self.w = width
        self.h = height
        self.lines: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">',
            "<defs>",
            '<marker id="arrT" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,1 L7,4 L0,7 Z" fill="#163a4a"/></marker>',
            '<marker id="arrB" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,1 L7,4 L0,7 Z" fill="#1f6880"/></marker>',
            '<marker id="arrG" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,1 L7,4 L0,7 Z" fill="#236b48"/></marker>',
            '<marker id="arrO" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,1 L7,4 L0,7 Z" fill="#c25915"/></marker>',
            '<marker id="arrP" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,1 L7,4 L0,7 Z" fill="#683894"/></marker>',
            '<marker id="arrR" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,1 L7,4 L0,7 Z" fill="#a82e2e"/></marker>',
            '<marker id="inhR" markerWidth="8" markerHeight="10" refX="4" refY="5" orient="auto"><line x1="4" y1="1" x2="4" y2="9" stroke="#a82e2e" stroke-width="2.4"/></marker>',
            "</defs>",
            f'<rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="#ffffff" stroke="#cbd8df" stroke-width="1.5"/>',
            f'<rect x="0" y="0" width="{width}" height="46" rx="12" fill="#163a4a"/>',
            f'<rect x="0" y="24" width="{width}" height="22" fill="#163a4a"/>',
            f'<text x="24" y="29" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#ffffff">{escape(title)}</text>',
        ]
        if subtitle:
            self.lines.append(
                f'<text x="{width - 22}" y="29" text-anchor="end" font-family="{FONT}" font-size="11.5" fill="#cfe4ed">{escape(subtitle)}</text>'
            )

    def zone(self, x: float, y: float, w: float, h: float, label: str = "", fill: str = "#f5f9fb", stroke: str = "#cbdbe3", dash: str = "", rx: int = 8, label_color: str = "#163a4a"):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        self.lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"{d_attr}/>')
        if label:
            self.lines.append(f'<text x="{x + 14}" y="{y + 21}" font-family="{FONT}" font-size="12" font-weight="700" fill="{label_color}">{escape(label)}</text>')

    def card(self, x: float, y: float, w: float, h: float, title: str, subs: list[str] | None = None, fill: str = "#eaf3f6", stroke: str = "#2b6f86", title_color: str = "#123240", sub_color: str = "#35505c", rx: int = 8, mono_sub: bool = False):
        self.lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        subs = subs or []
        total_lines = 1 + len(subs)
        start_y = y + (h - (total_lines - 1) * 16) / 2 + 4
        if subs:
            start_y = y + 21
        self.lines.append(f'<text x="{x + w / 2}" y="{start_y:.1f}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{title_color}">{escape(title)}</text>')
        fam = MONO if mono_sub else FONT
        for i, line in enumerate(subs):
            self.lines.append(f'<text x="{x + w / 2}" y="{start_y + 17 + i * 15:.1f}" text-anchor="middle" font-family="{fam}" font-size="10.5" fill="{sub_color}">{escape(line)}</text>')

    def pill(self, cx: float, cy: float, w: float, h: float, text: str, fill: str = "#1f6880", color: str = "#ffffff", stroke: str = "none", size: float = 11):
        s_attr = f' stroke="{stroke}" stroke-width="1.2"' if stroke != "none" else ""
        self.lines.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}"{s_attr}/>')
        self.lines.append(f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{FONT}" font-size="{size}" font-weight="700" fill="{color}">{escape(text)}</text>')

    def text(self, x: float, y: float, s: str, size: float = 11.5, color: str = "#1f292e", anchor: str = "start", weight: str = "400", mono: bool = False):
        fam = MONO if mono else FONT
        self.lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(s)}</text>')

    def arrow(self, d: str, color: str = "#1f6880", marker: str = "arrB", width: float = 2.1, dash: str = ""):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        m_attr = f' marker-end="url(#{marker})"' if marker else ""
        self.lines.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{d_attr}{m_attr}/>')

    def polyline(self, pts: list[tuple[float, float]], color: str = "#1f6880", width: float = 2.4, dash: str = "", fill: str = "none"):
        coord = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        self.lines.append(f'<polyline points="{coord}" fill="{fill}" stroke="{color}" stroke-width="{width}"{d_attr}/>')

    def circle(self, cx: float, cy: float, r: float, fill: str = "#d8ecf2", stroke: str = "#1f6880", label: str = "", label_color: str = "#123240", size: float = 10.5):
        self.lines.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        if label:
            self.lines.append(f'<text x="{cx}" y="{cy + 3.8}" text-anchor="middle" font-family="{FONT}" font-size="{size}" font-weight="700" fill="{label_color}">{escape(label)}</text>')

    def footer(self, note: str):
        self.lines.append(f'<text x="{self.w / 2}" y="{self.h - 12}" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#5a6d75">{escape(note)}</text>')

    def save(self, filename: str):
        self.lines.append("</svg>")
        svg_str = "\n".join(self.lines) + "\n"
        ET.fromstring(svg_str)  # strict XML check
        (OUT / filename).write_text(svg_str, encoding="utf-8")


def render_all():
    # 1. Overview figure (index.md)
    c = Canvas(1040, 560, "植物免疫分子生物学的八维知识体系：中心法则多级门控与高阶解析工程", "Ch00–Ch23 + Toolkit")
    c.zone(18, 60, 1004, 232, "主线一：分子机制与生物物理底座（Ch00–Ch18 · 约 60%）", "#f4f9fb", "#bfd6e0")
    modules_top = [
        (34, 96, 152, 82, "第一篇 Ch00–02", ["化学键与结合自由能", "DNA大沟与结构域", "相分离凝聚体物理"], "#e7f3f7", "#1f6880"),
        (200, 96, 152, 82, "第二篇 Ch03–05", ["多倍体与NLR簇重组", "组蛋白密码与H2A.Z", "CG/CHG/CHH与RdDM"], "#e9f5ee", "#236b48"),
        (366, 96, 152, 82, "第三篇 Ch06–08", ["Pol II CTD与中介体", "WRKY/TGA与EAR阻遏", "TALE效应子RVD密码"], "#fef4e6", "#c25915"),
        (532, 96, 152, 82, "第四篇 Ch09–11", ["可变剪接与NMD制动", "DCL/AGO与phasiRNA", "核糖体扫描与uORF"], "#f3edf9", "#683894"),
        (698, 96, 152, 82, "第五篇 Ch12–15", ["ERQC糖基化与伴侣", "RD/non-RD激酶开关", "泛素分子胶与非常规PTM"], "#fbeeee", "#a82e2e"),
        (864, 96, 144, 82, "第六篇 Ch16–18", ["SNARE外泌与内吞", "电化学梯度与TIR信使", "核孔Ran与叶绿体SA"], "#eef2fb", "#2b528c"),
    ]
    for x, y, w, h, t, s, fl, st in modules_top:
        c.card(x, y, w, h, t, s, fl, st)
    for x in [186, 352, 518, 684, 850]:
        c.arrow(f"M{x} 137 H{x + 12}", "#163a4a", "arrT")
    c.zone(34, 194, 974, 82, "", "#ffffff", "#d5e3ea")
    c.text(520, 218, "贯穿全书的植物免疫核心分子机器（由底层结构化学直通生理因果）", 12, "#163a4a", "middle", "700")
    for idx, tag in enumerate(["FLS2 / EFR / BAK1", "BIK1 / MPK3/6", "ZAR1 / Sr35 抗病小体", "TIR–EDS1–RNL", "NPR1 / COI1 分子胶", "TBF1 uORF / NMD", "TALE / 效应子酶"]):
        c.pill(108 + idx * 137, 248, 126, 26, tag, "#eaf3f6", "#163a4a", "#8cb3c2", 10.5)

    c.zone(18, 306, 1004, 216, "主线二：分子工程、结构解析与单细胞组学化学原理（Ch19–Ch23 + Toolkit · 约 40%）", "#f9f7f2", "#dcd3be")
    modules_bot = [
        (36, 344, 305, 156, "第七篇：核酸操作、MoClo克隆与精准编辑", ["• CTAB/硅胶膜分离化学与高保真聚合酶改造", "• Type IIS 酶与 Golden Gate/MoClo 四碱基语法", "• 农杆菌 VirD2-T-strand 跨界入核整合机制", "• SpCas9、单碱基编辑 CBE/ABE 与引导编辑 PE"], "#fffaf0", "#b87a19"),
        (360, 344, 330, 156, "第八篇：蛋白生化、冷冻电镜、AI预测与组学", ["• 昆虫杆状病毒表达、SEC 分子筛与米氏酶学重构", "• ITC / SPR / BLI 测定 ΔH、ΔS、k_on、k_off 与 K_D", "• Cryo-EM (FSC=0.143) 与 AlphaFold3 PAE 矩阵判读", "• Tn5 (ATAC/CUT&Tag)、Ribo-seq 与单核 UMI 化学"], "#eef6f9", "#1f6880"),
        (708, 344, 296, 156, "顶栏附册：植物分子工具箱 (Toolkit)", ["• 启动子/强终止子防沉默与诱导型表达选型表", "• 荧光蛋白酸敏感性 pKa 表（质外体 pH 5.3 避坑）", "• 激酶/NLR/TIR/RING 失活与自激活点突变字典", "• 缓冲液、去垢剂 CMC 与药理抑制剂靶点速查"], "#f3eff8", "#683894"),
    ]
    for x, y, w, h, t, s, fl, st in modules_bot:
        c.card(x, y, w, h, t, s, fl, st)
    c.arrow("M520 292 V306", "#163a4a", "arrT", 2.4)
    c.footer("概念架构图：上半部分解析活细胞分子机器运转规律，下半部分解析观测、重构与精准改造这些机器的实验与计算原理。")
    c.save("overview-central-dogma-plant-immunity.svg")

    # 2. Scales & orders of magnitude (learning)
    c = Canvas(1040, 520, "植物细胞的分子空间尺度、响应时间轴与浓度数量级坐标", "Quantitative Intuition")
    c.zone(20, 62, 1000, 132, "1. 空间尺度（Spatial Scales：跨越 6 个数量级的结构耦合）", "#f4f9fb", "#c4dae3")
    c.arrow("M55 135 H980", "#163a4a", "arrT", 2.5)
    scales = [
        (95, "0.1–0.3 nm", "共价键 / 氢键", "#1f6880"),
        (235, "2.0 nm", "B-DNA 双螺旋宽", "#1f6880"),
        (380, "4–5 nm", "质膜脂双层厚度", "#236b48"),
        (525, "11 nm", "核小体 / 抗病小体孔", "#236b48"),
        (675, "30–50 nm", "胞间连丝 / 核孔通道", "#c25915"),
        (825, "0.5–5 μm", "细菌 / 叶绿体 / 细胞核", "#683894"),
        (955, "50 μm", "成熟叶肉细胞(大液泡)", "#a82e2e"),
    ]
    for x, top, bot, col in scales:
        c.circle(x, 135, 7, col, "#ffffff")
        c.text(x, 115, top, 11, col, "middle", "700", True)
        c.text(x, 165, bot, 10.5, "#26363d", "middle")

    c.zone(20, 208, 1000, 132, "2. 时间尺度（Temporal Scales：从构象异构到跨代表观记忆）", "#f7faf5", "#c7dcc6")
    c.arrow("M55 282 H980", "#236b48", "arrG", 2.5)
    times = [
        (100, "ns – μs", "侧链旋转 / 质子转移"),
        (255, "ms", "离子通道门控 / 酶周转"),
        (415, "10–60 s", "PRR二聚化 / Ca2+内流"),
        (580, "2–15 min", "RBOHD爆发 / MAPK激活"),
        (755, "0.5–6 h", "Pol II转录与uORF翻译"),
        (925, "1–7 d+", "SAR系统抗性与染色质印记"),
    ]
    for x, top, bot in times:
        c.circle(x, 282, 7, "#236b48", "#ffffff")
        c.text(x, 262, top, 11, "#1c573a", "middle", "700", True)
        c.text(x, 312, bot, 10.5, "#26363d", "middle")

    c.zone(20, 354, 1000, 130, "3. 植物细胞生理浓度与常见解离常数坐标（1 nM 约合普通胞质微体积内数十至数百个游离分子）", "#fdf8f0", "#e0d0b4")
    conc_cards = [
        (40, 388, 225, 80, "pM – 低 nM (10^-12 – 10^-9 M)", ["flg22–FLS2 高亲和识别 (~1 nM)", "稀有转录因子或低丰度信使"], "#fffdf9", "#c25915"),
        (282, 388, 225, 80, "100 nM (10^-7 M)", ["静息态胞质游离 Ca2+ (~100 nM)", "典型激酶-底物/蛋白复合体 K_D"], "#fffdf9", "#1f6880"),
        (524, 388, 225, 80, "1–50 μM (10^-6 – 10^-5 M)", ["激动态 Ca2+ 峰值 / 瞬时弱互作", "基础水杨酸与次生代谢物区间"], "#fffdf9", "#236b48"),
        (766, 388, 234, 80, "1–10 mM (10^-3 M)", ["质外体/液泡 Ca2+ (~1 mM, 万倍梯度)", "胞内 ATP (~1–3 mM) / GSH 氧化还原池"], "#fffdf9", "#683894"),
    ]
    for x, y, w, h, t, s, fl, st in conc_cards:
        c.card(x, y, w, h, t, s, fl, st)
    c.footer("定量示意：成熟植物细胞中央大液泡占据 80%–90% 细胞体积，细胞质被挤压为薄层，显著提高质膜—细胞核间的有效信号浓度。")
    c.save("learning-scales-and-orders.svg")

    # 3. Ch00: Thermodynamics & Fractional Occupancy Curve
    c = Canvas(1040, 520, "生物分子结合自由能、解离常数 K_D 与受体占有率对数响应曲线", "Ch00 · ΔG° = RT ln K_D")
    c.zone(22, 62, 460, 418, "A. 非共价结合热力学与分子胶稳定化效应", "#f5f9fb", "#c6dae3")
    # Energy diagram axes
    c.arrow("M72 430 V115", "#163a4a", "arrT", 2.0)
    c.arrow("M72 430 H448", "#163a4a", "arrT", 2.0)
    c.text(56, 126, "G", 13, "#163a4a", "middle", "700")
    c.text(260, 456, "反应坐标（构象接触 → 复合物组装）", 11, "#35505c", "middle")
    # Free state plateau
    c.polyline([(95, 220), (165, 220)], "#163a4a", 3.2)
    c.text(130, 208, "R + L (游离态)", 11, "#163a4a", "middle", "700")
    # Transition curve (uncatalyzed / binary)
    pts_curve1 = []
    for i in range(41):
        t = i / 40
        x = 165 + t * 130
        y = 220 - 75 * math.sin(math.pi * t) + 110 * (t ** 1.6)
        pts_curve1.append((x, y))
    c.polyline(pts_curve1, "#1f6880", 2.5)
    c.polyline([(295, 330), (365, 330)], "#1f6880", 3.2)
    c.text(330, 318, "R·L 二元复合物", 10.5, "#1f6880", "middle", "700")
    # Ternary molecular glue stabilized state (FLS2-flg22-BAK1)
    c.polyline([(295, 330), (335, 398), (430, 398)], "#236b48", 3.0, "6,4")
    c.text(382, 416, "R·L·CoR 三元分子胶态", 10.5, "#236b48", "middle", "700")
    c.arrow("M215 220 V326", "#c25915", "arrO", 1.8)
    c.text(224, 278, "ΔG° = RT ln K_D < 0", 10.5, "#c25915", "start", "700", True)
    c.card(88, 355, 190, 62, "25 °C 定量换算基准", ["K_D 每降低 10 倍 (亲和力升 10 倍)", "ΔG° 约下降 5.7 kJ/mol (1.36 kcal/mol)"], "#fff8ee", "#c25915")

    c.zone(502, 62, 516, 418, "B. 不同 K_D 下的平衡占有率 θ = [L] / ([L] + K_D)", "#ffffff", "#c6dae3")
    px0, py0, pw, ph = 568, 415, 415, 290
    c.arrow(f"M{px0} {py0} V{py0 - ph - 15}", "#163a4a", "arrT", 2.0)
    c.arrow(f"M{px0} {py0} H{px0 + pw + 15}", "#163a4a", "arrT", 2.0)
    # 50% dashed line
    c.polyline([(px0, py0 - ph * 0.5), (px0 + pw, py0 - ph * 0.5)], "#8aa0aa", 1.4, "5,5")
    c.text(px0 - 10, py0 - ph * 0.5 + 4, "0.50", 10.5, "#52656e", "end", "600", True)
    c.text(px0 - 10, py0 - ph + 4, "1.00", 10.5, "#52656e", "end", "600", True)
    c.text(px0 - 10, py0 + 4, "0.00", 10.5, "#52656e", "end", "600", True)
    # log10([L]) from -11 to -3
    for idx, exp_val in enumerate([-11, -9, -7, -5, -3]):
        xx = px0 + (exp_val + 11) / 8 * pw
        c.polyline([(xx, py0), (xx, py0 + 5)], "#163a4a", 1.5)
        lbl = { -11: "10 pM", -9: "1 nM", -7: "100 nM", -5: "10 μM", -3: "1 mM" }[exp_val]
        c.text(xx, py0 + 20, lbl, 10, "#35505c", "middle", "600", True)
    c.text(px0 + pw / 2, py0 + 44, "游离配体浓度 [L]（对数坐标）", 11, "#163a4a", "middle", "700")
    for kd_exp, col, name, dash in [(-9, "#236b48", "K_D = 1 nM (如 PRR-MAMP)", ""), (-7, "#1f6880", "K_D = 100 nM (典型激酶/伴侣)", ""), (-5, "#c25915", "K_D = 10 μM (低亲和代谢信使)", "6,4")]:
        pts = []
        for step in range(81):
            lg = -11 + step * 0.1
            theta = 1.0 / (1.0 + 10 ** (kd_exp - lg))
            pts.append((px0 + (lg + 11) / 8 * pw, py0 - theta * ph))
        c.polyline(pts, col, 2.6, dash)
        kd_x = px0 + (kd_exp + 11) / 8 * pw
        c.circle(kd_x, py0 - ph * 0.5, 4.5, col, "#ffffff")
    c.card(695, 292, 276, 98, "曲线判读核心法则", ["• θ = 0.5 处对应的配体浓度恰等于 K_D", "• 单位点结合从 10% 到 90% 饱和需跨越 81 倍浓度", "• 正协同变构 (Hill n > 1) 可将响应压缩为陡峭开关"], "#f4f9fb", "#1f6880")
    c.footer("概念与数学模型图：质外体酸性 pH 与盐离子强度可通过改变界面残基质子化状态重塑 ΔH 与 ΔS，进而动态调节 K_D。")
    c.save("ch00-binding-thermodynamics-occupancy.svg")

    # 4. Ch01: B-DNA Major vs Minor Groove Base Readout Code
    c = Canvas(1040, 520, "B-DNA 与 A-RNA 糖环几何差异及 DNA 大沟四元氢键识别密码", "Ch01 · Sequence Readout Chemistry")
    c.zone(20, 60, 390, 420, "A. 戊糖环褶皱决定双螺旋大沟可及性", "#f5f9fb", "#c6dae3")
    c.card(42, 98, 346, 155, "B-型双螺旋（天然基因组 DNA 主导构象）", [
        "• 脱氧核糖缺失 2'-OH → 采取 C2'-endo 糖环构象",
        "• 相邻磷酸间距 ≈ 7.0 Å，每圈 10.5 bp，螺距 3.4 nm",
        "• 大沟宽而深（宽 ≈ 11.7 Å），充分暴露碱基对边缘",
        "• WRKY β-楔、bZIP α-螺旋与 TALE 重复均可嵌入大沟"
    ], "#eaf4f8", "#1f6880")
    c.card(42, 272, 346, 186, "A-型双螺旋（双链 RNA 及 DNA-RNA 杂交链）", [
        "• 核糖 2'-OH 空间位阻迫使糖环采取 C3'-endo 构象",
        "• 磷酸间距缩短至 ≈ 5.9 Å，每圈 11 bp，螺旋更粗短",
        "• 大沟极窄而深（仅 ≈ 2.7 Å），蛋白质难以深入读取序列",
        "• DCL 核酸酶与 AGO 蛋白主要依赖骨架几何与分子卡尺识别",
        "• 2'-OH 同时作为内源亲核基团导致 RNA 易在碱液中自水解"
    ], "#fdf5ec", "#c25915")

    c.zone(428, 60, 592, 420, "B. DNA 大沟（高信息量非简并码）vs 小沟（简并码）的供受体矩阵", "#ffffff", "#c6dae3")
    c.text(724, 108, "A=氢键受体(N7/O4/O6/O2) · D=氢键供体(-NH2) · M=疏水甲基(T-C5) · H=非极性氢", 10.5, "#35505c", "middle", "600")
    rows = [
        ("A · T 碱基对", ["A", "D", "A", "M"], ["A", "H", "A"], "#e9f5ee"),
        ("T · A 碱基对", ["M", "A", "D", "A"], ["A", "H", "A"], "#e9f5ee"),
        ("G ≡ C 碱基对", ["A", "A", "D", "H"], ["A", "D", "A"], "#eaf3f6"),
        ("C ≡ G 碱基对", ["H", "D", "A", "A"], ["A", "D", "A"], "#eaf3f6"),
    ]
    badge_col = {"A": "#c25915", "D": "#1f6880", "M": "#236b48", "H": "#7a8c94"}
    c.text(500, 140, "碱基对方向", 11.5, "#163a4a", "middle", "700")
    c.text(685, 140, "大沟边缘四位特征码（4 种组合完全正交区分）", 11.5, "#163a4a", "middle", "700")
    c.text(915, 140, "小沟边缘三位码（方向简并）", 11.5, "#163a4a", "middle", "700")
    for idx, (bp_name, maj, minr, bg) in enumerate(rows):
        yy = 156 + idx * 58
        c.zone(446, yy, 556, 46, "", bg, "#cbdbe3", rx=6)
        c.text(502, yy + 28, bp_name, 12, "#163a4a", "middle", "700", True)
        for j, code in enumerate(maj):
            c.pill(615 + j * 46, yy + 23, 36, 26, code, badge_col[code], "#ffffff", "none", 11.5)
        for j, code in enumerate(minr):
            c.pill(870 + j * 44, yy + 23, 34, 26, code, badge_col[code], "#ffffff", "none", 11.5)
    c.card(446, 396, 556, 68, "序列特异识别与表观修饰门控的结构推论", [
        "• 小沟中 A·T 与 T·A 均呈现 A-H-A 对称图式，故结合小沟的 TBP 主要引发 DNA 弯折而非高特异序列判别",
        "• 胞嘧啶 C5 位甲基化（5mC）恰将大沟第 4 位 H 替换为疏水甲基 M（模拟胸腺嘧啶甲基），直接改变 DAP-seq 转录因子结合谱"
    ], "#f5eff9", "#683894")
    c.footer("结构化学原理示意图：蛋白质侧链（如精氨酸双齿氢键识别鸟嘌呤 N7/O6、谷氨酰胺双齿识别腺嘌呤 N7/N6）在大沟实现单碱基分辨率。")
    c.save("ch01-dna-grooves-base-readout.svg")

    # 5. Ch02: Plant Immune Domains & Biomolecular Condensates (LLPS)
    c = Canvas(1040, 540, "植物免疫受体的模块化结构域组合逻辑与多价无序区驱动的相分离物理相图", "Ch02 · Domains & LLPS")
    c.zone(20, 60, 560, 440, "A. 典型表面与胞内免疫蛋白的模块化结构域拓扑拼装", "#f5f9fb", "#c6dae3")
    archs = [
        ("LRR-RLK (如 FLS2 / EFR)", [("SP", 40, "#7a8c94"), ("胞外 LRR 螺线管", 155, "#1f6880"), ("TM", 38, "#c25915"), ("non-RD 激酶域", 115, "#236b48")]),
        ("LysM-RLK (如 CERK1)", [("SP", 40, "#7a8c94"), ("LysM1-3 几丁质槽", 145, "#2b528c"), ("TM", 38, "#c25915"), ("RD 激酶域", 125, "#163a4a")]),
        ("CC-NLR (如 ZAR1 / Sr35)", [("CC/MADA", 82, "#a82e2e"), ("NB-ARC (NBD-HD1-WHD)", 152, "#1f6880"), ("C端 LRR 传感自抑制弧", 120, "#236b48")]),
        ("TIR-NLR-ID (如 RRS1)", [("TIR 酶域", 76, "#683894"), ("NB-ARC 开关", 118, "#1f6880"), ("LRR", 82, "#236b48"), ("WRKY-ID 诱饵", 82, "#c25915")]),
        ("NPR1 转录共激活枢纽", [("BTB/POZ 二聚化", 104, "#163a4a"), ("ANK 锚蛋白重复", 108, "#1f6880"), ("SA结合域 + 富含无序C端IDR", 146, "#683894")]),
    ]
    for idx, (label, segs) in enumerate(archs):
        yy = 100 + idx * 78
        c.text(38, yy - 6, label, 11.5, "#163a4a", "start", "700")
        c.polyline([(38, yy + 18), (556, yy + 18)], "#8aa0aa", 2.2)
        cur_x = 46
        for s_name, sw, scol in segs:
            c.pill(cur_x + sw / 2, yy + 18, sw, 28, s_name, scol, "#ffffff", "none", 10)
            cur_x += sw + 12

    c.zone(598, 60, 422, 440, "B. 多价相互作用驱动液—液相分离（LLPS）相图", "#ffffff", "#c6dae3")
    gx, gy, gw, gh = 656, 338, 326, 210
    c.arrow(f"M{gx} {gy} V{gy - gh - 12}", "#163a4a", "arrT", 2.0)
    c.arrow(f"M{gx} {gy} H{gx + gw + 12}", "#163a4a", "arrT", 2.0)
    c.text(gx - 34, gy - gh / 2, "互作价态 / 盐或PTM调控", 10.5, "#163a4a", "middle", "700")
    c.text(gx + gw / 2, gy + 26, "蛋白质总浓度 c（超过饱和阈值 c_sat 进入两相共存）", 10.5, "#163a4a", "middle", "700")
    binodal = []
    for i in range(41):
        t = i / 40
        x = gx + 30 + t * 270
        y = gy - 25 - 165 * math.sin(math.pi * t) ** 0.75
        binodal.append((x, y))
    c.polyline(binodal, "#683894", 2.8, "", "#f5eff9")
    c.text(gx + 165, gy - 110, "两相共存区（致密液滴相 + 稀相）", 11, "#683894", "middle", "700")
    c.text(gx + 82, gy - 185, "均一稀溶液相", 10.5, "#52656e", "middle", "600")
    c.polyline([(gx + 85, gy), (gx + 85, gy - 126)], "#a82e2e", 1.6, "5,4")
    c.text(gx + 85, gy + 14, "c_sat", 10, "#a82e2e", "middle", "700", True)
    c.card(618, 380, 382, 102, "活细胞凝聚体实验判读三项严格边界", [
        "1. 35S 强启动子过表达可人为跨过 c_sat 产生非生理聚集伪影",
        "2. FRAP 荧光漂白恢复仅证明分子流动性，不能单独确证相分离功能",
        "3. 须构建破坏多价位点但保留折叠的突变体并在内源丰度验证表型"
    ], "#fdf8eb", "#d49b17")
    c.footer("概念示意图：进化通过外显子改组拼接有限结构域模块；IDR 与模块化结构域协同提供多价弱相互作用界面。")
    c.save("ch02-immune-domains-and-llps.svg")

    # 6. Ch03: DSB Repair & NLR Tandem Cluster Unequal Crossover
    c = Canvas(1040, 520, "植物 DNA 双链断裂修复路径选择与串联重复 NLR 基因簇重组演化", "Ch03 · DSB Repair & NLR Evolution")
    c.zone(20, 60, 485, 420, "A. DNA 双链断裂（DSB）的竞争性修复分子机器", "#f5f9fb", "#c6dae3")
    c.card(145, 94, 235, 48, "DNA 双链断裂（Cas9切割 / 辐射 / 复制坍缩）", ["暴露游离双链末端"], "#fbeeee", "#a82e2e")
    c.arrow("M210 142 L135 190", "#1f6880", "arrB")
    c.arrow("M315 142 L390 190", "#236b48", "arrG")
    c.card(38, 194, 210, 142, "c-NHEJ 非同源末端连接", [
        "• 体细胞 G1/G2 全周期占绝对主导",
        "• Ku70/Ku80 环抱保护断裂末端",
        "• DNA-PK样 / Ligase IV 直接连接",
        "• 易产生 1–数 bp 小插入缺失(Indel)",
        "• 基因敲除与 T-DNA 捕获主要途径"
    ], "#eaf3f6", "#1f6880")
    c.card(272, 194, 215, 142, "HR 同源重组修复", [
        "• 严格受限于 S/G2 期有姐妹染色单体",
        "• MRN–CtIP 5'→3' 末端切除生 3' 单链",
        "• RPA 包裹后置换为 RAD51 核蛋白丝",
        "• 侵入同源模板精确修复（HDR 效率低）",
        "• 植物精准替换常改用碱基/引导编辑"
    ], "#e9f5ee", "#236b48")
    c.card(38, 354, 449, 106, "MMEJ（Pol θ / TMEJ 微同源介导末端连接）在植物 T-DNA 整合中的关键作用", [
        "植物 Pol θ 聚合酶利用断裂端与农杆菌 T-strand 3'/5' 端仅 2–6 nt 微同源序列退火延伸，",
        "是拟南芥等植物基因组捕获整合外源 T-DNA 片段的核心分子引擎（*teb/polq* 突变体阻断整合）。"
    ], "#fff8ee", "#c25915")

    c.zone(522, 60, 498, 420, "B. 串联重复 NLR 基因簇的不等交换与诱饵结构域整合", "#ffffff", "#c6dae3")
    c.text(544, 108, "错位配对同源染色体（串联旁系同源基因 NLR-A / NLR-B / NLR-C）：", 11, "#163a4a", "start", "700")
    for i, (nm, col) in enumerate([("NLR-A", "#1f6880"), ("NLR-B", "#236b48"), ("NLR-C", "#683894")]):
        c.pill(610 + i * 115, 138, 92, 28, nm, col)
        c.pill(668 + i * 115, 192, 92, 28, nm, col)
    c.polyline([(668, 138), (725, 192)], "#a82e2e", 2.4, "5,3")
    c.text(726, 168, "× 减数分裂不等交换", 10.5, "#a82e2e", "start", "700")
    c.arrow("M770 216 V248", "#163a4a", "arrT")
    c.card(544, 254, 454, 96, "重组产物：拷贝数变异 + 嵌合 LRR 识别新特异性", [
        "• 扩增单倍型：NLR-A — [NLR-B/A 嵌合新等位基因] — NLR-B — NLR-C",
        "• 收缩单倍型：拷贝丢失（部分重组嵌合子若破坏 NB-ARC 自抑制将触发杂种坏死）",
        "• 基因转换（Gene conversion）在维持骨架保守的同时重洗 LRR 溶剂暴露残基"
    ], "#f4f9fb", "#1f6880")
    c.card(544, 366, 454, 94, "非典型整合结构域（NLR-ID，约占被子植物 NLR 的 10%）起源", [
        "转座子介导捕获或异位重组将效应子高频攻击的宿主靶标域（如 WRKY、HMA、Kinase）",
        "融合进 NLR 末端作为内置诱饵，并与成对的执行型传感器组成头对头共调控基因对。"
    ], "#f3edf9", "#683894")
    c.footer("机制示意图：体细胞保守修复维护基因组稳定，而亚端粒区富转座子的 NLR 基因簇保留高重组可塑性以应对快速演化的病原体。")
    c.save("ch03-dsb-repair-and-nlr-cluster.svg")

    # 7. Ch04: Nucleosome, Histone Code & H2A.Z Remodeling
    c = Canvas(1040, 510, "核小体组蛋白修饰调控逻辑与植物组蛋白变体 H2A.Z 的温度—免疫门控", "Ch04 · Chromatin & H2A.Z")
    c.zone(20, 60, 500, 410, "A. 组蛋白共价修饰的书写—擦除—阅读闭环", "#f5f9fb", "#c6dae3")
    c.card(42, 96, 138, 108, "Writers 书写器", ["HAT (乙酰转移酶)", "SDG8 (H3K36me3)", "ATX1 (H3K4me3)", "PRC2 (H3K27me3)"], "#eaf3f6", "#1f6880")
    c.card(198, 96, 138, 108, "核小体核心颗粒", ["147 bp 左手超螺旋", "H2A-H2B / H3-H4", "赖氨酸正电荷中和", "或提供特异停靠位"], "#fff8ee", "#c25915")
    c.card(354, 96, 144, 108, "Erasers 擦除器", ["HDA6 / HDA19", "SRT2 (去乙酰化)", "JMJ 家族与 LSD1", "动态重置转录本底"], "#fbeeee", "#a82e2e")
    c.arrow("M180 150 H196", "#1f6880", "arrB")
    c.arrow("M354 150 H338", "#a82e2e", "arrR")
    c.arrow("M267 204 V238", "#236b48", "arrG")
    c.card(42, 242, 456, 102, "Readers 阅读器结构域解码染色质状态", [
        "• 激活态标记：H3K9ac / H3K27ac（Bromodomain 识别）+ TSS 下游 +1 核小体 H3K4me3（PHD 指识别）",
        "• 兼性异染色质：H3K27me3（Polycomb 通路 LHP1 识别，锁死发育与次生代谢基因簇）",
        "• 组成型异染色质：H3K9me2（SUVH4/KYP 书写，与植物 CHG 甲基化形成正反馈环沉默转座子）"
    ], "#e9f5ee", "#236b48")
    c.card(42, 358, 456, 94, "ATP 依赖型染色质重塑机器（DNA 易位酶马达）", [
        "• SWI/SNF（BRM/SYD）：滑移或驱逐核小体暴露顺式元件；SWR1（PIE1/ARP6）：专职将经典 H2A 置换为变体 H2A.Z"
    ], "#f3edf9", "#683894")

    c.zone(538, 60, 482, 410, "B. +1 核小体 H2A.Z 动态驱逐耦合环境温度与免疫响应", "#ffffff", "#c6dae3")
    c.card(562, 102, 434, 148, "18–22 °C 凉爽稳态：SWR1/ARP6 沉积 H2A.Z 紧锁启动子近端", [
        "• +1 核小体富含 H2A.Z，稳定核小体包裹并抑制无病原时的本底泄漏转录",
        "• 病原触发信号后，特异转录因子协同重塑复合物重排核小体，实现高信噪比诱导",
        "• 若敲除 *arp6* 导致全基因组 H2A.Z 丢失，部分植株出现类高温生长与免疫表达紊乱"
    ], "#eaf3f6", "#1f6880")
    c.arrow("M779 250 V284", "#c25915", "arrO", 2.4)
    c.text(792, 272, "升温 (27–28 °C) 或热/免疫重塑因子介入", 10.5, "#c25915", "start", "700")
    c.card(562, 288, 434, 160, "28 °C 温暖环境：INO80 / PIF4-HSFA 协同驱逐 H2A.Z 与权衡重编程", [
        "• 启动子区 H2A.Z 占有率下降，开放热形态建成基因（如生长素合成）的 Pol II 通行",
        "• 同时温度升高削弱水杨酸主控因子 SARD1/CBP60g 凝聚组装与部分 TNL 核内信号复合体",
        "• 揭示植物“高温抑抗”并非单一蛋白热变性，而是染色质可及性与相分离网络的系统切换"
    ], "#fff8ee", "#c25915")
    c.footer("机制示意图：组蛋白修饰本身不直接合成 RNA，而是通过改变核小体动力学与招募效应复合体调控转录能垒。")
    c.save("ch04-nucleosome-histone-h2az-remodeling.svg")

    # 8. Ch05: Plant CG/CHG/CHH Methylation, RdDM & ROS1 Rheostat
    c = Canvas(1040, 540, "植物三序列背景 DNA 甲基化维持网络、RdDM 从头甲基化与 ROS1 去甲基化流变仪", "Ch05 · Epigenome & Priming")
    c.zone(20, 58, 330, 442, "A. 复制后三种序列背景的维持甲基化", "#f5f9fb", "#c6dae3")
    c.card(38, 94, 294, 104, "对称 CG 背景：MET1 + VIM1/2/3", ["VIM 的 SRA 结构域识别半甲基化 CG", "招募 MET1 在新生链对称胞嘧啶补甲基", "基因体 CG 甲基化常见于中等组成型表达基因"], "#eaf3f6", "#1f6880")
    c.card(38, 214, 294, 118, "对称 CHG 背景：CMT3 ⇄ SUVH4/5/6 自强化环", ["CMT3 通过 BAH/Chromo 识别 H3K9me2", "催化 CHG 甲基化；SUVH4 (KYP) 识别 mCHG", "反过来催化 H3K9me2，构成双标记正反馈锁"], "#e9f5ee", "#236b48")
    c.card(38, 348, 294, 132, "非对称 CHH 背景：CMT2 vs DRM2 分工", ["无对称模板链可供半保留复制读取", "• 异染色质长转座子内部：依赖 H3K9me2 招募 CMT2", "• 常染色质边缘短转座子(近基因启动子)：", "  严格依赖小 RNA 引导的 RdDM 持续从头重写"], "#fff8ee", "#c25915")

    c.zone(366, 58, 654, 266, "B. 植物特异双聚合酶 RdDM（RNA 介导的 DNA 甲基化）两臂协同通路", "#ffffff", "#c6dae3")
    c.card(386, 94, 285, 95, "上游：siRNA 生物发生臂（Pol IV 臂）", ["SHH1 识别 H3K9me2 招募 Pol IV 转录短单链前体", "共偶联 RDR2 立即合成 dsRNA → DCL3 切割为 24-nt siRNA", "HEN1 甲基化后装载进细胞质 AGO4/AGO6 并入核"], "#f3edf9", "#683894")
    c.card(710, 94, 290, 95, "下游：染色质靶向甲基化臂（Pol V 臂）", ["SUVH2/9 识别已有甲基化 DNA 招募 DDR 复合体与 Pol V", "Pol V 合成挂在染色质上的长非编码支架 RNA", "AGO4-siRNA 与支架 RNA 碱基配对，精准招募 DRM2"], "#fbeeee", "#a82e2e")
    c.arrow("M671 142 H708", "#683894", "arrP", 2.2)
    c.card(386, 206, 614, 98, "C. 甲基化—去甲基化流变仪（Methylstat）守护邻近转座子的免疫受体基因", [
        "许多 PRR/NLR（如 *RMG1*、*RLP43*）启动子紧邻转座子残迹：RdDM 防止转座子复活，而 5mC DNA 糖基化酶 ROS1 主动切除",
        "蔓延至顺式元件区的 5mC（碱基切除修复替换为未甲基化 C）；同时 *ROS1* 自身启动子含甲基化传感元件 MEMS，甲基化高则激活 *ROS1* 转录。"
    ], "#eef6f9", "#163a4a")

    c.zone(366, 338, 654, 162, "D. 免疫预激（Priming）的表观染色质印记与跨代遗传判读准则", "#fdfcf7", "#ded6be")
    c.card(386, 372, 614, 112, "体细胞 SAR 记忆 vs 真正跨代表观遗传（Transgenerational Epigenetic Inheritance）", [
        "• 初次侵染/NHP 诱导远端叶防御基因启动子预存 H3K4me2/me3、H3K9ac 与开放染色质，基态不耗能转录，二次挑战呈超快放大响应",
        "• 严格验证跨代记忆必须传代至未胁迫 F2/F3 代（排除 F1 胚胎母体直接暴露效应），并通过全基因组测序排除新发遗传突变与转座子新插入"
    ], "#fffaf0", "#b87a19")
    c.footer("机制示意图：植物演化出 Pol IV 与 Pol V 两台专职核 RNA 聚合酶，实现序列特异的转座子精准监控与动态可塑性调节。")
    c.save("ch05-plant-dna-methylation-rddm-ros1.svg")

    # 9. Ch06: Pol II CTD Phosphorylation Cycle & Mediator Bridge
    c = Canvas(1040, 520, "RNA 聚合酶 II 转录循环、CTD 七肽重复磷酸化密码与 Mediator 中介体信号整合", "Ch06 · Pol II & Mediator")
    c.zone(20, 60, 1000, 224, "A. Mediator 中介体复合物连接远端/近端免疫转录因子与核心启动子 PIC 机器", "#f5f9fb", "#c6dae3")
    c.card(44, 108, 210, 96, "特异免疫转录因子激活域", ["NPR1–TGA / SARD1 / MYC2", "结合上游 W-box / as-1 / G-box", "无序激活域招募 Mediator 尾部"], "#e9f5ee", "#236b48")
    c.card(296, 98, 270, 116, "Mediator 中介体 (约 25–30 亚基)", ["• 尾部模块 MED15/MED16/MED25 接收 SA/JA 信号", "• 激酶模块 CDK8 可逆结合调控正负转录输出", "• 中部与头部构象重排直接稳定核心 Pol II"], "#f3edf9", "#683894")
    c.card(608, 108, 386, 96, "核心启动子预起始复合物（PIC）", ["TFIID(TBP) + TFIIA/B/F + Pol II + TFIIE/H", "TFIIH 亚基 XPB 解旋启动子 DNA 形成开放转录泡", "TFIIH 激酶亚基(Kin28/CDKD)磷酸化 CTD Ser5 驱动启动子逃逸"], "#eaf3f6", "#1f6880")
    c.arrow("M254 156 H294", "#236b48", "arrG", 2.2)
    c.arrow("M566 156 H606", "#683894", "arrP", 2.2)
    c.polyline([(50, 246), (990, 246)], "#163a4a", 3.5)
    c.pill(145, 246, 130, 24, "上游增强区 / CRM", "#236b48")
    c.pill(685, 246, 110, 24, "TATA / Y-patch", "#1f6880")
    c.pill(825, 246, 70, 24, "TSS (+1)", "#c25915")

    c.zone(20, 298, 1000, 184, "B. Pol II 最大亚基 NRPB1 C端结构域（CTD：Y1-S2-P3-T4-S5-P6-S7 重复）动态磷酸化坐标", "#ffffff", "#c6dae3")
    # Curves for Ser5P and Ser2P along gene body
    ax_x, ax_y, ax_w, ax_h = 80, 442, 500, 102
    c.arrow(f"M{ax_x} {ax_y} V{ax_y - ax_h - 10}", "#163a4a", "arrT", 1.8)
    c.arrow(f"M{ax_x} {ax_y} H{ax_x + ax_w + 15}", "#163a4a", "arrT", 1.8)
    c.text(ax_x + 40, ax_y + 20, "TSS (5'端)", 10.5, "#163a4a", "middle", "700")
    c.text(ax_x + 250, ax_y + 20, "外显子—内含子基因体延伸区", 10.5, "#35505c", "middle")
    c.text(ax_x + 455, ax_y + 20, "PAS (3'多聚腺苷酸位点)", 10.5, "#163a4a", "middle", "700")
    ser5 = [(ax_x + i * 10, ax_y - 88 * math.exp(-((i - 5) / 11.0) ** 2) * (1 if i >= 2 else i / 2)) for i in range(50)]
    ser2 = [(ax_x + i * 10, ax_y - 84 / (1 + math.exp(-(i - 22) / 5.5)) * (1 if i < 44 else max(0.2, 1 - (i - 44) * 0.14))) for i in range(50)]
    c.polyline(ser5, "#1f6880", 2.8)
    c.polyline(ser2, "#c25915", 2.8, "6,3")
    c.text(ax_x + 115, ax_y - 78, "Ser5-P 峰值 → 招募 5' m7G 加帽酶", 10.5, "#1f6880", "start", "700")
    c.text(ax_x + 280, ax_y - 86, "Ser2-P 升高 → 招募剪接体与 CPSF 3' 切割机器", 10.5, "#c25915", "start", "700")
    c.card(612, 332, 388, 130, "共转录偶联的关键生化意义", [
        "• 未磷酸化 CTD 优先进入 PIC；Ser5P 标志逃离启动子并立即保护新生 5' 端",
        "• P-TEFb (CDKC;2) 催化 Ser2P 推进高速延伸并同步装配剪接与组蛋白甲基化酶",
        "• 磷酸酶 CPL1–CPL4 等擦除 CTD 磷酸，使 Pol II 得以循环回收到下一轮转录"
    ], "#fdf8eb", "#d49b17")
    c.footer("机制示意图：CTD 磷酸化编码将“RNA 合成”与“RNA 加帽、剪接及 3' 端成熟”在毫秒至秒级空间上紧密锁定。")
    c.save("ch06-pol2-ctd-cycle-and-mediator.svg")

    # 10. Ch07: Plant TF Families & EAR-TOPLESS De-repression vs Co-activation
    c = Canvas(1040, 520, "植物免疫核心转录因子识别基序与“去阻遏 vs 共激活”双模态转录开关", "Ch07 · TF Networks & TOPLESS")
    c.zone(20, 60, 440, 420, "A. 植物免疫代表性转录因子家族与顺式元件密码", "#f5f9fb", "#c6dae3")
    tfs = [
        ("WRKY 家族 (如 WRKY33/29)", "β-折叠楔 + Zn2+ 指", "W-box: TTGAC(C/T)", "#1f6880"),
        ("TGA 家族 (TGA2/5/6, bZIP)", "碱性区 + 亮氨酸拉链二聚体", "as-1 / TGACG 元件", "#236b48"),
        ("SARD1 / CBP60g 家族", "植物特异中央 DNA 结合域", "GAAATTT (ICS1/ALD1启动子)", "#683894"),
        ("MYC2/3/4 (bHLH 家族)", "碱性螺旋-环-螺旋四螺旋束", "G-box: CACGTG (JA响应)", "#c25915"),
        ("CAMTA3 / SR1", "CG-1 DNA域 + CaM结合域", "vCGCGb 元件 (钙信号解码)", "#a82e2e"),
    ]
    for idx, (nm, dbd, motif, col) in enumerate(tfs):
        yy = 96 + idx * 74
        c.zone(38, yy, 404, 62, "", "#ffffff", col, rx=6)
        c.text(52, yy + 23, nm, 11.5, col, "start", "700")
        c.text(52, yy + 44, f"结构域：{dbd}", 10.5, "#35505c")
        c.pill(352, yy + 31, 152, 24, motif, col, "#ffffff", "none", 10)

    c.zone(478, 60, 542, 420, "B. 植物激素与免疫基因的两类经典转录切换架构", "#ffffff", "#c6dae3")
    c.card(498, 96, 502, 168, "模式一：EAR 基序—TOPLESS 主动阻遏与配体诱导去阻遏（如茉莉酸 JAZ–MYC2）", [
        "• 静息态：MYC2 已锚定 G-box，但被 JAZ 阻遏蛋白结合；JAZ 经接头蛋白 NINJA 的 EAR 基序(LxLxL)",
        "  招募 TOPLESS (TPL) 四聚体与组蛋白去乙酰化酶 HDA6/HDA19，使局部核小体去乙酰化紧缩沉默",
        "• 激活态：JA-Ile 充当分子胶促 SCF^COI1 泛素化降解 JAZ → TPL-HDAC 解离，MYC2 招募 MED25 瞬间启动转录",
        "• 生化推论：敲除阻遏物 *jaz* 多重突变体表现为组成型激活；而敲除 *myc2* 则丧失诱导能力"
    ], "#fff8ee", "#c25915")
    c.card(498, 282, 502, 178, "模式二：双层门控与配体诱导共激活复合体组装（如水杨酸 NPR1–NPR3/4–TGA）", [
        "• 静息极低 SA：TGA2/5/6 常驻 *PR1* 启动子；NPR4 高亲和结合残余 SA 促进胞内低本底 NPR1 泛素化清除",
        "• 病原诱导高 SA：还原态 NPR1 入核，SA 结合诱导 NPR1 C端自抑制解除并组装为鸟翼状二聚体桥梁，",
        "  同时结合 TGA 转录因子与 CBP/HAC 组蛋白乙酰转移酶及 Mediator，强力驱动系统免疫转录组",
        "• 生化推论：敲除共激活子 *npr1* 导致 *PR1* 诱导完全丧失（与纯去阻遏模型表型极性相反）"
    ], "#eaf3f6", "#1f6880")
    c.footer("调控逻辑对比图：去阻遏模型牺牲部分本底控制换取分钟级急速点火；共激活模型提供高保真信号积分与幅度调制。")
    c.save("ch07-plant-tf-families-and-ear-topless.svg")

    # 11. Ch08: Xanthomonas TALE RVD Code & Executor Trap Promoters
    c = Canvas(1040, 520, "黄单胞菌 TALE 效应子串联重复大沟识别密码与植物“陷阱启动子”抗病工程", "Ch08 · TALE RVD Code")
    c.zone(20, 60, 535, 420, "A. TALE 中央 34-aa 串联重复超螺旋与第 12/13 位 RVD 单碱基密码", "#f5f9fb", "#c6dae3")
    c.card(40, 96, 495, 110, "TALE 三段式蛋白架构（经细菌 III 型分泌系统注入植物并凭 C端 NLS 入核）", [
        "N端分泌与 T0 胸腺嘧啶识别区 ── [12–30 个近乎全同的 34-aa 双螺旋串联重复] ── C端 NLS + 酸性激活域(AD)",
        "每个 34-aa 重复折成两段 α-螺旋，中间环区第 12 位残基稳定环构象，第 13 位残基伸入 DNA 大沟特异识别编码链碱基"
    ], "#eaf3f6", "#1f6880")
    rvds = [
        ("HD (His12-Asp13)", "Asp13 羧基接受胞嘧啶 N4 氨基氢键", "特异识别 C", "#1f6880"),
        ("NI (Asn12-Ile13)", "Ile13 疏水侧链排斥其它碱基并配适腺嘌呤", "特异识别 A", "#236b48"),
        ("NG (Asn12-Gly13)", "Gly13 无侧链消除空间碰撞容纳 C5 甲基", "特异识别 T (及 5mC)", "#c25915"),
        ("NN (Asn12-Asn13)", "Asn13 酰胺与嘌呤环 N7 形成氢键", "识别 G / A (NH 专识 G)", "#683894"),
    ]
    for idx, (rvd, chem, target, col) in enumerate(rvds):
        yy = 222 + idx * 58
        c.zone(40, yy, 495, 48, "", "#ffffff", col, rx=6)
        c.pill(118, yy + 24, 134, 26, rvd, col, "#ffffff", "none", 10.5)
        c.text(196, yy + 28, chem, 10.5, "#26363d")
        c.pill(470, yy + 24, 110, 26, target, "#f0f5f7", col, col, 10.5)

    c.zone(572, 60, 448, 420, "B. 进化攻防反转：感病基因劫持 vs 宿主诱饵启动子抗病", "#ffffff", "#c6dae3")
    c.card(592, 98, 408, 124, "1. 病原菌毒力策略：激活宿主感病基因 *SWEET*", [
        "白叶枯病菌 PthXo1 / AvrXa7 精准结合水稻 *OsSWEET11/14* 启动子 EBE，",
        "强行招募宿主 Pol II 表达糖外排通道，向质外体倾倒蔗糖供菌体繁殖。"
    ], "#fbeeee", "#a82e2e")
    c.card(592, 236, 408, 114, "2. 植物天然反制：演化出陷阱启动子执行抗病基因（Executor R）", [
        "水稻 *Xa27* / *Xa10* 或辣椒 *Bs3* 在编码毒性成孔/黄素单加氧酶上游",
        "埋设与病原 TALE 精确匹配的诱饵 EBE → 病原注入 TALE 即触发局部自杀抗病。"
    ], "#e9f5ee", "#236b48")
    c.card(592, 364, 408, 98, "3. 现代基因编辑育种应用", [
        "• CRISPR 精准删改 *OsSWEET11/13/14* 启动子 EBE（保留内源 TATA 与花粉表达）",
        "• 或在单个内源执行基因上游串联组装多个人工 EBE 陷阱盒实现广谱抗性"
    ], "#fff8ee", "#c25915")
    c.footer("结构与进化示意图：TALE 的“一重复对一碱基”线性密码既解释了植物病理学特异互作，也奠定了 TALEN 基因编辑工具基础。")
    c.save("ch08-tale-rvd-code-and-executor-trap.svg")

    # 12. Ch09: Pre-mRNA Splicing, Alternative Splicing & NMD Gatekeeping of NLRs
    c = Canvas(1040, 520, "前体 mRNA 剪接两步转酯化学、可变剪接与 NMD 监控抑制 NLR 自身免疫门控", "Ch09 · Splicing & NMD")
    c.zone(20, 60, 485, 420, "A. 剪接体催化两步转酯反应与植物内含子保留特征", "#f5f9fb", "#c6dae3")
    c.card(40, 96, 445, 118, "核内剪接体（U1/U2/U4/U5/U6 snRNP）零能耗磷酸二酯键交换", [
        "• 第一步转酯：内含子分支点腺苷酸（Branch-point A）游离 2'-OH 亲核进攻 5' 剪接位点(GU)，",
        "  释放上游外显子 1 的 3'-OH，内含子卷曲成 2',5'-磷酸二酯键套索结构（Lariat）",
        "• 第二步转酯：外显子 1 的 3'-OH 亲核进攻 3' 剪接位点(AG)，无缝连接两外显子并释放套索"
    ], "#eaf3f6", "#1f6880")
    c.card(40, 232, 445, 112, "植物可变剪接（Alternative Splicing）显著区别于动物的特征", [
        "• 动物以“外显子跳跃”为主；植物内含子较短且富含 U，以“内含子保留（Intron retention）”占主导",
        "• 保留内含子常引入提前终止密码子（PTC），要么翻译出截短功能异构体（如部分 TNL 受体调控），",
        "  要么将转录本导向细胞质无义介导的 mRNA 降解（AS-NMD 偶联表达调谐器）"
    ], "#fff8ee", "#c25915")
    c.card(40, 360, 445, 102, "m6A 表观转录组修饰（MTA/MTB 书写 · ECT2/3/4 YTH 阅读器）", [
        "富集于植物 mRNA 终止密码子与 3' UTR 区，调控多聚腺苷酸化位点选择及免疫应激期间转录本相分离缓冲。"
    ], "#f3edf9", "#683894")

    c.zone(522, 60, 498, 420, "B. NMD（UPF1–UPF2–UPF3）作为 NLR 转录本稳态安全阀", "#ffffff", "#c6dae3")
    c.card(544, 98, 454, 152, "无病原静息态：NMD 持续压低含 uORF / 长 3' UTR / 内含子保留的 NLR mRNA", [
        "• 首轮翻译核糖体在提前终止密码子（PTC，距下游外显子连接复合体 EJC >50 nt）或长 3' UTR 停滞",
        "• eRF1/3 招募解旋酶 UPF1，与 EJC 上的 UPF2–UPF3 桥接激活 SMG7 依赖的脱帽与外切酶降解",
        "• 生理功能：防止本底 *NLR* mRNA 过度累积引发受体浓度依赖型自激活"
    ], "#e9f5ee", "#236b48")
    c.arrow("M771 250 V286", "#a82e2e", "arrR", 2.4)
    c.text(784, 272, "细菌 flg22 识别 → MPK3/6 级联诱导 UPF1/3 泛素化降解", 10.5, "#a82e2e", "start", "700")
    c.card(544, 290, 454, 168, "病原入侵态 vs *upf1 / smg7* 遗传突变体的免疫后果", [
        "• PAMP 刺激瞬时抑制 NMD 活性 → 无需等待从头转录，预存的大量 *TNL/CNL* 转录本半衰期倍增，",
        "  迅速补足胞内 NLR 受体池（构成 PTI 增效 ETI 的重要转录后机制）",
        "• 遗传警示：拟南芥 *upf1 pad4* 挽救实验证实，*upf1* 或 *smg7* 严重矮化致死并非单纯基础管家缺陷，",
        "  而是 *RPS6* 等 TNL 转录本失控堆积触发 EDS1/PAD4 依赖的剧烈自身免疫"
    ], "#fbeeee", "#a82e2e")
    c.footer("机制示意图：转录后剪接与 NMD 降解构成了介于染色质转录与核糖体翻译之间的高速可逆缓冲层。")
    c.save("ch09-splicing-as-and-nmd-nlr-gate.svg")

    # 13. Ch10: Plant sRNA Biogenesis, AGO Sorting & phasiRNA/Cross-Kingdom RNAi
    c = Canvas(1040, 530, "植物小 RNA 分子卡尺切割、AGO 5' 核苷酸分选密码与 NLR phasiRNA 缓冲网", "Ch10 · DCL-AGO-RDR & Cross-Kingdom sRNA")
    c.zone(20, 58, 490, 232, "A. 四种 DCL 核酸内切酶的分子卡尺分工 + HEN1 3' 甲基化保护", "#f5f9fb", "#c6dae3")
    dcls = [
        ("DCL1 (核内茎环 pri-miRNA)", "21 nt (少数 22 nt)", "经典转录后切割与翻译抑制", "#1f6880"),
        ("DCL4 (病毒/RDR6 长 dsRNA)", "21 nt siRNA", "抗病毒与 tasi/phasiRNA 首要执行酶", "#236b48"),
        ("DCL2 (次级扩增触发器)", "22 nt siRNA", "招募 RDR6 触发瀑布式次级扩增", "#c25915"),
        ("DCL3 (Pol IV-RDR2 短前体)", "24 nt hc-siRNA", "引导 RdDM 从头 DNA 甲基化", "#683894"),
    ]
    for i, (nm, sz, fn, col) in enumerate(dcls):
        yy = 92 + i * 46
        c.pill(125, yy + 14, 182, 26, nm, col, "#ffffff", "none", 10)
        c.pill(265, yy + 14, 82, 26, sz, "#eef5f8", col, col, 10)
        c.text(316, yy + 18, fn, 10.2, "#26363d")

    c.zone(526, 58, 494, 232, "B. Argonaute (AGO) MID 结构域的 5' 末端首碱基严格分选规则", "#ffffff", "#c6dae3")
    agos = [
        ("AGO1", "5'-U (尿嘧啶)", "加载绝大多数植物 miRNA、tasiRNA 与抗病毒 siRNA，具强切片酶(Slicer)活性", "#1f6880"),
        ("AGO2", "5'-A (腺嘌呤)", "细菌 PAMP/SA 强烈诱导表达，抗病毒第二防线并结合特定 5'-A miRNA(如 miR393*)", "#236b48"),
        ("AGO4/6/9", "5'-A (24 nt)", "核质穿梭加载 DCL3 产生的 24-nt siRNA，配对 Pol V 新生转录本指导 DRM2", "#683894"),
        ("AGO5/10", "5'-C / 结构特异", "AGO5 偏好 5'-C；AGO10 特异诱捕 miR165/166 保护茎尖分生组织", "#c25915"),
    ]
    for i, (ag, nt, desc, col) in enumerate(agos):
        yy = 92 + i * 46
        c.pill(572, yy + 14, 68, 26, ag, col, "#ffffff", "none", 10.5)
        c.pill(658, yy + 14, 88, 26, nt, "#fdf8eb", col, col, 10)
        c.text(712, yy + 18, desc[:32] + ("…" if len(desc) > 32 else ""), 10, "#26363d")

    c.zone(20, 304, 1000, 190, "C. 22-nt miRNA 触发 RDR6–DCL4 生成阶段性 phasiRNA 群体统管百余个 NLR 基因稳态", "#fdfaf3", "#ded5be")
    c.card(40, 342, 280, 130, "1. 22-nt 触发器精准识别保守基序", [
        "miR482 / miR2118 超家族(长 22 nt 而非 21 nt)",
        "靶向编码 CC-NLR / TIR-NLR 保守 P-loop 序列的 mRNA",
        "AGO1 切割后因 22-nt 构象不对称招募 SGS3 与 RDR6"
    ], "#fff8ee", "#c25915")
    c.card(360, 342, 300, 130, "2. 双链化与 21-nt 相位连续切割", [
        "RDR6 以切割片段为模板合成长双链 RNA",
        "DCL4 自切割端起严格每隔 21 bp 连续下刀",
        "产生大量首尾相接的次级 21-nt phasiRNA 池"
    ], "#eaf3f6", "#1f6880")
    c.card(700, 342, 300, 130, "3. 反式压制家族本底 & 病原侵染去抑制", [
        "稳态：phasiRNA 反式沉默同家族数十个旁系 *NLR*，降低生长代谢代价",
        "侵染态：病原 RNA 沉默抑制子或宿主下调 miR482 → 瞬间同步释放全套 NLR 防线"
    ], "#e9f5ee", "#236b48")
    c.arrow("M320 407 H358", "#c25915", "arrO", 2.2)
    c.arrow("M660 407 H698", "#1f6880", "arrB", 2.2)
    c.footer("机制示意图：人工设计 amiRNA 若需精准单基因沉默须保持 21 nt 对称双链；若欲制造 MIGS 多基因反式沉默则故意设计 22 nt 触发器。")
    c.save("ch10-srna-dcl-ago-phasirna-network.svg")

    # 14. Ch11: Ribosome Scanning & TBF1 uORF Translational Gating
    c = Canvas(1040, 520, "真核 43S 核糖体线性扫描模型与植物免疫 *TBF1* uORF 盒的翻译门控工程", "Ch11 · Translation & uORF Gating")
    c.zone(20, 60, 1000, 206, "A. 健康稳态叶片：上游开放阅读框（uORF1/uORF2）劫持扫描核糖体，主编码框（mORF）严密静默", "#f5f9fb", "#c6dae3")
    # mRNA line
    c.polyline([(65, 152), (965, 152)], "#163a4a", 4.0)
    c.circle(65, 152, 14, "#1f6880", "#123240", "m7G", "#ffffff", 9.5)
    c.pill(165, 152, 92, 24, "R-motif (富嘌呤)", "#683894")
    c.pill(295, 152, 92, 28, "uORF1", "#a82e2e")
    c.pill(425, 152, 118, 28, "uORF2 (富 Phe/Trp)", "#a82e2e")
    c.pill(715, 152, 260, 32, "mORF (如 TBF1 或抗病基因 NPR1)", "#95a7b0")
    c.text(945, 140, "AAAA(n)", 11, "#163a4a", "middle", "700", True)
    c.card(190, 90, 360, 42, "43S 扫描核糖体在 uORF2 高效起始并翻译后解离脱落", [], "#fbeeee", "#a82e2e")
    c.arrow("M555 111 Q625 111 645 84", "#a82e2e", "arrR", 2.0, "5,4")
    c.text(720, 106, "核糖体无法抵达下游 AUG → 零泄漏抑制抗病耗能蛋白合成", 11, "#a82e2e", "middle", "700")
    c.text(520, 232, "稳态转录本虽已存在，但因 uORF2 翻译及终止解离，植物完全免除组成型表达免疫蛋白带来的矮化减产代价。", 11, "#35505c", "middle")

    c.zone(20, 280, 1000, 202, "B. 病原侵染分钟级响应：eIF2α 磷酸化 + R-motif 招募 PABP 触发泄露扫描直通 mORF", "#fdfaf3", "#dcd2b8")
    c.polyline([(65, 382), (965, 382)], "#163a4a", 4.0)
    c.circle(65, 382, 14, "#1f6880", "#123240", "m7G", "#ffffff", 9.5)
    c.pill(165, 382, 96, 26, "R-motif + PABP", "#236b48")
    c.pill(295, 382, 92, 26, "uORF1 (跳过)", "#cfdce2", "#52656e", "#8aa0aa", 10)
    c.pill(425, 382, 118, 26, "uORF2 (泄露跨越)", "#cfdce2", "#52656e", "#8aa0aa", 10)
    c.pill(715, 382, 260, 34, "mORF 高速翻译爆发 (TBF1 / snc1 / AtNPR1)", "#236b48")
    c.arrow("M185 352 Q440 302 625 360", "#236b48", "arrG", 2.8)
    c.text(415, 322, "芳香族氨基酸瞬时耗竭 + 三元复合体延迟重装 + PABP 构象辅助 → 跨越 uORF 精准点燃 mORF", 11, "#1c573a", "middle", "700")
    c.text(520, 456, "工程应用（Xu et al., 2017）：将『35S 启动子 + TBF1 5' 前导 uORF 盒』置于 *AtNPR1* 前端导入水稻，兼得广谱抗病与正常千粒重稳产。", 11, "#163a4a", "middle", "600")
    c.footer("机制示意图：uORF 翻译门控的响应速度远快于从头染色质重塑转录，是连接代谢应激与抗病蛋白瞬时合成的精密分子离合器。")
    c.save("ch11-ribosome-scanning-and-uorf-gating.svg")

    # 15. Ch12: ERQC N-Glycosylation (EFR vs FLS2) & Cytosolic HSP90-RAR1-SGT1
    c = Canvas(1040, 530, "跨膜受体内质网 N-糖基化折叠质控循环（ERQC）与胞质 NLR 分子伴侣网络", "Ch12 · ERQC & HSP90-RAR1-SGT1")
    c.zone(20, 58, 535, 432, "A. 内质网腔 CNX/CRT–UGGT 糖蛋白折叠质控循环（为何 EFR 敏感而 FLS2 耐受）", "#f5f9fb", "#c6dae3")
    c.card(42, 94, 225, 76, "1. Sec61 共翻译转运 + OST 糖基化", ["信号肽引导新生 LRR 链入内质网腔", "Asn-X-Ser/Thr 挂上 Glc3Man9GlcNAc2"], "#eaf3f6", "#1f6880")
    c.card(305, 94, 228, 76, "2. 葡萄糖苷酶 I/II 修剪至单葡糖态", ["切除两分子末端葡萄糖生 Glc1Man9", "特异被凝集素伴侣 CRT3 / CNX 捕获折叠"], "#e9f5ee", "#236b48")
    c.arrow("M267 132 H303", "#1f6880", "arrB")
    c.card(165, 198, 250, 88, "3. 折叠传感器 UGGT 的构象质检分流", ["葡萄糖苷酶 II 切去末个 Glc 后：", "• 若已正确折叠 → 经 COPII 囊泡出内质网赴质膜", "• 若仍暴露疏水斑块 → UGGT 重新补加单分子 Glc 返回 CRT3"], "#fff8ee", "#c25915")
    c.arrow("M415 170 L345 196", "#236b48", "arrG")
    c.card(42, 314, 232, 152, "正确折叠：抵达质膜行使其识别功能", [
        "• FLS2（古老保守受体）：氨基酸序列热力学自折叠能力强，在 *crt3* 或 *uggt* 突变体中仍能部分折叠上膜",
        "• EFR（十字花科新近演化受体）：构象成熟高度依赖 CRT3–ERD2b–SDF2 伴侣，突变后完全无法上膜"
    ], "#e9f5ee", "#236b48")
    c.card(294, 314, 239, 152, "持续折叠失败：甘露糖修剪入 ERAD", [
        "• MNS4/MNS5 切除特定甘露糖残基暴露销毁信号",
        "• 经逆向转运通道抽回细胞质泛素化降解",
        "• 过量堆积触发 IRE1 胞质剪接 *bZIP60* 启动 UPR"
    ], "#fbeeee", "#a82e2e")
    c.arrow("M235 286 L180 312", "#236b48", "arrG")
    c.arrow("M345 286 L390 312", "#a82e2e", "arrR")

    c.zone(572, 58, 448, 432, "B. 胞质 HSP90–RAR1–SGT1 三元伴侣维持 NLR 感受态稳态", "#ffffff", "#c6dae3")
    c.card(594, 98, 404, 118, "三元伴侣复合物的结构域精密咬合", [
        "• HSP90（二聚体 ATPase 分子夹）：结合 NLR 的 NB-ARC 与 LRR 界面",
        "• RAR1（含两个锌结合 CHORD 结构域）：桥接 HSP90 N端与 SGT1 CS 结构域",
        "• SGT1（TPR–CS–SGS 三域）：兼具伴侣协同（稳态维持）与联系 SCF 泛素连接酶（周转清除）双重身份"
    ], "#f3edf9", "#683894")
    c.card(594, 238, 404, 116, "热力学“金发姑娘区间（Goldilocks Zone）”约束", [
        "• NLR 必须维持在低能垒自抑制亚稳态：折叠过松则聚集被降解（*rar1* 突变致 RPM1/Rx 蛋白丰度暴跌丧失抗性）",
        "• 若自抑制被点突变过度削弱或 SGT1 介导的周转受损，则跨越能垒发生无配体自激活"
    ], "#fdf8eb", "#d49b17")
    c.card(594, 372, 404, 94, "跨科作物基因工程的伴侣兼容性启示", [
        "将十字花科 *EFR* 转入茄科本氏烟或禾本科作物时，须确保受体宿主的内质网糖基化质控系统能够支持其折叠上膜。"
    ], "#eaf3f6", "#1f6880")
    c.footer("机制示意图：表面 PRR 经内质网分泌途径由糖链编码质控，胞内 NLR 留驻细胞质由 HSP90-RAR1-SGT1 机器控稳。")
    c.save("ch12-erqc-glycosylation-and-hsp90-rar1-sgt1.svg")

    # 16. Ch13: RD vs non-RD Kinase Switch & Phosphatase Brake
    c = Canvas(1040, 520, "真核蛋白激酶双叶催化开关与植物免疫 RD 激酶 vs non-RD 激酶的分子分野", "Ch13 · RD vs non-RD Kinases")
    c.zone(20, 60, 488, 420, "A. 蛋白激酶保守催化裂隙的四大结构元件（以激活态为例）", "#f5f9fb", "#c6dae3")
    c.card(42, 98, 444, 96, "N叶（N-lobe：5 股反平行 β-折叠 + 关键调控 αC 螺旋）", [
        "• P-loop（GxGxxG）：像手指一样扣住 ATP 的 α/β-磷酸基团",
        "• β3 保守赖氨酸（Lys，如 BAK1 K317）：与 αC 螺旋保守谷氨酸（Glu）形成关键催化盐桥",
        "  （注：定点突变此 Lys→Arg/Met 常用于制造激酶失活体，但有时破坏结构稳定性）"
    ], "#eaf3f6", "#1f6880")
    c.card(42, 212, 444, 128, "C叶（C-lobe：全螺旋基座 + 催化环 HRD + 镁螯合环 DFG + 激活环）", [
        "• 催化环天冬氨酸（HRD 中的 Asp，质子受体）：定向抽提底物 Ser/Thr/Tyr 羟基质子发动亲核进攻",
        "  （注：突变催化 Asp→Asn 不影响 ATP 结合与整体折叠，是生化上最干净的 Kinase-dead 设计）",
        "• DFG 基序 Asp：螯合 Mg2+ 定位 ATP γ-磷酸；DFG-in 且疏水脊柱（R-spine）对齐为活性构象"
    ], "#e9f5ee", "#236b48")
    c.card(42, 356, 444, 104, "蛋白磷酸酶（PP2C / PP2A）的动态静息刹车", [
        "静息态下 PP2C38 结合并去磷酸化 BIK1、PLL4/5 抑制主受体；配体激活后 BIK1 反式磷酸化 PP2C38",
        "促使其从受体复合体解离——证明体内磷酸化爆发是“激酶点燃 + 磷酸酶松刹”双向协同的结果。"
    ], "#fbeeee", "#a82e2e")

    c.zone(526, 60, 494, 420, "B. 植物免疫受体的标志性演化特征：non-RD 主受体与 RD 共受体分工", "#ffffff", "#c6dae3")
    c.card(548, 98, 450, 166, "RD 激酶（催化天冬氨酸前紧邻精氨酸 Arg-Asp，如 BAK1 / CERK1 / BRI1 / BIK1）", [
        "• 结构约束：催化环带正电的 Arg 侧链排斥未磷酸化激活环，抑制基础催化",
        "• 激活机制：激活环（Activation loop）Thr/Ser 发生磷酸化后，带 -2 价负电的磷酸根",
        "  与该 Arg 形成紧密电荷中和盐桥，一举锁定催化裂隙进入高周转率强催化态",
        "• 生理定位：充当高功率信号放大引擎（共受体 BAK1 与胞质转导枢纽 RLCK 均为 RD 激酶）"
    ], "#eaf3f6", "#163a4a")
    c.card(548, 282, 450, 178, "non-RD 激酶（缺失该精氨酸，替换为 Cys/Gly/Phe-Asp，如 FLS2 / EFR / XA21）", [
        "• 跨基因组规律（Dardick et al., 2012）：动植物识别病原体的表面 PRR 压倒性富集 non-RD 激酶",
        "• 生化特征：体外自磷酸化与反式催化活性显著弱于 RD 激酶，部分甚至演化为近假激酶支架",
        "• 机制优势：本身维持极低本底催化噪音防止误触发免疫损伤；唯有胞外配体充当分子胶",
        "  招募强活性 RD 共受体（如 BAK1）进入同一复合体后，方由 BAK1 触发反式磷酸化引爆下游信号"
    ], "#fff8ee", "#c25915")
    c.footer("结构生化对比图：区分 RD 与 non-RD 激酶仅需比对第 VIb 亚域催化天冬氨酸紧邻上游第 1 位残基是否为精氨酸(R)。")
    c.save("ch13-rd-vs-nonrd-kinase-switch.svg")

    # 17. Ch14: Ubiquitin Topologies & Hormone Molecular Glue E3 Receptors
    c = Canvas(1040, 530, "泛素链拓扑密码与植物免疫激素的配体依赖型 E3 泛素连接酶受体机制", "Ch14 · Ubiquitin Code & Molecular Glues")
    c.zone(20, 58, 470, 432, "A. E1–E2–E3 级联与多聚泛素链拓扑决定靶蛋白命运", "#f5f9fb", "#c6dae3")
    c.card(40, 94, 430, 88, "三酶硫酯传递链与两类 E3 催化机理", [
        "E1(ATP腺苷酸化激活Ub) → E2(活性Cys硫酯) → E3 识别底物：",
        "• RING / U-box (PUB家族)：作变构支架促 Ub 直接由 E2 转给底物 Lys；• HECT / RBR：经 E3 自身 Cys 共价中间体"
    ], "#eaf3f6", "#1f6880")
    ub_codes = [
        ("K48 连接多聚链", "紧凑球状四聚以上构象 → 被 26S 蛋白酶体 Rpn10/Rpn13 识别解折叠降解（如 PUB25/26 清除未激活 BIK1）", "#a82e2e"),
        ("K63 连接多聚链", "开放线性伸展构象 → 不进蛋白酶体，充当质膜受体(如 FLS2)内吞进入多泡体液泡降解或信号组装信号", "#236b48"),
        ("M1 线性链 / 单泛素化", "首尾肽键相连或单位点修饰 → 调控染色质组蛋白状态(H2Bub1 促防御基因转录延伸)与蛋白定位", "#683894"),
    ]
    for idx, (tp, desc, col) in enumerate(ub_codes):
        yy = 200 + idx * 90
        c.card(40, yy, 430, 76, tp, [desc[:36], desc[36:]], "#ffffff", col)

    c.zone(508, 58, 512, 432, "B. 植物激素感知的分子胶（Molecular Glue）与浓度梯度泛素开关", "#ffffff", "#c6dae3")
    c.card(530, 94, 468, 172, "1. SCF^COI1 感知 (+)-7-iso-JA-Ile：小分子填补受体凹槽粘合 JAZ 阻遏子", [
        "• 无激素时：F-box 蛋白 COI1 的 LRR 顶端口袋存在开放疏水缺口，无法稳定抓牢 JAZ",
        "• JA-Ile 结合后：激素下部嵌入 COI1 口袋，外露极性基团恰与 COI1 共同拼出完整高亲和结合面，",
        "  将 JAZ 的 Jas degron 短肽死死锁在复合体上（K_D 跃升数个数量级）→ 26S 蛋白酶体迅速清除 JAZ",
        "• 丁香假单胞菌分泌冠菌素（Coronatine）正是在立体化学上高度拟态 (+)-7-iso-JA-Ile 劫持气孔张开"
    ], "#fff8ee", "#c25915")
    c.card(530, 284, 468, 186, "2. CRL3^NPR3/NPR4 与 NPR1 协同解码水杨酸（SA）空间浓度梯度", [
        "• NPR3（低亲和 SA 受体）与 NPR4（极高亲和 SA 受体）均为 CRL3 复合体的 BTB 底物识别亚基",
        "• 病灶中心（超高 SA，触发 ETI）：SA 结合激活低亲和力 CRL3^NPR3 降解抑死因子 NPR1 → 放行局部 HR 细胞死亡",
        "• 病灶外围与远端系统叶（中等 SA）：SA 结合反而破坏高亲和力 NPR4 与 NPR1 的互作（解除降解），",
        "  且 SA 未达激活 NPR3 的高阈值 → 全长 NPR1 得以大量存活并变构为转录共激活因子保护周边活组织"
    ], "#e9f5ee", "#236b48")
    c.footer("机制示意图：植物基因组编码逾千个 E3 底物识别亚基，将蛋白降解机器转化为高灵敏度的小分子激素受体与免疫稳态传感器。")
    c.save("ch14-ubiquitin-topologies-and-molecular-glues.svg")

    # 18. Ch15: Cysteine Redox Ladder & Pathogen Effector Unconventional PTMs
    c = Canvas(1040, 530, "蛋白质半胱氨酸氧化还原构象开关与病原效应子催化的四大非常规共价修饰", "Ch15 · Redox & Effector PTMs")
    c.zone(20, 58, 445, 432, "A. 半胱氨酸巯基氧化还原阶梯与 NPR1 寡聚—单体转换", "#f5f9fb", "#c6dae3")
    c.card(40, 96, 405, 118, "微环境降低 pKa 生成高核亲和性硫醇阴离子（Cys-S⁻）", [
        "• 轻度 H2O2 氧化：Cys-S⁻ → 次磺酸 Cys-SOH（可逆传感中间体，调控 RBOHD 与激酶）",
        "• 谷胱甘肽化 / 二硫键：Cys-SOH + RSH → 分子间二硫键 Cys-S-S-Cys",
        "• 一氧化氮 GSNO 修饰：形成 S-亚硝基化 Cys-SNO；过度氧化生 -SO2H/-SO3H 则不可逆失活"
    ], "#eaf3f6", "#1f6880")
    c.card(40, 234, 405, 234, "NPR1 的氧化还原双向平衡（Mou et al., 2003; Tada et al., 2008）", [
        "• 静息胞质储库：NPR1 借 Cys82 / Cys216 等分子间二硫键维持大分子量寡聚体滞留胞质",
        "• 促寡聚维持臂：GSNO 催化 Cys156 S-亚硝基化，促进二硫键交联防止储库耗竭",
        "• 促单体释放臂：SA 积累触发细胞还原电势回升并诱导硫氧还蛋白 TRX-h3 / TRX-h5，",
        "  特异性还原分子间二硫键释放 NPR1 单体（或活性二聚单元）经核孔进入细胞核",
        "• 实验要点：非还原 SDS-PAGE（不加 DTT/β-ME）提取时必须加入碘乙酰胺（IAM）封闭游离 -SH，",
        "  否则破膜接触空气氧会人为产生裂解后二硫键交联伪影"
    ], "#e9f5ee", "#236b48")

    c.zone(482, 58, 538, 432, "B. 病原细菌效应子对宿主免疫节点的非常规生化共价手术", "#ffffff", "#c6dae3")
    ptms = [
        ("1. 赖氨酸 / 丝苏氨酸乙酰化 (PopP2 / HopZ1a)", "利用宿主辅因子 IP6 变构激活乙酰转移酶活，共价转移乙酰基修饰 WRKY DNA 结合域关键 Lys（中和正电荷阻断结合 W-box；并触发 RRS1-R 整合诱饵激活）", "#1f6880"),
        ("2. 丝/苏氨酸单磷酸尿苷酸化 (AvrAC / XopAC)", "以 UTP 为供体将 UMP 共价挂载于 BIK1 / RIPK 激活环保守 Ser/Thr 羟基上，用庞大核苷酸基团物理封死上游激酶磷酸化位点（植物演化出 PBL2-RKS1-ZAR1 诱饵识别）", "#683894"),
        ("3. 精氨酸/天冬酰胺 ADP-核糖基化 (HopF2 / AvrRpm2)", "劈开宿主 NAD+ 将庞大的 ADP-核糖基团共价转移至 MKK5、RIN4 或组蛋白表面，阻断激酶对 MAPK 的识别或改变 RIN4 构象触发 RPM1 监控", "#c25915"),
        ("4. 磷酸苏氨酸裂解酶不可逆 β-消除 (HopAI1)", "并非普通磷酸酶水解还原为 -OH，而是直接断裂 C-O 键脱去 H3PO4，将 MPK3/MPK6 双磷酸化环 pThr 永久转化为含 C=C 双键的脱氢丁氨酸，彻底废除重新磷酸化可能", "#a82e2e"),
    ]
    for idx, (t, d, col) in enumerate(ptms):
        yy = 94 + idx * 96
        c.card(502, yy, 498, 84, t, [d[:40], d[40:80], d[80:]], "#fdfcfc", col)
    c.footer("生物化学机制图：鉴定未知效应子酶活常依赖高分辨串联质谱精确测定修饰肽段特征质量偏移（如乙酰化 +42.01 Da、UMP化 +306.03 Da、β-消除 -97.98 Da）。")
    c.save("ch15-cysteine-redox-and-effector-ptms.svg")

    # 19. Ch16: Plant Endomembrane TGN/EE Hub, FLS2 Endocytosis & Polar SNARE Secretion
    c = Canvas(1040, 530, "植物内膜系统 TGN/EE 双重枢纽、受体配体诱导内吞降解与极性 SNARE 外泌", "Ch16 · Membrane Trafficking")
    c.zone(20, 58, 1000, 70, "质外体与病原穿透界面（Apoplast / Fungal Penetration Peg）", "#eef6f2", "#bcd8c9")
    c.zone(20, 128, 1000, 34, "质膜（Plasma Membrane · PI(4)P / PI(4,5)P2 富集 & Remorin/Flotillin 固醇纳米微区）", "#ebd4a7", "#b59148", rx=0)
    c.zone(20, 162, 1000, 330, "细胞质内膜囊泡分选网络（Cytosol）", "#fafbfc", "#cfdce2")

    c.card(48, 188, 275, 118, "1. 配体激活态 FLS2 的内吞信号衰减臂", [
        "• 静息态 FLS2 经组成型内吞与再循环维持膜表面丰度",
        "• 结合 flg22 并经 BAK1/PUB12/13 修饰后，经网格蛋白(CME)",
        "  及动力蛋白 DRP2B 剪切入胞，汇入 TGN/EE",
        "• ESCRT 复合体识别泛素信号将其分选入多泡体(MVB)腔内小泡"
    ], "#eaf3f6", "#1f6880")
    c.card(378, 224, 278, 110, "植物特有核心交汇站：TGN / EE", [
        "高尔基体反面管网同时充当早期内体（区别于动物独立 EE）：",
        "精准分流『新合成上膜蛋白』『再循环受体』与『送往液泡降解货物』",
        "（注：Brefeldin A 在拟南芥根部形成 BFA 小体即阻断 ARF-GEF）"
    ], "#fff8ee", "#c25915")
    c.card(708, 188, 286, 124, "2. 极性防御外泌臂（PEN1 SNARE 四螺旋束拉链）", [
        "• TGN 分泌囊泡携带 R-SNARE（VAMP721/722）定向运往侵染点",
        "• 与质膜靶位 Qa-SNARE（PEN1/SYP121）及 Qb/Qc（SNAP33）",
        "  拉链式拧成极稳定的反式四螺旋束，克服脂膜排斥能垒融合",
        "• 定向倾倒胼胝质前体、抗菌肽与含 sRNA 胞外囊泡构筑乳突"
    ], "#e9f5ee", "#236b48")
    c.card(195, 366, 300, 104, "中央液泡（Lytic Vacuole · pH 5.2–5.5）", [
        "MVB 外膜与液泡膜融合，腔内小泡连同激活态 FLS2",
        "被酸性水解酶彻底降解，实现表面受体脱敏与周转重置",
        "（Concanamycin A 抑制 V-ATPase 可使降解货物在液泡显影堆积）"
    ], "#f3edf9", "#683894")
    c.card(545, 366, 448, 104, "内质网—高尔基体正向生物合成给养臂（ER → COPII → Golgi）", [
        "新合成并经 ERQC 质检合格的 PRR、细胞壁修饰酶与 PR1 防御蛋白经 Sar1-COPII 出芽进入高尔基体，",
        "完成复杂植物 N-聚糖高尔基体修饰（β1,2-木糖与核心 α1,3-岩藻糖）后输送至 TGN/EE 枢纽。"
    ], "#f5f9fb", "#163a4a")
    c.arrow("M323 255 L376 270", "#1f6880", "arrB")
    c.arrow("M445 334 L365 364", "#683894", "arrP")
    c.arrow("M656 265 L706 250", "#236b48", "arrG")
    c.arrow("M850 188 V126", "#236b48", "arrG", 2.6)
    c.arrow("M185 128 V186", "#1f6880", "arrB", 2.6)
    c.footer("细胞生物学拓扑图：动物细胞的 TGN 与早期内体（EE）在空间上分离，而植物细胞将二者高度整合于同一动态细胞器 TGN/EE。")
    c.save("ch16-endomembrane-trafficking-snare-endocytosis.svg")

    # 20. Ch17: Membrane Potential, Resistosome Ca2+ Funnel & TIR Nucleotide Second Messengers
    c = Canvas(1040, 540, "植物质膜超极化电化学梯度、抗病小体钙孔道与 TIR 核苷酸第二信使催化化学", "Ch17 · Bioelectricity & TIR NADase")
    c.zone(20, 58, 465, 442, "A. 植物质膜电化学驱动力与两类免疫钙内流通道", "#f5f9fb", "#c6dae3")
    c.card(40, 94, 425, 118, "万倍浓度差 × 超极化膜电位（ΔΨ ≈ -150 mV）双重内吸驱动力", [
        "• 质膜 P 型 H+-ATPase（AHA1/2）消耗 ATP 向质外体泵出 H+（维持质外体 pH 5.4 与高负电位）",
        "• 质外体 [Ca2+] ≈ 1 mM vs 静息胞质 [Ca2+] ≈ 100 nM（相差 10,000 倍）",
        "• 一旦通道开启，电势梯度与化学浓度梯度同向叠加，无需耗能即可引发毫秒级剧烈 Ca2+ 内流"
    ], "#eaf3f6", "#1f6880")
    c.card(40, 230, 425, 116, "PTI 瞬时受控钙通道：OSCA1.3 / CNGC2-4 / GLR2.7-2.9", [
        "• BIK1 直接磷酸化保卫细胞 OSCA1.3 N端环与叶肉 CNGC/GLR，产生持续数分钟的振荡钙峰",
        "• 伴随阴离子通道 SLAC1/SLAH3 外流 Cl⁻/NO3⁻ 及 H+ 内流，引发快速质膜去极化与质外体碱化"
    ], "#fff8ee", "#c25915")
    c.card(40, 364, 425, 116, "ETI 持续成孔型钙通道：ZAR1 / Sr35 五聚体与 NRG1.1/ADR1 辅助小体", [
        "• 五个 N端 α1 螺旋翻出拼成跨膜漏斗，孔道内壁酸性负电环（如 ZAR1 Glu11）特异筛选吸引 Ca2+/Mg2+",
        "• 产生持续数小时的高幅胞质 Ca2+ 洪流，重塑膜脂并越过细胞死亡不可逆阈值（Glu11Ala 消除通道活性）"
    ], "#fbeeee", "#a82e2e")

    c.zone(502, 58, 518, 442, "B. TIR 结构域催化 NAD+ 与核酸生成免疫小分子信使变构激活 EDS1 枢纽", "#ffffff", "#c6dae3")
    c.card(524, 94, 474, 122, "效应子诱导 TNL（如 RPP1 / ROQ1）四聚体化组装不对称 TIR 活性酶中心", [
        "• 单个游离 TIR 结构域无酶活；四聚体组装使两个相邻 TIR 头尾相接拼出完整底物结合槽",
        "• 保守催化谷氨酸（Catalytic Glu）亲核协助裂解 NAD+ 烟酰胺糖苷键，生成高活性 ADPR 氧碳鎓中间体",
        "• 同时植物 TIR 还具备水解双链 RNA/DNA 环化生成 2',3'-cAMP / 2',3'-cGMP 正反馈增效信使的第二酶活"
    ], "#f3edf9", "#683894")
    c.arrow("M670 216 L625 256", "#1f6880", "arrB", 2.2)
    c.arrow("M845 216 L890 256", "#a82e2e", "arrR", 2.2)
    c.card(524, 260, 226, 218, "分支一：pRib-AMP / pRib-ADP", [
        "特异嵌入『EDS1–PAD4』异源二聚体",
        "EP 结构域间的碱性配体口袋 →",
        "诱导 PAD4 构象外翻暴露结合面 →",
        "招募辅助受体『ADR1 (RNL)』寡聚成孔 →",
        "主司水杨酸合成放大与基础/系统免疫抵抗"
    ], "#eaf3f6", "#1f6880")
    c.card(768, 260, 230, 218, "分支二：ADPr-ATP / di-ADPR", [
        "更大体积双核苷酸衍生物特异契合",
        "『EDS1–SAG101』较宽的口袋 →",
        "诱导 SAG101 变构暴露特异界面 →",
        "招募辅助受体『NRG1 (RNL)』寡聚上膜成孔 →",
        "主司强烈超敏程序性细胞死亡（HR）执行"
    ], "#fbeeee", "#a82e2e")
    c.footer("生物化学机制图（Huang et al., 2022; Jia et al., 2022）：TNL 并非自身成孔，而是作为信号诱导酶合成小分子别构激活剂驱动下游 RNL 成孔。")
    c.save("ch17-electrochemical-gradient-tir-nadase-messengers.svg")

    # 21. Ch18: Nuclear Pore RanGTP Cycle & Chloroplast-Cytosol Isochorismate SA Biosynthesis
    c = Canvas(1040, 530, "核孔复合体 RanGTP 定向转运循环与叶绿体—细胞质跨区室水杨酸合成酶学闭环", "Ch18 · Nucleocytoplasmic & Organelle Signaling")
    c.zone(20, 58, 475, 432, "A. Importin–RanGTP 梯度驱动免疫蛋白单向入核热力学机器", "#f5f9fb", "#c6dae3")
    c.card(40, 94, 435, 114, "细胞质侧（低 RanGTP / 高 RanGDP：胞质 RanGAP 激活 GTP 水解）", [
        "• 含碱性核定位信号（NLS）的货物（如还原态 NPR1、SNC1、EDS1、激活态 MAPK）",
        "  高亲和结合受体 Importin-α（如 MOS6）与运载蛋白 Importin-β",
        "• Importin-β 表面疏水斑块可逆溶解穿过核孔中央 FG-Nups（如 MOS3/Nup96）相分离水凝胶屏障"
    ], "#eaf3f6", "#1f6880")
    c.arrow("M257 208 V246", "#1f6880", "arrB", 2.6)
    c.text(270, 232, "跨越核孔复合体（NPC · 被动扩散上限 ≈ 40–60 kDa）", 10.5, "#163a4a", "start", "700")
    c.card(40, 250, 435, 132, "细胞核侧（高 RanGTP：染色质锚定因子 RCC1/RanGEF 持续装填 GTP）", [
        "• 核内高浓度 RanGTP 直接结合 Importin-β，通过变构竞争迫使货物蛋白在核内定量卸载释放",
        "• 空载的 Importin-β·RanGTP 返回胞质后经 RanGAP 水解为 RanGDP，重置下一轮捕获能力",
        "• 核输出受体 CRM1/XPO1 则相反：必须在核内协同结合『RanGTP + 富亮氨酸 NES 货物』方能出核"
    ], "#e9f5ee", "#236b48")
    c.card(40, 396, 435, 76, "遗传学验证：核质分配比直接决定免疫激活阈值", [
        "点突变破坏 *SNC1*/*RPS4*/*NPR1* 的 NLS 或敲除 *mos3/mos6* 阻断核积累，即可彻底废除相应抗病转录与细胞死亡。"
    ], "#fff8ee", "#c25915")

    c.zone(512, 58, 508, 432, "B. 拟南芥异分支酸途径合成水杨酸（SA）的叶绿体—胞质接力酶学链条", "#ffffff", "#c6dae3")
    c.zone(532, 94, 468, 146, "叶绿体基质与内被膜（Chloroplast Stroma & Envelope）", "#edf7ef", "#9cc7a7")
    c.card(552, 124, 215, 96, "1. ICS1 / SID2（异分支酸合酶）", ["由 SARD1/CBP60g 转录诱导", "将莽草酸途径中间体分支酸(Chorismate)", "异构化转化为异分支酸(Isochorismate)"], "#ffffff", "#236b48")
    c.card(792, 124, 188, 96, "2. EDS5（被膜 MATE 转运蛋白）", ["定位于叶绿体内被膜", "将合成的异分支酸跨膜转运", "输出至细胞质基质"], "#ffffff", "#1f6880")
    c.arrow("M767 172 H790", "#236b48", "arrG", 2.2)
    c.arrow("M886 220 V262", "#1f6880", "arrB", 2.4)
    c.zone(532, 258, 468, 214, "细胞质基质（Cytosol · 最终完成芳构化消除步骤）", "#fdfaf3", "#dfd3b6")
    c.card(552, 288, 428, 90, "3. PBS3（GH3.12 酰基腺苷酸合成酶）+ EPS1（BAHD 酰基转移酶样裂解酶）", [
        "• PBS3 消耗 ATP 将异分支酸与 L-谷氨酸偶联生成关键不稳定中间体『异分支酸-9-谷氨酸 (IC-9-Glu)』",
        "• IC-9-Glu 既可发生自发非酶化学分解，更由 EPS1 催化高效消除丙酮酸与谷氨酸，生成水杨酸（SA）"
    ], "#ffffff", "#c25915")
    c.card(552, 392, 428, 66, "负反馈自限闭环：终产物 SA 可竞争性结合并抑制胞质 PBS3 酶活，防止过度积累毒害宿主", [
        "同时 DMR6（SA 5-羟化酶）与 UGT74F1/UGT76B1 糖基转移酶将游离活性 SA 转化为失活储存态 SAG。"
    ], "#fbeeee", "#a82e2e")
    c.footer("跨区室生化图（Rekhter et al., 2019; Torrens-Spence et al., 2019）：厘清 PBS3 在胞质修饰异分支酸，终结了困扰植物学界二十年的末端合成之谜。")
    c.save("ch18-npc-ran-cycle-chloroplast-sa-and-hr.svg")

    # 22. Ch19: Golden Gate / MoClo 4-bp Syntax & Agrobacterium T-DNA Polar Transfer
    c = Canvas(1040, 530, "Type IIS 酶驱动的 Golden Gate / MoClo 模块化组装语法与农杆菌 T-DNA 跨界极性整合", "Ch19 · MoClo & T-DNA Delivery")
    c.zone(20, 58, 520, 432, "A. Type IIS 内切酶（BsaI / BpiI）外侧切割与植物 MoClo 标准四碱基粘端语法", "#f5f9fb", "#c6dae3")
    c.card(40, 94, 480, 108, "为什么 Golden Gate 能单管等温循环无痕拼接 6–10 个元件？", [
        "• 经典 IIP 酶（EcoRI）在回文识别位点内部切割，连接后原酶切位点保留（不可同管边切边连且留疤痕）",
        "• Type IIS 酶（BsaI：GGTCTC(1/5)）在非对称识别序列外侧切割，产生可由设计者自由指定的 4-nt 突出粘端；",
        "  正确拼接后两侧 BsaI 识别序列随载体骨架废片脱落，终产物对 BsaI 完全免疫，反应向终点不可逆推进"
    ], "#eaf3f6", "#1f6880")
    c.text(280, 224, "植物合成生物学通用 Phytobrick / MoClo Level 1 转录单元标准融合边界：", 11, "#163a4a", "middle", "700")
    syntax = [("GGAG", "#683894"), ("Promoter", "#e9f5ee"), ("AATG", "#a82e2e"), ("CDS (ATG...)", "#eaf3f6"), ("GCTT", "#c25915"), ("C-Tag", "#fff8ee"), ("CGCT", "#1f6880"), ("Terminator", "#f3edf9"), ("CGAA", "#236b48")]
    cur = 40
    for item, col in syntax:
        is_ovh = len(item) == 4
        w = 44 if is_ovh else 62
        if is_ovh:
            c.pill(cur + w / 2, 256, w, 24, item, col, "#ffffff", "none", 9.5)
        else:
            c.pill(cur + w / 2, 256, w, 30, item, col, "#163a4a", "#7898a6", 9.5)
        cur += w + 5
    c.card(40, 294, 480, 176, "MoClo 三级层级迭代与元件“驯化（Domestication）”黄金操作准则", [
        "• Level 0（元件库）：克隆前须检查目的基因内部是否含天然 BsaI / BpiI 识别位点，通过同义点突变消除（驯化）",
        "• Level 1（单转录单元）：用 BsaI + T4 连接酶组装完整基因表达盒（蓝白斑或 ccdB 致死反筛空载）",
        "• Level 2（多基因双元载体）：切换正交酶 BpiI 将『抗病基因1 + 抗病基因2 + 报告基因 + 植物筛选盒』一次性堆叠",
        "• 高保真粘端配对：严禁在同一反应中使用回文粘端（如 ATAT 会自连）或仅差 1 碱基的易错配粘端组合"
    ], "#fff8ee", "#c25915")

    c.zone(556, 58, 464, 432, "B. 根癌农杆菌单链 T-strand 极性递送与载体左右边界设计铁律", "#ffffff", "#c6dae3")
    c.card(576, 94, 424, 118, "1. 伤源酚类诱导与右边界（RB）起始极性切割", [
        "• 植物伤口释放乙酰丁香酮（AS）在偏酸 pH 下激活农杆菌膜传感器 VirA → 磷酸化 VirG",
        "• 核酸内切酶 VirD1/VirD2 在双元载体 25-bp 右边界（RB）下链切口，VirD2 共价键结合于 5' 端，",
        "  沿 RB → LB 方向置换剥离单链 T-strand 并引领其经 IV 型分泌通道注入植物细胞"
    ], "#e9f5ee", "#236b48")
    c.card(576, 228, 424, 118, "2. 胞质护航入核与植物基因组微同源整合", [
        "• 大量单链结合蛋白 VirE2 沿途包裹 T-strand 形成电话线状核蛋白复合体，抵御植物外切核酸酶降解",
        "• VirD2 自身携带真核双分型 NLS 招募植物 Importin-α 牵引 5'(RB) 端率先进核",
        "• 依赖植物内源 Pol θ (TMEJ) 在染色体自然双链切口处完成随机位点整合（常伴随多拷贝串联）"
    ], "#eaf3f6", "#1f6880")
    c.card(576, 362, 424, 108, "3. 为什么植物抗生素/除草剂抗性筛选盒必须紧靠左边界（LB）？", [
        "由于 5' 端（RB 侧）受共价结合的 VirD2 严密护盾，而裸露的 3' 端（LB 侧）在传递与整合中极易遭植物",
        "3'→5' 外切核酸酶啃噬截短：将筛选标记置于 LB 侧，凡能在筛选板上存活的植株，其上游 RB 侧目的基因必完整。"
    ], "#fbeeee", "#a82e2e")
    c.footer("分子克隆工程图：理解 RB→LB 的 5'→3' 单链递送极性，是正确排布大片段多基因抗病双元载体元件顺序的物理依据。")
    c.save("ch19-golden-gate-moclo-and-agrobacterium-tdna.svg")

    # 23. Ch20: SpCas9 R-loop vs Base Editing (CBE/ABE) vs Prime Editing (pegRNA)
    c = Canvas(1040, 530, "植物基因组精准编辑三代分子机器对比：双链切割、单碱基脱氨与逆转录引导编辑", "Ch20 · CRISPR, CBE/ABE & Prime Editing")
    c.zone(20, 58, 322, 432, "一代：SpCas9 / Cas12a 核酸酶 (DSB)", "#f5f9fb", "#c6dae3")
    c.card(36, 94, 290, 176, "PAM 扫描先行 → 种子区拉链 R-loop", [
        "• SpCas9 先识别非靶标链 5'-NGG-3' PAM，",
        "  局部解旋双链测试 PAM 近端 8–12 nt 种子区配对",
        "• 完全配对引发 HNH 域（切互补靶标链）与",
        "  RuvC 域（切非靶标链）构象激活，在 PAM 上游",
        "  3 bp 处产生平末端双链断裂（DSB）",
        "• Cas12a 识别 TTTV PAM，远端交错切生 5' 粘端"
    ], "#eaf3f6", "#1f6880")
    c.card(36, 288, 290, 180, "植物编辑优势与局限", [
        "• 最擅长：移码敲除感病基因（如六倍体小麦 *TaMLO* A/B/D 三同源同步失活）",
        "• 顺式工程：双 sgRNA 微缺失切除启动子感病元件（EBE）或抑制性 uORF",
        "• 局限：依赖宿主易错 NHEJ，难以高效率精确写入指定氨基酸点突变"
    ], "#ffffff", "#1f6880")

    c.zone(358, 58, 324, 432, "二代：单碱基编辑器 CBE 与 ABE (免 DSB)", "#fdfaf3", "#ded4bc")
    c.card(374, 94, 292, 186, "Cas9 切口酶 nCas9(D10A) + 单链脱氨酶", [
        "• 仅切开靶标链诱导宿主以被编辑链为模板修复，完全避免双链断裂与染色体易位",
        "• CBE（胞嘧啶脱氨酶 APOBEC/A3A + UGI）：",
        "  在 R-loop 泡窗口(约第 4–8 位)将 C 脱氨为 U，UGI 阻断 UNG 切除，复制后实现 C·G → T·A",
        "• ABE（定向进化腺苷脱氨酶 TadA8e）：",
        "  将单链 DNA 中 A 脱氨为次黄嘌呤 I（聚合酶读作 G），高纯度实现 A·T → G·C"
    ], "#fff8ee", "#c25915")
    c.card(374, 298, 292, 170, "设计约束与旁观者效应（Bystander edit）", [
        "• 仅能完成 4 种转换突变（C↔T, A↔G），无法完成颠换或小片段插入缺失",
        "• 若编辑窗口内同时存在多个 C 或 A，易发生连带旁观者脱氨，需核查同义/错义影响"
    ], "#ffffff", "#c25915")

    c.zone(698, 58, 322, 432, "三代：引导编辑器 Prime Editing (检索并重写)", "#f6f9f6", "#c4dbc9")
    c.card(714, 94, 290, 196, "nCas9(H840A) 融合逆转录酶 + pegRNA", [
        "• H840A 切口酶仅在含 PAM 的非靶标链切出游离 3'-OH 末端",
        "• 工程化 pegRNA 的 3' 延长段包含两部分：",
        "  ① 引物结合位点（PBS, 8–15 nt）：与被切口链杂交充当逆转录引物；",
        "  ② 逆转录模板（RTT）：携带目标突变信息，由融合 M-MLV 逆转录酶直接写入新 DNA 瓣",
        "• 经 3' 瓣平衡置换与错配修复永久写入基因组"
    ], "#e9f5ee", "#236b48")
    c.card(714, 308, 290, 160, "植物增强型 ePE 改造策略", [
        "• 可实现全部 12 种碱基互换及数十 bp 精准标签/基序插入（如原位植入抗病识别表位）",
        "• 植物中需加装 3' 结构化 RNA 基序（evopreQ1）保护 pegRNA 防外切降解，并优化密码子与逆转录酶热活性"
    ], "#ffffff", "#236b48")
    c.footer("基因工程原理对比图：从“剪刀破坏编码框”进阶至“脱氨化学改字”与“逆转录原位重写”，使人工定向进化作物免疫受体成为现实。")
    c.save("ch20-crispr-cas-cbe-abe-prime-editing.svg")

    # 24. Ch21: SEC Chromatogram, SPR Kinetics & ITC Isotherm
    c = Canvas(1040, 530, "重组蛋白尺寸排阻层析（SEC）质控图谱与 SPR / ITC 生物物理定量曲线判读", "Ch21 · Protein Purification & Biophysics")
    c.zone(20, 58, 490, 432, "A. 尺寸排阻层析（凝胶过滤 SEC）分辨聚集体、寡聚抗病小体与单体", "#f5f9fb", "#c6dae3")
    sx, sy, sw, sh = 74, 356, 405, 225
    c.arrow(f"M{sx} {sy} V{sy - sh - 10}", "#163a4a", "arrT", 1.9)
    c.arrow(f"M{sx} {sy} H{sx + sw + 12}", "#163a4a", "arrT", 1.9)
    c.text(sx - 12, sy - sh + 10, "A280", 10.5, "#163a4a", "end", "700", True)
    c.text(sx + sw / 2, sy + 28, "洗脱体积 V_e (mL · Superose 6 Increase 10/300 GL 示意)", 10.5, "#163a4a", "middle", "700")
    sec_pts = []
    for i in range(121):
        v = 6.0 + i * 0.14  # 6 to 22.8 mL
        px = sx + (v - 6.0) / 16.8 * sw
        agg = 0.34 * math.exp(-((v - 8.3) / 0.45) ** 2)
        oli = 0.88 * math.exp(-((v - 12.2) / 0.65) ** 2)
        mon = 0.56 * math.exp(-((v - 16.4) / 0.62) ** 2)
        sec_pts.append((px, sy - (agg + oli + mon) * sh))
    c.polyline(sec_pts, "#1f6880", 2.7)
    # Monomer resting state dashed
    rest_pts = []
    for i in range(121):
        v = 6.0 + i * 0.14
        px = sx + (v - 6.0) / 16.8 * sw
        mon = 0.90 * math.exp(-((v - 16.4) / 0.62) ** 2)
        rest_pts.append((px, sy - mon * sh))
    c.polyline(rest_pts, "#236b48", 2.0, "6,4")
    c.text(sx + 56, sy - 92, "V_0 空隙排阻峰", 10, "#a82e2e", "middle", "700")
    c.text(sx + 56, sy - 77, "(可溶错误折叠大聚集体)", 9.5, "#a82e2e", "middle")
    c.text(sx + 152, sy - 206, "~850 kDa 激活态五聚体峰", 10.5, "#1f6880", "middle", "700")
    c.text(sx + 266, sy - 208, "~160 kDa 静息态单体峰", 10.5, "#236b48", "middle", "700")
    c.card(42, 396, 446, 78, "生化纯化第一铁律：严禁收集 V_0 排阻峰开展下游互作或酶活实验", [
        "大分子越早出峰，小分子进入填料孔道越晚出峰；V_0 (≈8 mL) 处洗脱蛋白虽在离心上清不沉淀，",
        "但实为暴露疏水表面的无活性大聚集体，在 Pull-down 中会产生严重的非特异粘附假阳性。"
    ], "#fbeeee", "#a82e2e")

    c.zone(526, 58, 494, 212, "B. SPR / BLI 实时动力学传感图（拆解结合速率 k_on 与解离速率 k_off）", "#ffffff", "#c6dae3")
    bx, by, bw, bh = 584, 232, 230, 126
    c.arrow(f"M{bx} {by} V{by - bh - 8}", "#163a4a", "arrT", 1.8)
    c.arrow(f"M{bx} {by} H{bx + bw + 10}", "#163a4a", "arrT", 1.8)
    c.polyline([(bx + 105, by), (bx + 105, by - bh)], "#8aa0aa", 1.3, "4,4")
    for amp, k_on, col in [(0.92, 0.045, "#163a4a"), (0.68, 0.032, "#1f6880"), (0.40, 0.020, "#52adc9")]:
        pts = []
        for t in range(106):
            pts.append((bx + t, by - amp * (1 - math.exp(-k_on * t)) * bh))
        y_end = by - pts[-1][1]
        for t in range(105):
            pts.append((bx + 105 + t, by - y_end * math.exp(-0.018 * t)))
        c.polyline(pts, col, 2.2)
    c.text(bx + 52, by + 18, "进样结合相 (k_on)", 10, "#1f6880", "middle", "700")
    c.text(bx + 158, by + 18, "缓冲液解离相 (k_off)", 10, "#c25915", "middle", "700")
    c.card(830, 96, 174, 152, "动力学分辨优势", ["K_D = k_off / k_on", "两个突变体纵有相同", "K_D，亦可能一者慢进", "慢出，另一者快进快出", "(如激酶底物瞬时碰撞)"], "#eaf3f6", "#1f6880")

    c.zone(526, 282, 494, 208, "C. ITC 等温滴定量热 S 型积分曲线（自由溶液无标签直接测 ΔH、N 与 K_D）", "#ffffff", "#c6dae3")
    ix, iy, iw, ih = 584, 452, 230, 124
    c.arrow(f"M{ix} {iy} V{iy - ih - 8}", "#163a4a", "arrT", 1.8)
    c.arrow(f"M{ix} {iy} H{ix + iw + 10}", "#163a4a", "arrT", 1.8)
    itc_pts = [(ix + i * 5.5, iy - ih * (0.92 / (1 + math.exp((i - 19) / 3.0)) + 0.04)) for i in range(40)]
    c.polyline(itc_pts, "#236b48", 2.6)
    c.polyline([(ix + 104, iy), (ix + 104, iy - ih * 0.5)], "#a82e2e", 1.4, "4,3")
    c.text(ix + 104, iy + 18, "拐点化学计量比 N = 1.0", 10, "#a82e2e", "middle", "700")
    c.card(830, 318, 174, 152, "ITC 质控铁律", ["• 平台落差直接给出 ΔH", "• 拐点斜率求算 K_D", "• 注射器与样品池须经", "  完全同一批次缓冲液", "  透析排除离子稀释热"], "#e9f5ee", "#236b48")
    c.footer("实验生物物理图：联用 SEC（均一度）、BN-PAGE（寡聚态）与 ITC/SPR（热力学与动力学常数），构成体外重组生化的完整证据闭环。")
    c.save("ch21-sec-chromatogram-and-biophysical-kinetics.svg")

    # 25. Ch22: Cryo-EM Gold-Standard FSC & AlphaFold3 PAE Matrix Interpretation
    c = Canvas(1040, 530, "单颗粒冷冻电镜金标准 FSC 分辨率判据与 AlphaFold 预测对齐误差（PAE）矩阵审读", "Ch22 · Cryo-EM & AlphaFold3")
    c.zone(20, 58, 485, 432, "A. 单颗粒 Cryo-EM 半集独立重构 FSC = 0.143 与局部密度可解释边界", "#f5f9fb", "#c6dae3")
    fx, fy, fw, fh = 76, 304, 395, 186
    c.arrow(f"M{fx} {fy} V{fy - fh - 10}", "#163a4a", "arrT", 1.9)
    c.arrow(f"M{fx} {fy} H{fx + fw + 12}", "#163a4a", "arrT", 1.9)
    c.text(fx - 10, fy - fh + 6, "1.0", 10, "#35505c", "end", "600", True)
    c.polyline([(fx, fy - fh * 0.143), (fx + fw, fy - fh * 0.143)], "#a82e2e", 1.6, "5,4")
    c.text(fx - 8, fy - fh * 0.143 + 4, "0.143", 10, "#a82e2e", "end", "700", True)
    fsc_pts = [(fx + i * 7.8, fy - fh * (1.0 / (1 + math.exp((i - 32) / 4.2)))) for i in range(50)]
    c.polyline(fsc_pts, "#1f6880", 2.8)
    cross_x = fx + 39.6 * 7.8
    c.circle(cross_x, fy - fh * 0.143, 5, "#a82e2e", "#ffffff")
    c.polyline([(cross_x, fy), (cross_x, fy - fh * 0.143)], "#a82e2e", 1.4, "3,3")
    c.text(cross_x, fy + 18, "全局分辨率 3.1 Å (空间频率 1/d)", 10.5, "#a82e2e", "middle", "700")
    c.card(40, 342, 445, 132, "审读冷冻电镜结构论文的三级分辨率铁律", [
        "• > 4.5 Å：仅能定位结构域整体轮廓与 α-螺旋圆筒走向，严禁断言侧链氢键互作",
        "• 3.2–4.0 Å：可追踪多肽主链与大体积芳香族侧链，界面关键接触须配生化点突变验证",
        "• ≤ 2.8 Å（局部核心区）：清晰分辨侧链构象、ATP/ADP 镁离子及有序配位水分子；",
        "  注意：全局 3.1 Å 结构的柔性外周 LRR 或孔道末端局部密度可能仅有 5–6 Å"
    ], "#eaf3f6", "#1f6880")

    c.zone(522, 58, 498, 432, "B. AlphaFold-Multimer / AlphaFold3 跨链互作预测的 PAE 二维矩阵判读", "#ffffff", "#c6dae3")
    # Draw two contrasting 2x2 PAE matrices: True rigid complex vs False/flexible interaction
    # Left PAE: True effector-target complex
    mx1, my1, msz = 562, 122, 168
    c.text(mx1 + msz / 2, my1 - 10, "高置信真实互作复合物 (ipTM = 0.86)", 10.5, "#236b48", "middle", "700")
    c.zone(mx1, my1, msz, msz, "", "#ffffff", "#163a4a", rx=2)
    # Chain A (0..96), Chain B (96..168)
    c.zone(mx1 + 2, my1 + 2, 94, 94, "", "#1d6f42", "none", rx=0)      # A-A low error
    c.zone(mx1 + 98, my1 + 98, 68, 68, "", "#1d6f42", "none", rx=0)    # B-B low error
    c.zone(mx1 + 98, my1 + 2, 68, 94, "", "#2e8b57", "none", rx=0)     # A-B dark green!
    c.zone(mx1 + 2, my1 + 98, 94, 68, "", "#2e8b57", "none", rx=0)     # B-A dark green!
    c.text(mx1 + 48, my1 + 52, "宿主受体域 A", 10, "#ffffff", "middle", "700")
    c.text(mx1 + 132, my1 + 136, "效应子 B", 10, "#ffffff", "middle", "700")
    c.text(mx1 + 132, my1 + 52, "跨链低PAE", 9.5, "#ffffff", "middle", "700")
    c.text(mx1 + 132, my1 + 67, "(< 4 Å)", 9.5, "#d8f5e3", "middle", "700")

    # Right PAE: Two folded domains with no fixed interface (white off-diagonal)
    mx2, my2 = 812, 122
    c.text(mx2 + msz / 2, my2 - 10, "无固定互作 / 假阳性碰撞 (ipTM = 0.28)", 10.5, "#a82e2e", "middle", "700")
    c.zone(mx2, my2, msz, msz, "", "#ffffff", "#163a4a", rx=2)
    c.zone(mx2 + 2, my2 + 2, 94, 94, "", "#1d6f42", "none", rx=0)
    c.zone(mx2 + 98, my2 + 98, 68, 68, "", "#1d6f42", "none", rx=0)
    c.zone(mx2 + 98, my2 + 2, 68, 94, "", "#f2f6f3", "#d4e0d7", rx=0)  # Pale/white high error
    c.zone(mx2 + 2, my2 + 98, 94, 68, "", "#f2f6f3", "#d4e0d7", rx=0)
    c.text(mx2 + 48, my2 + 52, "各自折叠好", 10, "#ffffff", "middle", "700")
    c.text(mx2 + 48, my2 + 67, "(高 pLDDT)", 9.5, "#d8f5e3", "middle")
    c.text(mx2 + 132, my2 + 52, "高误差白区", 9.5, "#a82e2e", "middle", "700")
    c.text(mx2 + 132, my2 + 67, "(> 25 Å)", 9.5, "#a82e2e", "middle", "700")

    c.card(544, 314, 456, 160, "计算结构筛查与人工免疫受体工程（Pikobodies）黄金准则", [
        "• 严禁仅看三维渲染图中两蛋白贴在一起就声称互作（AlphaFold 总会把输入的两条链摆在同一坐标系内）",
        "• 必须同时满足：界面 pLDDT > 70、跨链非对角区块 PAE 呈深色低误差(<5 Å) 且 ipTM > 0.70–0.75",
        "• Foldseek 将三维局部几何映射为 3Di 字母表，可在序列同源性 <15% 时聚类病原保守结构效应子家族",
        "• Pikobody 工程：将高亲和识别病毒/效应子的羊驼纳米抗体(VHH)精准替换水稻 Pikm-1 的 HMA 诱饵域"
    ], "#fdf8eb", "#d49b17")
    c.footer("结构与 AI 预测判读图：实验冷冻电镜与 AlphaFold3 互为验证，点突变破坏预测界面盐桥/疏水核是体内因果验证的决定性桥梁。")
    c.save("ch22-cryoem-fsc-and-alphafold-pae-readout.svg")

    # 26. Ch23: Tn5 Tagmentation (ATAC/CUT&Tag), Ribo-seq 3-nt Periodicity & snRNA-seq UMI
    c = Canvas(1040, 530, "高活性 Tn5 原位标签化、核糖体印迹三碱基周期性与植物单细胞核 UMI 分子捕获化学", "Ch23 · Molecular Capture Omics")
    c.zone(20, 58, 326, 432, "A. Tn5 转座酶标签化（ATAC-seq & CUT&Tag）", "#f5f9fb", "#c6dae3")
    c.card(36, 94, 294, 152, "切割与接头的单步偶联消除多步建库损耗", [
        "• 高活性 Tn5 二聚体预装载测序接头 P5 / P7",
        "• ATAC-seq：直接插入无核小体阻挡的开放顺式区(ACR)",
        "• CUT&Tag：抗体定位靶蛋白后，Protein A–Tn5 锚定靶标旁，",
        "  加入 Mg2+ 瞬间原位切下靶标染色质并自动挂好双端接头",
        "• 免超声破碎与连接步骤，低至数百个纯化植物细胞核即可建库"
    ], "#eaf3f6", "#1f6880")
    # ATAC insert size nucleosome ladder plot
    ax, ay, aw, ah = 62, 430, 244, 128
    c.arrow(f"M{ax} {ay} V{ay - ah - 6}", "#163a4a", "arrT", 1.7)
    c.arrow(f"M{ax} {ay} H{ax + aw + 8}", "#163a4a", "arrT", 1.7)
    atac_pts = []
    for i in range(81):
        bp = i * 8  # 0 to 640 bp
        val = 0.92 * math.exp(-((bp - 68) / 28) ** 2) + 0.56 * math.exp(-((bp - 205) / 36) ** 2) + 0.28 * math.exp(-((bp - 395) / 42) ** 2)
        atac_pts.append((ax + i * 3.0, ay - val * ah))
    c.polyline(atac_pts, "#1f6880", 2.4)
    c.text(ax + 26, ay - 118, "<100bp NFR", 9.5, "#1f6880", "middle", "700")
    c.text(ax + 82, ay - 76, "~200bp 单核小体", 9.5, "#236b48", "middle", "700")
    c.text(ax + aw / 2, ay + 22, "合格植物细胞核 ATAC 插入片段周期图谱", 10, "#163a4a", "middle", "700")

    c.zone(360, 58, 322, 432, "B. 核糖体印迹测序（Ribo-seq）解码真实翻译态", "#fdfaf3", "#ded4bc")
    c.card(376, 94, 290, 152, "RNase I 足迹保护与 P 位点三碱基周期性", [
        "• 放线菌酮冻结延伸核糖体 → RNase I 消化裸露 RNA",
        "• 80S 核糖体腔内保护精确 ~28–30 nt mRNA 足迹(RPF)",
        "• 真实翻译中的核糖体每次严格移动 1 个密码子(3 nt)，",
        "  故 P 位点读数呈现强烈的『强—弱—弱』三碱基周期性",
        "• 可直接测算翻译效率 TE = RPF / RNA-seq 并发现免疫小肽"
    ], "#fff8ee", "#c25915")
    # 3-nt phasing bar plot
    rx, ry = 398, 428
    c.arrow(f"M{rx} {ry} V{ry - 125}", "#163a4a", "arrT", 1.7)
    c.arrow(f"M{rx} {ry} H{rx + 242}", "#163a4a", "arrT", 1.7)
    for idx in range(12):
        frame = idx % 3
        bh_val = 98 if frame == 0 else (18 if frame == 1 else 12)
        col = "#c25915" if frame == 0 else "#cbd8df"
        bx_i = rx + 14 + idx * 18
        c.zone(bx_i, ry - bh_val, 12, bh_val, "", col, "none", rx=2)
    c.text(rx + 120, ry + 22, "Frame 0 主阅读框显著富集（排除非编码粘附伪影）", 10, "#c25915", "middle", "700")

    c.zone(696, 58, 324, 432, "C. 植物单核捕获（snRNA-seq）与 UMI 去扩增偏倚", "#f6f9f6", "#c4dbc9")
    c.card(712, 94, 292, 184, "绕开细胞壁酶解应激：冷冻抽核 + 液滴双编码", [
        "• 叶片酶解原生质体需 1.5–3 h，会强烈人为诱导类 PTI 基因；",
        "  液氮速冻刀片切碎瞬间释放细胞核，忠实定格侵染原位转录态",
        "• 微流控油包水液滴内凝胶珠引物结构：",
        "  [PCR柄]—[16nt 细胞条形码 CB]—[12nt 随机分子标签 UMI]—[Oligo(dT)]",
        "• CB 区分每个细胞核；UMI 在逆转录首步给每条原始 mRNA 烙上唯一身份证"
    ], "#e9f5ee", "#236b48")
    c.card(712, 296, 292, 174, "UMI 折叠去重消除 PCR 指数扩增失真", [
        "• 单细胞起始 RNA 极微量，须经十余轮 PCR 扩增才能上机测序",
        "• 若原始细胞仅 2 条转录本（UMI-A 与 UMI-B），PCR 后分别扩成",
        "  80 条与 15 条读数 → 按『相同基因 + 相同 CB + 相同 UMI』折叠后，",
        "  准确还原真实捕获分子计数 = 2，彻底消除 GC 与长度扩增偏差"
    ], "#ffffff", "#236b48")
    c.footer("前沿组学化学原理图：把握建库第一步的酶促/化学捕获机制，是分辨生物学真实信号与测序文库系统伪影的根本。")
    c.save("ch23-tn5-cuttag-riboseq-and-snrnaseq-umi.svg")

    # 27. Toolkit Mutagenesis Motif Map
    c = Canvas(1040, 540, "植物免疫核心蛋白结构域定点诱变（失活 Loss-of-Function vs 自激活 Gain-of-Function）设计全景图", "Toolkit · Site-Directed Mutagenesis")
    rows_tk = [
        ("1. 蛋白激酶催化域 (Kinase Domain, 如 BAK1 / BIK1 / MPK6)", [
            ("β3 Lys → Arg/Met", "破坏 ATP 定位盐桥(失活，偶降稳态)", "#1f6880"),
            ("HRD 催化 Asp → Asn", "消除质子受体(最稳健 Kinase-dead)", "#236b48"),
            ("激活环 Ser/Thr → Ala", "阻断磷酸化激活(不可磷酸化态)", "#683894"),
            ("激活环 Ser/Thr → Asp/Glu", "部分模拟负电激活态(须实测验证)", "#c25915"),
        ]),
        ("2. NLR 受体中央核苷酸开关与 N端成孔域 (CC-NB-ARC-LRR, 如 ZAR1 / Sr35 / NRC2)", [
            ("α1 MADA Glu11 → Ala", "保留五聚体组装但消除Ca2+孔道与HR", "#236b48"),
            ("P-loop GK[T/S] Lys → Arg/Ala", "阻断 ADP/ATP 结合(彻底失活 LoF)", "#1f6880"),
            ("Walker B Asp-Glu → Ala", "干扰 Mg2+ 与 ATP 水解周转", "#683894"),
            ("MHD 基序 Asp → Val / His→Ala", "模拟 ATP 态打破自抑制(强烈自激活 GoF)", "#a82e2e"),
        ]),
        ("3. TIR 酶学结构域与 RING / U-box E3 泛素连接酶 (如 RPP1 / PUB13 / AvrPtoB)", [
            ("TIR 催化环 Glu → Ala", "废除 NADase 与 2',3'-cNMP 合成及免疫活性", "#1f6880"),
            ("AE / BB-loop 界面突变", "阻断 TIR 头尾自缔合组装活性中心", "#683894"),
            ("RING/U-box E2界面 Trp/Ile→Ala", "不破坏折叠但阻断招募 E2-Ub(连接酶失活)", "#236b48"),
            ("RING 螯合锌 Cys/His → Ala", "注意：拆毁锌指骨架常致蛋白整体错误折叠", "#a82e2e"),
        ]),
    ]
    for r_idx, (header, items) in enumerate(rows_tk):
        zy = 62 + r_idx * 150
        c.zone(20, zy, 1000, 136, header, "#f5f9fb" if r_idx % 2 == 0 else "#fdfaf3", "#c6dae3")
        for c_idx, (mut, eff, col) in enumerate(items):
            cx = 36 + c_idx * 244
            c.card(cx, zy + 36, 232, 86, mut, [eff[:19], eff[19:]], "#ffffff", col, mono_sub=False)
    c.footer("分子设计速查图：所有体内功能缺失点突变体均须同步开展免疫印迹（WB）证实突变未导致重组蛋白本底降解消失。")
    c.save("toolkit-mutagenesis-motif-map.svg")

    return len(list(OUT.glob("*.svg")))


if __name__ == "__main__":
    total = render_all()
    print(f"Successfully rendered and XML-validated {total} SVG figures in {OUT}")
