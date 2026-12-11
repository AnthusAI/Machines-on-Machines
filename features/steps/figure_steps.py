import json
import re
import sys
from pathlib import Path

from behave import given, then, when  # noqa: F401

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "tools"))

from build_figure_style_guide import GUIDE_PATH, build_guide  # noqa: E402
from render_figures import GALLERY_ROOT, LABELS, MAX_RATIO_DIFFERENCE, image_directive, load_mapping, png_size, source_problems  # noqa: E402


def gallery_folders():
    return sorted(path.parent for path in GALLERY_ROOT.glob("*/figure.svg"))


def source_of(slug):
    return (GALLERY_ROOT / slug / "figure.svg").read_text()


def metadata_of(slug):
    return json.loads((GALLERY_ROOT / slug / "figure.json").read_text())


@then("every gallery figure has a Day picture and a Night picture with the same proportions")
def step_pairs(context):
    for folder in gallery_folders():
        light_width, light_height = png_size(folder / f"{folder.name}.png")
        dark_width, dark_height = png_size(folder / f"{folder.name}.dark.png")
        assert abs(light_width / light_height - dark_width / dark_height) / (light_width / light_height) <= MAX_RATIO_DIFFERENCE, folder.name


@then("every gallery figure passes the source checks")
def step_sources(context):
    mapping = load_mapping()
    for folder in gallery_folders():
        problems = source_problems(source_of(folder.name), metadata_of(folder.name), mapping)
        assert not problems, f"{folder.name}: {problems}"


@when('the "{figure}" source has {change}')
def step_break_source(context, figure, change):
    source = source_of(figure)
    changes = {
        "a raw color": lambda text: text.replace('fill="{ground}"', 'fill="#ff0000"'),
        "navy in it": lambda text: text.replace('fill="{ground}"', 'fill="{brand}"'),
        "a second focal mark": lambda text: text.replace('fill="{ground}"', 'fill="{ground}" data-focal="true"'),
        "its stamp removed": lambda text: text.replace(LABELS["forecast"], "THE CLIMB"),
        "a box outlined in ink": lambda text: text.replace('stroke="{outline}"', 'stroke="{ink}"', 1),
    }
    context.figure_problems = source_problems(changes[change](source), metadata_of(figure), load_mapping())


@then('the source checks report "{problem}"')
def step_reported(context, problem):
    assert any(problem in reported for reported in context.figure_problems), context.figure_problems


@then('the "{figure}" figure carries the stamp "{stamp}"')
def step_stamp(context, figure, stamp):
    assert stamp in source_of(figure)


@then('the "{figure}" figure shows no numbers')
def step_no_numbers(context, figure):
    assert not re.search(r"\d", " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", source_of(figure))))


@then('the credit of the "{figure}" figure reads "{credit}"')
def step_credit_names_approver(context, figure, credit):
    assert credit in image_directive(metadata_of(figure))


@then('the "{figure}" figure has no credit line')
def step_no_credit_line(context, figure):
    assert "credit=" not in image_directive(metadata_of(figure))


@then('the "{figure}" figure carries no stamp')
def step_no_stamp(context, figure):
    assert "t-stamp" not in source_of(figure)


@then("the figure style guide is current")
def step_guide(context):
    assert GUIDE_PATH.read_text() == build_guide()


@then("the site theme removes the browser's figure margin and fits the picture to the column")
def step_theme_fits_figures(context):
    theme = (REPOSITORY_ROOT / "web" / "css" / "site-theme.css").read_text()
    assert ".mom-article-body .papyrus-image { margin: var(--space-8) 0; }" in theme
    assert re.search(r"\.mom-article-body \.papyrus-image img \{[^}]*width: 100%", theme)


def _rules_text():
    return (Path(__file__).resolve().parents[2] / "design" / "figures" / "rules.md").read_text()


@then("the figure rules give a data chart a plain title, an axis line, ticks, units and direct labels")
def step_chart_rules(context):
    text = _rules_text()
    assert "A data chart carries one plain title" in text
    assert "axis line, ticks, units and direct labels" in text


