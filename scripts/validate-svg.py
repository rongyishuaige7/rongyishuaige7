#!/usr/bin/env python3
"""Validate local profile SVG assets without rendering or network access."""

import base64
from datetime import date
import json
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET

SVG_NAMESPACE = "{http://www.w3.org/2000/svg}"
FORBIDDEN_TAGS = {"script", "foreignObject", "iframe", "image", "use", "animate", "animateTransform", "set"}
FORBIDDEN_VALUE = re.compile(r"(?:javascript:|data:|https?://)", re.IGNORECASE)
FORBIDDEN_STYLE = re.compile(r"(?:@import|javascript:|data:|https?://)", re.IGNORECASE)
EXPECTED_ASSETS = {
    "badge-yiclaude.svg",
    "badge-studio.svg",
    "badge-x.svg",
    "badge-guide.svg",
    "badge-hardware.svg",
    "hardware-strip-dark.svg",
    "hardware-strip-light.svg",
    "dsh-card-dark.svg",
    "dsh-card-light.svg",
    "hero-dark.svg",
    "hero-light.svg",
    "yiclaude-arch-dark.svg",
    "yiclaude-arch-light.svg",
    "hero-still.svg", "yiclaude-arch-still.svg", "hardware-strip-still.svg",
    "dsh-card-still.svg", "dsh-card-mobile.svg", "dsh-card-mobile-still.svg",
    "hero-mobile.svg", "hero-mobile-still.svg",
    "yiclaude-arch-mobile.svg", "yiclaude-arch-mobile-still.svg",
    "hardware-strip-mobile.svg", "hardware-strip-mobile-still.svg",
    "divider-isolate.svg", "divider-isolate-mobile.svg",
    "divider-tools.svg", "divider-tools-mobile.svg",
    "divider-lab.svg", "divider-lab-mobile.svg",
    "terminal-dark.svg", "terminal-light.svg", "terminal-still.svg",
    "terminal-mobile.svg", "terminal-mobile-still.svg",
}
THEME_PAIRS = (
    ("hero-dark.svg", "hero-light.svg"),
    ("yiclaude-arch-dark.svg", "yiclaude-arch-light.svg"),
    ("dsh-card-dark.svg", "dsh-card-light.svg"),
    ("hardware-strip-dark.svg", "hardware-strip-light.svg"),
    ("terminal-dark.svg", "terminal-light.svg"),
)
# Pairs rendered by scripts/render-svg.py must match element for element.
GENERATED_PAIRS = {"hero-dark.svg", "yiclaude-arch-dark.svg", "dsh-card-dark.svg", "hardware-strip-dark.svg", "terminal-dark.svg"}
GEOMETRY_ATTRIBUTES = (
    "id",
    "class",
    "d",
    "x",
    "y",
    "width",
    "height",
    "cx",
    "cy",
    "r",
    "rx",
    "transform",
    "stroke-dashoffset",
)
# The Yi盘 card follows the homepage featured card: summary, tags, repo button and status
# on the left, the diagram in its own panel on the right. In the diagram the local nodes
# sit inside the dashed U 盘 boundary and the cloud model outside it, linked to the
# workspace in both directions.
FLOW_CARD_TEXT = {
    "card-copy": ("YIClaude", "本地原生 Claude 隔离工作台", "系统级沙箱与硬件指纹隔离，", "代码 100% 保留在本地磁盘。"),
    "card-tags": ("系统级沙箱", "Fail-Closed 出口"),
    "card-cta": ("访问 yiclaude.cc",),
    "card-status": ("macOS / Win",),
}
FLOW_LOCAL_IDS = {"drive-boundary", "continuity-rail", "flow-context", "step-retrieve", "flow-workspace", "step-generate", "flow-output"}
FLOW_CLOUD_IDS = {"flow-cloud", "link-request", "link-result"}
FLOW_TITLES = ("本地源码与项目", "系统级隔离舱", "CLI + 隔离浏览器")
# The npm snapshot stays outside the animated functional illustration. All five
# variants read the same data; export formats and trend ranges remain visible.
DSH_CARD_TEXT = {
    "card-copy": ("DSH Usage", "DeepSeek Harness 用量插件", "按项目统计会话用量"),
    "card-tags": ("Token", "开发时长", "预估费用"),
    "card-cta": ("查看仓库",),
    "card-status": ("npm · MIT",),
    "card-metrics": ("近 30 天下载", "npm 最新版本"),
    "npm-as-of": ("统计截至",),
}
DSH_VIEWS = ("项目总览", "开发时间线", "用量趋势", "账户余额")
DSH_PANEL_TEXT = {
    "card-views": DSH_VIEWS,
    "session-source": ("会话记录",),
    "project-grouping": ("按项目归集",),
    "flow-caption": ("功能示意",),
}
DSH_VIEW_FACTS = {1: "CSV/JSON 导出", 3: "近 7 / 30 / 90 天", 4: "账户余额查询"}
NPM_STATS = Path("data/npm-stats.json")
NPM_STATS_KEYS = {"package", "downloads_last_month", "downloads_start", "downloads_end", "latest", "version_count"}
NPM_PACKAGE = "@rongyi7/dsh-stats"
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
SEMVER = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?")
PRIMARY_BADGES = {"badge-yiclaude.svg", "badge-guide.svg"}
# Every badge uses the card font stack and 10px labels; outlined badges follow the page theme.
SECONDARY_BADGES = {"badge-studio.svg", "badge-x.svg", "badge-hardware.svg"}
BADGE_LABEL_SIZE = "10"
MAX_BADGE_BYTES = 20 * 1024
# The hero may embed raster media only as base64 WebP (GitHub's SVG CSP blocks
# external images). Each file stays small and carries no EXIF or XMP chunk.
EMBEDDED_WEBP = re.compile(r"data:image/webp;base64,([A-Za-z0-9+/]+={0,2})")
FORBIDDEN_WEBP_CHUNKS = {b"EXIF", b"XMP "}
MAX_HERO_BYTES = 160 * 1024
HERO_ENTRY_RIGHT_EDGE = 1160
# Adaptive heroes carry both themed DSH captures; themed heroes carry their own one.
ADAPTIVE_HEROES = {"hero-still.svg", "hero-mobile.svg", "hero-mobile-still.svg"}
# Every label on these cards stays readable when GitHub scales the image down:
# at least 17 viewBox units.
MIN_FONT = 17
MIN_FONT_CARDS = ("hero-", "yiclaude-arch-", "dsh-card-", "hardware-strip-")
# The narrow YIClaude card keeps the summary, the three local nodes and the exit.
FLOW_MOBILE_TEXT = ("YIClaude", "本地原生 Claude 隔离工作台", "本地隔离舱", *FLOW_TITLES, "住宅", "出口", "macOS / Win", "访问 yiclaude.cc")