@then("the figure rules prescribe no visible credit for who drew or approved a figure")
def step_no_visible_approval_credit(context):
    text = _rules_text()
    assert "Drafted by AI. Approved by" not in text
    assert "never says who drew or approved it" in text


@then("the figure rules make the caption optional and forbid a caption that only names the kind of picture")
def step_caption_optional(context):
    text = _rules_text()
    assert "An absent caption is valid" in text
    assert "its caption says if the scene is invented" not in text


@then('the "{figure}" figure has no imagined-scene caption')
def step_no_imagined_scene(context, figure):
    assert "imagined scene" not in image_directive(metadata_of(figure)).lower()


@then("every figure type role is at least 12px at article width")
def step_article_floor(context):
    mapping = load_mapping()
    canvas = mapping["canvas"]
    tokens = json.loads((REPOSITORY_ROOT / mapping["tokens_file"]).read_text())
    styles = {style["name"]: style for group in tokens["type"]["groups"] for style in group["styles"]}
    for style_name in mapping["type_roles"].values():
        article_size = float(styles[style_name]["fontSize"].removesuffix("px")) * canvas["article_width"] / canvas["diagram_width"]
        assert article_size >= canvas["article_text_min"], f"{style_name} is {article_size:.1f}px at article width"


# --- the design system: a highlight, never inverted; a frame that stands out from the page; a guide ------------------------------------------------------------

def _luminance(value: str) -> float:
    def channel(byte: int) -> float:
        fraction = byte / 255
        return fraction / 12.92 if fraction <= 0.04045 else ((fraction + 0.055) / 1.055) ** 2.4

    red, green, blue = (int(value[index:index + 2], 16) for index in (1, 3, 5))
    return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)


def _role_colors(theme_id: str) -> dict[str, str]:
    from render_figures import load_tokens, role_colors

    mapping = load_mapping()
    return role_colors(mapping, load_tokens(mapping), theme_id)


@then("every gallery figure's focal tile is filled with the focal highlight")
def step_focal_highlight(context):
    import re

    for folder in sorted(GALLERY_ROOT.glob("*/figure.svg")):
        for tile in re.findall(r'<rect[^>]*data-focal="true"[^>]*>', folder.read_text()):
            assert 'fill="{focal}"' in tile, (folder.parent.name, tile)


@then("by day the focal text is darker than the focal fill, and by night lighter")
def step_focal_not_inverted(context):
    day, night = _role_colors("light"), _role_colors("dark")
    assert _luminance(day["on-focal"]) < _luminance(day["focal"]), day
    assert _luminance(night["on-focal"]) > _luminance(night["focal"]), night


@then("in both themes the figure's ground differs from the page colour by at least 1.08:1")
def step_ground_off_page(context):
    for theme_id in ("light", "dark"):
        colors = _role_colors(theme_id)
        lighter, darker = sorted((_luminance(colors["ground"]), _luminance(colors["page"])), reverse=True)
        assert (lighter + 0.05) / (darker + 0.05) >= 1.08, (theme_id, colors["ground"], colors["page"])


@then("in both themes the figure's inner panel is the page colour")
def step_inset_is_page(context):
    for theme_id in ("light", "dark"):
        colors = _role_colors(theme_id)
        assert colors["inset"] == colors["page"], (theme_id, colors["inset"], colors["page"])


@then("the built design system is in Papyrus's native layout")
def step_native_layout(context):
    import tempfile

    from build_design_system import build
    from papyrus_content.figures.design_system import DirectorySource, load_design_system

    folder = Path(tempfile.mkdtemp(prefix="mom-design-system-")) / "built"
    folder.mkdir()
    build(folder)
    context.built_design_system = load_design_system(DirectorySource(folder))
    assert context.built_design_system.layout == "native"


@then("its guide starts with the brand book and includes each component's guidelines")
def step_guide(context):
    guide = list(context.built_design_system.guide)
    assert guide[0] == "README.md", guide
    components = sorted(path.parent.name for path in (REPOSITORY_ROOT / "design" / "figures" / "design-system" / "components").glob("*/README.md"))
    assert all(f"components/{name}/README.md" in guide for name in components), guide