def local_name(name: str) -> str:
    return name.rsplit("}", 1)[-1]


def drawn_text(root: ET.Element) -> str:
    """Text a viewer sees: <text> elements only, never <title> or <desc>."""
    return "\n".join("".join(element.itertext()) for element in root.iter() if local_name(element.tag) == "text")


def load_npm_stats() -> tuple[dict, list[str]]:
    """data/npm-stats.json as written by scripts/fetch-npm-stats.py, with its schema checked."""
    try:
        stats = json.loads(NPM_STATS.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return {}, [f"cannot read {NPM_STATS}: {error}"]
    if not isinstance(stats, dict) or set(stats) != NPM_STATS_KEYS:
        return {}, [f"{NPM_STATS} must hold exactly: " + ", ".join(sorted(NPM_STATS_KEYS))]
    problems: list[str] = []
    if stats["package"] != NPM_PACKAGE:
        problems.append(f"{NPM_STATS} names {stats['package']!r}, not {NPM_PACKAGE}")
    for key in ("downloads_last_month", "version_count"):
        if type(stats[key]) is not int or stats[key] < 0:
            problems.append(f"{NPM_STATS} {key} must be a non-negative integer")
    if not isinstance(stats["latest"], str) or not SEMVER.fullmatch(stats["latest"]):
        problems.append(f"{NPM_STATS} latest must be a semver version")
    days = [stats[key] for key in ("downloads_start", "downloads_end")]
    if not all(isinstance(day, str) and ISO_DATE.fullmatch(day) for day in days):
        problems.append(f"{NPM_STATS} download window must be two YYYY-MM-DD dates")
    else:
        try:
            start, end = (date.fromisoformat(day) for day in days)
        except ValueError:
            problems.append(f"{NPM_STATS} download window must contain valid calendar dates")
        else:
            if (end - start).days + 1 != 30:
                problems.append(f"{NPM_STATS} download window must cover exactly 30 days, inclusive")
    return stats, problems


def shown_figure(element: ET.Element) -> str:
    """A plain figure reads its text; an odometer shows each column's first row and its separators."""
    if local_name(element.tag) == "text":
        return "".join(element.itertext()).strip()
    return "".join(
        (column[0].text if len(column) else column.text) or ""
        for column in element
        if local_name(column.tag) == "text"
    ).strip()


def check_card(
    root: ET.Element,
    label: str,
    copy: dict[str, tuple[str, ...]],
    panel_id: str,
    panel_parts: dict[str, tuple[str, ...]],
) -> list[str]:
    """A homepage-style card: copy groups outside the panel, panel parts inside it, each with its drawn text."""
    problems: list[str] = []
    by_id = {element.get("id"): element for element in root.iter() if element.get("id")}
    for part_id, part_text in {**copy, **panel_parts}.items():
        part = by_id.get(part_id)
        if part is None:
            problems.append(f"{label} card is missing element: {part_id}")
            continue
        for required_text in part_text:
            if required_text not in drawn_text(part):
                problems.append(f"{label} card {part_id} is missing text: {required_text}")
    panel = by_id.get(panel_id)
    if panel is None:
        problems.append(f"{label} card is missing element: {panel_id}")
    else:
        panel_ids = {element.get("id") for element in panel.iter() if element.get("id")}
        if not set(panel_parts) <= panel_ids:
            problems.append(f"{label} card panel {panel_id} must hold " + ", ".join(sorted(panel_parts)))
        if panel_ids & set(copy):
            problems.append(f"{label} card copy must stay outside the panel {panel_id}")
    return problems


def validate_motion_css(style_text: str) -> list[str]:
    """Require every animation declaration to be opt-in for normal motion."""
    problems: list[str] = []
    depth = 0
    motion_guard_depth: int | None = None

    for line_number, line in enumerate(style_text.splitlines(), start=1):
        opens = line.count("{")
        closes = line.count("}")
        if "@media" in line and "prefers-reduced-motion: no-preference" in line:
            motion_guard_depth = depth + opens
        if "animation:" in line and motion_guard_depth is None:
            problems.append(f"animation declaration outside no-preference guard at style line {line_number}")
        depth += opens - closes
        if motion_guard_depth is not None and depth < motion_guard_depth:
            motion_guard_depth = None

    return problems


def validate_embedded_webp(href: str) -> list[str]:
    match = EMBEDDED_WEBP.fullmatch(href)
    if match is None:
        return ["embedded image must be a base64 WebP data URI"]
    try:
        data = base64.b64decode(match.group(1), validate=True)
    except ValueError:
        return ["embedded image is not valid base64"]
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return ["embedded image is not a WebP file"]
    problems: list[str] = []
    offset = 12
    while offset + 8 <= len(data):
        chunk = data[offset:offset + 4]
        (length,) = struct.unpack("<I", data[offset + 4:offset + 8])
        if chunk in FORBIDDEN_WEBP_CHUNKS:
            problems.append(f"embedded image carries a {chunk.decode().strip()} metadata chunk")
        offset += 8 + length + (length & 1)
    return problems


def validate(path: Path) -> list[str]:
    problems: list[str] = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as error:
        return [f"invalid XML: {error}"]

    if root.tag != f"{SVG_NAMESPACE}svg":
        problems.append("root element is not an SVG in the SVG namespace")
    if not root.get("viewBox"):
        problems.append("missing viewBox")
    if root.get("role") != "img":
        problems.append('missing role="img"')
    labelled_by = root.get("aria-labelledby", "").split()
    if not labelled_by:
        problems.append("missing aria-labelledby")

    title = root.find(f"{SVG_NAMESPACE}title")
    description = root.find(f"{SVG_NAMESPACE}desc")
    if title is None or not "".join(title.itertext()).strip():
        problems.append("missing non-empty title")
    if description is None or not "".join(description.itertext()).strip():
        problems.append("missing non-empty description")

    element_ids = {element.get("id") for element in root.iter() if element.get("id")}
    for reference in labelled_by:
        if reference not in element_ids:
            problems.append(f"aria-labelledby references missing id {reference}")

    style_text = "\n".join(
        "".join(element.itertext())
        for element in root.iter()
        if local_name(element.tag) == "style"
    )
    if FORBIDDEN_STYLE.search(style_text):
        problems.append("style contains an external or executable reference")
    if "animation:" in style_text and "prefers-reduced-motion" not in style_text:
        problems.append("animated SVG does not honor prefers-reduced-motion")
    problems.extend(validate_motion_css(style_text))

    is_hero = path.name.startswith("hero-")
    embedded_images = 0
    for element in root.iter():
        tag = local_name(element.tag)
        hero_image = is_hero and tag == "image"
        if tag in FORBIDDEN_TAGS and not hero_image:
            problems.append(f"forbidden element <{tag}>")
        if hero_image:
            embedded_images += 1
            hrefs = [value for attribute, value in element.attrib.items() if local_name(attribute) == "href"]
            if len(hrefs) != 1:
                problems.append("hero image must carry exactly one href")
            for href in hrefs:
                problems.extend(validate_embedded_webp(href))
        for attribute, value in element.attrib.items():
            attribute_name = local_name(attribute).lower()
            if attribute_name.startswith("on"):
                problems.append(f"forbidden event attribute {attribute_name}")
            if hero_image and attribute_name == "href":
                continue
            if attribute_name not in {"xmlns"} and FORBIDDEN_VALUE.search(value):
                problems.append(f"forbidden external or executable value in {attribute_name}")

    if is_hero:
        hero_ids = (
            "edge", "grid", "gridFade", "gridMask", "panelClip",
            "entry-carry", "entry-see", "entry-touch", "drive", "dsh-shot", "photo-deck",
            "lane-dot-carry", "lane-dot-see", "lane-dot-touch",
        )
        for design_id in hero_ids:
            if design_id not in element_ids:
                problems.append(f"hero is missing required frame, grid, or entry card: {design_id}")
        top_level_rects = [element for element in root if local_name(element.tag) == "rect"]
        if len(top_level_rects) < 3:
            problems.append("hero must keep an outer shell, inset panel, and inner edge")
        expected_images = 5 if path.name in ADAPTIVE_HEROES else 4
        if embedded_images != expected_images:
            problems.append(f"hero must embed its themed DSH capture(s) and three hardware photos, found {embedded_images}")
        entry_touch = next((element for element in root.iter() if element.get("id") == "entry-touch"), None)
        card = entry_touch.find(f"{SVG_NAMESPACE}rect") if entry_touch is not None else None
        if card is not None and float(card.get("x", "0")) + float(card.get("width", "0")) > HERO_ENTRY_RIGHT_EDGE:
            problems.append("hero entry cards must preserve comfortable right-edge clearance")
        # Captions say what each visual is, as the homepage does.
        visible_text = drawn_text(root)
        for caption in ("架构示意", "运行截图 · 夹具数据", "历史原型照片"):
            if caption not in visible_text:
                problems.append(f"hero entry card is missing its caption: {caption}")
        if path.stat().st_size > MAX_HERO_BYTES:
            problems.append(f"hero SVG is {path.stat().st_size} bytes, over {MAX_HERO_BYTES}")

    if path.name.startswith("hardware-strip-"):
        for design_id in ("edge", "dots", "panelClip", "traces-in", "traces-out", "strip-chip", "ledGlow-a", "ledGlow-b", "ledGlow-c"):
            if design_id not in element_ids:
                problems.append(f"hardware strip is missing required element: {design_id}")
        top_level_rects = [element for element in root if local_name(element.tag) == "rect"]
        if len(top_level_rects) < 3:
            problems.append("hardware strip must keep an outer shell, inset panel, and inner edge")

    if path.name.startswith("terminal-"):
        visible_text = drawn_text(root)
        for required_text in ("./ship --isolate", "--tools --lab", "YIClaude 原生隔离", "个原型"):
            if required_text not in visible_text:
                problems.append(f"terminal is missing required text: {required_text}")
        size = "17px" if path.name.startswith("terminal-mobile") else "20px"
        if f"font-size: {size}" not in style_text:
            problems.append(f"terminal must use {size} text")
        if "monospace" not in style_text:
            problems.append("terminal must use a monospace font stack")
        if path.name.startswith("terminal-mobile"):
            if root.get("width") != "360" or root.get("height") != "218":
                problems.append("narrow terminal must be 360x218")
        elif root.get("width") != "1200" or root.get("height") != "168":
            problems.append("terminal must be 1200x168")

    if path.name.startswith(MIN_FONT_CARDS):
        for element in root.iter(f"{SVG_NAMESPACE}text"):
            if float(element.get("font-size", "0")) < MIN_FONT:
                problems.append(f"card text must be at least {MIN_FONT} viewBox units: {''.join(element.itertext())}")

    if path.name.startswith("yiclaude-arch-mobile"):
        visible_text = drawn_text(root)
        for required_text in FLOW_MOBILE_TEXT:
            if required_text not in visible_text:
                problems.append(f"narrow YIClaude card is missing required text: {required_text}")
        by_id = {element.get("id"): element for element in root.iter() if element.get("id")}
        drive, boundary, cloud = by_id.get("drive"), by_id.get("drive-boundary"), by_id.get("flow-cloud")
        drive_ids = {element.get("id") for element in drive.iter()} if drive is not None else set()
        if not {"flow-context", "flow-workspace", "flow-output"} <= drive_ids or "flow-cloud" in drive_ids:
            problems.append("narrow YIClaude nodes must sit inside the boundary group, the exit outside it")
        cloud_rect = cloud.find(f"{SVG_NAMESPACE}rect") if cloud is not None else None
        if boundary is None or cloud_rect is None or (
            float(cloud_rect.get("x", "0")) <= float(boundary.get("x", "0")) + float(boundary.get("width", "0"))
        ):
            problems.append("narrow YIClaude residential exit must be drawn outside the sandbox boundary")
    elif path.name.startswith("yiclaude-arch-"):
        visible_text = drawn_text(root)
        required_flow_text = (
            "本地隔离舱",
            *FLOW_TITLES,
            "100% 保留在本地磁盘，不传海外",
            "Seatbelt / WSL2 · 硬件指纹与遥测隔离",
            "桌面 GUI 与真实 GPU 网页端协同",
            "零泄漏挂载",
            "CLI / 隔离渲染",
            "住宅出站",
            "安全回传",
            "住宅出口",
            "Fail-Closed",
        )
        for required_text in required_flow_text:
            if required_text not in visible_text:
                problems.append(f"YIClaude diagram is missing required text: {required_text}")
        for required_id in sorted(({"drive", "cloud-branch"} | FLOW_LOCAL_IDS | FLOW_CLOUD_IDS) - element_ids):
            problems.append(f"YIClaude diagram is missing structural element: {required_id}")
        by_id = {element.get("id"): element for element in root.iter() if element.get("id")}
        problems.extend(check_card(root, "YIClaude", FLOW_CARD_TEXT, "flow-figure", {"drive": (), "cloud-branch": ()}))
        drive = by_id.get("drive")
        cloud_branch = by_id.get("cloud-branch")
        if drive is not None:
            drive_ids = {element.get("id") for element in drive.iter() if element.get("id")}
            if not FLOW_LOCAL_IDS <= drive_ids:
                problems.append("YIClaude local nodes, steps, and the local rail must sit inside the sandbox boundary group")
            if drive_ids & FLOW_CLOUD_IDS:
                problems.append("YIClaude residential exit must stay outside the sandbox boundary")
        if cloud_branch is not None:
            branch_ids = {element.get("id") for element in cloud_branch.iter() if element.get("id")}
            if branch_ids != FLOW_CLOUD_IDS | {"cloud-branch"}:
                problems.append("YIClaude exit branch must hold only the residential exit and its request/result links")
        boundary = by_id.get("drive-boundary")
        cloud = by_id.get("flow-cloud")
        cloud_rect = cloud.find(f"{SVG_NAMESPACE}rect") if cloud is not None else None
        if boundary is not None and (local_name(boundary.tag) != "rect" or not boundary.get("stroke-dasharray")):
            problems.append("YIClaude sandbox boundary must be a dashed rectangle")
        elif boundary is not None and cloud_rect is not None and (
            float(cloud_rect.get("x", "0")) <= float(boundary.get("x", "0")) + float(boundary.get("width", "0"))
        ):
            problems.append("YIClaude residential exit must be drawn outside the sandbox boundary")
        title_sizes = {
            element.get("font-size")
            for element in root.iter()
            if local_name(element.tag) == "text" and "".join(element.itertext()).strip() in FLOW_TITLES
        }
        if len(title_sizes) != 1:
            problems.append("YIClaude node titles must share one heading size")

    if path.name.startswith("dsh-card-"):
        mobile = path.name.startswith("dsh-card-mobile")
        by_id = {element.get("id"): element for element in root.iter() if element.get("id")}
        if not mobile:
            problems.extend(check_card(root, "DSH Usage", DSH_CARD_TEXT, "dsh-panel", DSH_PANEL_TEXT))
            for index, label in enumerate(DSH_VIEWS, start=1):
                view = by_id.get(f"view-{index}")
                if view is None or label not in drawn_text(view):
                    problems.append(f"DSH Usage is missing persistent view {label}")
                elif index in DSH_VIEW_FACTS and DSH_VIEW_FACTS[index] not in drawn_text(view):
                    problems.append(f"DSH Usage view-{index} must keep: {DSH_VIEW_FACTS[index]}")
            if re.search(r"\.view-[1-4][^{}]*\{[^}]*opacity:\s*0", style_text):
                problems.append("DSH Usage feature text must remain visible")
        else:
            for fact in ("DSH Usage", "按项目统计会话用量", "预估费用", "项目时间线", "近 30 天下载", "最新版本"):
                if fact not in drawn_text(root):
                    problems.append(f"mobile DSH card is missing {fact}")
        if "功能示意" not in drawn_text(root) or description is None or any(
            fact not in "".join(description.itertext()) for fact in ("非产品截图", "不代表真实用量", "账户余额查询")
        ):
            problems.append("DSH must distinguish its illustration from real usage and independent account queries")
        stats, stats_problems = load_npm_stats()
        problems.extend(stats_problems)
        if stats and not stats_problems:
            expected = {"npm-downloads": f"{stats['downloads_last_month']:,}", "npm-latest": stats["latest"]}
            metrics = by_id.get("card-metrics")
            metric_ids = {element.get("id") for element in metrics.iter()} if metrics is not None else set()
            for metric_id, value in expected.items():
                metric = by_id.get(metric_id)
                if metric is None or metric_id not in metric_ids or shown_figure(metric) != value:
                    problems.append(f"DSH Usage {metric_id} must read {value} from {NPM_STATS}")
            as_of = by_id.get("npm-as-of")
            if as_of is None or "".join(as_of.itertext()).strip() != f"统计截至 {stats['downloads_end']}":
                problems.append(f"DSH Usage npm-as-of must name the download window end {stats['downloads_end']}")
            description_text = "".join(description.itertext()) if description is not None else ""
            for value in (*expected.values(), f"{stats['version_count']:,}", stats["downloads_end"]):
                if value not in description_text:
                    problems.append(f"DSH Usage description must repeat the npm figure {value}")

    if path.stem.endswith(("-still", "-mobile")):
        if path.stem.endswith("-still") and ("animation:" in style_text or "@keyframes" in style_text):
            problems.append("static SVG must not contain motion")
        # Cards carry the whole palette; lane dividers carry their one lane color.
        palette_token = "--lane:" if path.name.startswith("divider-") else "--ink:"
        if "@media (prefers-color-scheme: dark)" not in style_text or palette_token not in style_text:
            problems.append("static/adaptive SVG must provide both inherited color schemes")

    if path.name.startswith("divider-"):
        # Wide and narrow dividers follow the page theme like the outlined badges.
        if "@media (prefers-color-scheme: dark)" not in style_text or "--lane:" not in style_text:
            problems.append("lane divider must follow the page color scheme")
        if root.find(f"{SVG_NAMESPACE}text") is not None:
            problems.append("lane divider is decorative and must not draw text")

    if path.name.startswith("badge-"):
        if '"PingFang SC"' not in style_text:
            problems.append("badge must use the shared font stack with PingFang SC")
        labels = [element for element in root.iter(f"{SVG_NAMESPACE}text") if element.get("class") == "label"]
        if len(labels) != 1 or labels[0].get("font-size") != BADGE_LABEL_SIZE:
            problems.append(f"badge needs one {BADGE_LABEL_SIZE}px label")
    if path.name in SECONDARY_BADGES and "@media (prefers-color-scheme: dark)" not in style_text:
        problems.append("secondary badge must follow the page color scheme")

    if path.name in PRIMARY_BADGES:
        badge_rects = [element for element in root if local_name(element.tag) == "rect"]
        if len(badge_rects) < 2:
            problems.append("primary badge must keep a visible edge and inset highlight")
        else:
            surface = badge_rects[0]
            if surface.get("fill") == surface.get("stroke"):
                problems.append("primary badge border must contrast with its fill")
            if float(surface.get("stroke-width", "0")) < 1.5:
                problems.append("primary badge border is too weak")
            if badge_rects[1].get("stroke-opacity") is None:
                problems.append("primary badge is missing its restrained inset highlight")

    return problems


def main() -> int:
    assets = sorted(Path("assets").glob("*.svg"))
    if not assets:
        print("No SVG assets found.", file=sys.stderr)
        return 1

    failed = False
    asset_names = {asset.name for asset in assets}
    missing = sorted(EXPECTED_ASSETS - asset_names)
    unexpected = sorted(asset_names - EXPECTED_ASSETS)
    if missing:
        failed = True
        print("FAIL assets")
        print("  - missing required assets: " + ", ".join(missing))
    if unexpected:
        failed = True
        print("FAIL assets")
        print("  - unexpected SVG assets: " + ", ".join(unexpected))

    badge_bytes = sum(asset.stat().st_size for asset in assets if asset.name.startswith("badge-"))
    if badge_bytes > MAX_BADGE_BYTES:
        failed = True
        print("FAIL assets")
        print(f"  - badge SVG size {badge_bytes} exceeds {MAX_BADGE_BYTES} bytes")
    else:
        print(f"OK   badge SVG size: {badge_bytes} bytes")

    for asset in assets:
        problems = validate(asset)
        if problems:
            failed = True
            print(f"FAIL {asset}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"OK   {asset}")

    for dark_name, light_name in THEME_PAIRS:
        dark_path = Path("assets", dark_name)
        light_path = Path("assets", light_name)
        if not dark_path.exists() or not light_path.exists():
            continue
        dark_root = ET.parse(dark_path).getroot()
        light_root = ET.parse(light_path).getroot()
        for attribute in ("width", "height", "viewBox"):
            if dark_root.get(attribute) != light_root.get(attribute):
                failed = True
                print(f"FAIL {dark_name} / {light_name}")
                print(f"  - mismatched {attribute}")
        if dark_name in GENERATED_PAIRS:
            dark_shape = [
                (local_name(element.tag), tuple(element.get(attribute) for attribute in GEOMETRY_ATTRIBUTES))
                for element in dark_root.iter()
            ]
            light_shape = [
                (local_name(element.tag), tuple(element.get(attribute) for attribute in GEOMETRY_ATTRIBUTES))
                for element in light_root.iter()
            ]
            if dark_shape != light_shape:
                failed = True
                print(f"FAIL {dark_name} / {light_name}")
                print("  - generated pair geometry differs; edit scripts/render-svg.py, not the SVG")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
