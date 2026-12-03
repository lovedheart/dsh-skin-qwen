#!/usr/bin/env python3
"""Render a token-accurate preview of the DSH Web GUI shell with a 千问 skin applied.

The base token values below are copied verbatim from the installed
@dsw token stylesheet (dsh-client-ui-theme/src/styles/design-platform.css)
so the "vanilla" pane is the real DSH dark palette, and each skin pane differs
from it ONLY by the alias-token overrides the ported bundle would push through
ctx.theme.overrideTokens().
"""

import json
import pathlib
import urllib.request

OUT = pathlib.Path(__file__).resolve().parent
REPO = "https://raw.githubusercontent.com/NanmiCoder/qwen-skin-plugin/main"

# --- verbatim DSH dark base palette (design-platform.css) --------------------
DSH_DARK = {
    "--dsw-static-neutral-bluish-00": "#ffffff",
    "--dsw-static-neutral-bluish-50": "#f9fafb",
    "--dsw-static-neutral-bluish-55": "#f5f7fa",
    "--dsw-static-neutral-bluish-100": "#ebeef2",
    "--dsw-static-neutral-bluish-150": "#e9ecf2",
    "--dsw-static-neutral-bluish-200": "#e1e5ee",
    "--dsw-static-neutral-bluish-300": "#cfd3d6",
    "--dsw-static-neutral-bluish-400": "#adb2b8",
    "--dsw-static-neutral-bluish-500": "#979da6",
    "--dsw-static-neutral-bluish-600": "#81858c",
    "--dsw-static-neutral-bluish-700": "#61666b",
    "--dsw-static-neutral-bluish-750": "#43454a",
    "--dsw-static-neutral-bluish-800": "#353638",
    "--dsw-static-neutral-bluish-850": "#2c2c2e",
    "--dsw-static-neutral-bluish-875": "#232324",
    "--dsw-static-neutral-bluish-900": "#1b1b1c",
    "--dsw-static-neutral-bluish-950": "#151517",
    "--dsw-static-neutral-bluish-1000": "#0f1115",
    "--dsw-static-deepseek-400": "#7aaaff",
    "--dsw-static-deepseek-450": "#5686fe",
    "--dsw-static-deepseek-500": "#4176e6",
    "--dsw-static-green-400": "#4ed17e",
    "--dsw-static-green-500": "#22c55e",
    "--dsw-static-amber-400": "#f7ad31",
    "--dsw-static-amber-500": "#f59e0b",
    "--dsw-static-red-400": "#f25a5a",
    "--dsw-static-violet-400": "#a78bfa",
    # alias layer (dark)
    "--dsw-alias-bg-base": "#151517",
    "--dsw-alias-bg-layer-1": "#232324",
    "--dsw-alias-bg-layer-2": "#2c2c2e",
    "--dsw-alias-bg-module-platform": "#353638",
    "--dsw-alias-bg-overlay": "#43454a",
    "--dsw-alias-border-l1": "rgba(255,255,255,0.06)",
    "--dsw-alias-border-l2": "rgba(255,255,255,0.12)",
    "--dsw-alias-brand-primary": "#f9fafb",
    "--dsw-alias-brand-primary-invert": "#f9fafb",
    "--dsw-alias-label-primary": "#f9fafb",
    "--dsw-alias-label-secondary": "#cfd3d6",
    "--dsw-alias-label-tertiary": "#adb2b8",
    "--dsw-alias-label-caption": "#81858c",
    "--dsw-alias-state-business-primary": "#7aaaff",
    "--dsw-alias-state-error-primary": "#f25a5a",
    "--dsw-alias-state-idle-primary": "#545557",
    "--dsw-alias-state-success-primary": "#22c55e",
    "--dsw-alias-state-warn-primary": "#f59e0b",
    "--dsw-alias-markdown-code-block": "#1b1b1c",
    "--dsw-alias-interactive-bg-hover": "rgba(255,255,255,0.06)",
    "--dsw-specific-sidebar-fill": "#1b1b1c",
    "--dsw-specific-bubble": "#2c2c2e",
    "--dsw-specific-menu": "#303136a3",
    "--dsw-radius-md": "12px",
    "--dsw-radius-lg": "16px",
    "--dsw-radius-xl": "20px",
    "--dsw-radius-panel": "28px",
}

# --- the port: 千问 --ty-* palette -> DSH --dsw-* alias tokens ---------------
# One entry per shipped skin. `map` is exactly what ctx.theme.register would
# receive as `tokens` (both palette modes collapse to the dark values here).
SKINS = {
    "01-porcelain-starlight": {
        "label": "01 青花星穹 · Porcelain Starlight",
        "wallpaper": "01-porcelain-starlight-wallpaper.jpg",
        "map": {
            "--dsw-alias-bg-base": "#0e1224",
            "--dsw-alias-bg-layer-1": "#141a34",
            "--dsw-alias-bg-layer-2": "#161e3d",
            "--dsw-alias-bg-module-platform": "#1a2346",
            "--dsw-alias-bg-overlay": "#151d3a",
            "--dsw-alias-border-l1": "rgba(229,185,105,0.24)",
            "--dsw-alias-border-l2": "rgba(229,185,105,0.44)",
            "--dsw-alias-brand-primary": "#e5b969",
            "--dsw-alias-brand-primary-invert": "#101426",
            "--dsw-alias-label-primary": "#f4f6ff",
            "--dsw-alias-label-secondary": "#c4cee8",
            "--dsw-alias-label-tertiary": "#94a2c7",
            "--dsw-alias-label-caption": "#94a2c7",
            "--dsw-alias-state-business-primary": "#7ba3ff",
            "--dsw-alias-markdown-code-block": "#11162c",
            "--dsw-alias-interactive-bg-hover": "rgba(229,185,105,0.10)",
            "--dsw-specific-sidebar-fill": "#090c1a",
            "--dsw-specific-bubble": "#222d5a",
            "--dsw-specific-menu": "#151d3ae6",
        },
    },
    "07-velvet-veil": {
        "label": "帘影流光 · Velvet Veil (default)",
        "wallpaper": "07-velvet-veil-wallpaper.jpg",
        "map": {
            "--dsw-alias-bg-base": "#120d1c",
            "--dsw-alias-bg-layer-1": "#1a1328",
            "--dsw-alias-bg-layer-2": "#1d162d",
            "--dsw-alias-bg-module-platform": "#241a37",
            "--dsw-alias-bg-overlay": "#1a1329",
            "--dsw-alias-border-l1": "rgba(239,184,98,0.22)",
            "--dsw-alias-border-l2": "rgba(239,184,98,0.44)",
            "--dsw-alias-brand-primary": "#efb862",
            "--dsw-alias-brand-primary-invert": "#1b1206",
            "--dsw-alias-label-primary": "#f7f1ff",
            "--dsw-alias-label-secondary": "#d5cae8",
            "--dsw-alias-label-tertiary": "#a597bd",
            "--dsw-alias-label-caption": "#a597bd",
            "--dsw-alias-state-business-primary": "#bfaeff",
            "--dsw-alias-markdown-code-block": "#150f21",
            "--dsw-alias-interactive-bg-hover": "rgba(239,184,98,0.10)",
            "--dsw-specific-sidebar-fill": "#0d0915",
            "--dsw-specific-bubble": "#34264e",
            "--dsw-specific-menu": "#171124e6",
        },
    },
    "03-neon-cyber": {
        "label": "03 赛博霓虹 · Neon Cyber",
        "wallpaper": "03-neon-cyber-wallpaper.jpg",
        "radius": "4px",
        "map": {
            "--dsw-alias-bg-base": "#080a14",
            "--dsw-alias-bg-layer-1": "#10152b",
            "--dsw-alias-bg-layer-2": "#101733",
            "--dsw-alias-bg-module-platform": "#141d3d",
            "--dsw-alias-bg-overlay": "#0e142c",
            "--dsw-alias-border-l1": "rgba(46,242,226,0.24)",
            "--dsw-alias-border-l2": "rgba(46,242,226,0.48)",
            "--dsw-alias-brand-primary": "#2ef2e2",
            "--dsw-alias-brand-primary-invert": "#08101c",
            "--dsw-alias-label-primary": "#eef7ff",
            "--dsw-alias-label-secondary": "#b5cae0",
            "--dsw-alias-label-tertiary": "#7f98b8",
            "--dsw-alias-label-caption": "#7f98b8",
            "--dsw-alias-state-business-primary": "#8ec5ff",
            "--dsw-alias-markdown-code-block": "#0c1124",
            "--dsw-alias-interactive-bg-hover": "rgba(46,242,226,0.10)",
            "--dsw-specific-sidebar-fill": "#070a15",
            "--dsw-specific-bubble": "#192856",
            "--dsw-specific-menu": "#0d1328e6",
        },
    },
}

SHELL_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{
  background:var(--dsw-alias-bg-base);
  color:var(--dsw-alias-label-primary);
  font:14px/22px var(--font);
  height:100vh;overflow:hidden;position:relative;
}
.app{display:grid;grid-template-columns:248px 1fr;height:100vh;position:relative;z-index:2}

/* ---------- sidebar ---------- */
.side{background:var(--dsw-specific-sidebar-fill);border-right:.5px solid var(--dsw-alias-border-l1);
      display:flex;flex-direction:column;padding:14px 12px;gap:14px}
.brand{display:flex;align-items:center;gap:8px;padding:2px 6px}
.brand .mark{width:24px;height:24px;border-radius:7px;background:var(--dsw-alias-brand-primary);
             display:grid;place-items:center;color:var(--dsw-alias-brand-primary-invert);font-weight:700;font-size:13px}
.brand .name{font-weight:600;font-size:14px}
.newbtn{display:flex;align-items:center;gap:8px;height:36px;padding:0 12px;border-radius:var(--dsw-radius-md);
        background:var(--dsw-alias-brand-primary);color:var(--dsw-alias-brand-primary-invert);font-weight:500}
.search{height:32px;border-radius:var(--dsw-radius-md);background:var(--dsw-alias-bg-module-platform);
        border:.5px solid var(--dsw-alias-border-l1);color:var(--dsw-alias-label-tertiary);
        display:flex;align-items:center;padding:0 12px;font-size:13px}
.group{font-size:11px;color:var(--dsw-alias-label-caption);padding:4px 6px;letter-spacing:.04em}
.sess{display:flex;flex-direction:column;gap:2px}
.row{display:flex;align-items:center;gap:8px;padding:7px 8px;border-radius:var(--dsw-radius-md);font-size:13px}
.row .dot{width:6px;height:6px;border-radius:50%;background:var(--dsw-alias-state-idle-primary);flex:none}
.row.on{background:var(--dsw-alias-bg-module-platform)}
.row.on .dot{background:var(--dsw-alias-state-business-primary)}
.row .t{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.row .m{font-size:11px;color:var(--dsw-alias-label-caption)}
.side .foot{margin-top:auto;display:flex;align-items:center;gap:8px;padding:8px;color:var(--dsw-alias-label-secondary);font-size:13px}
.side .foot .av{width:22px;height:22px;border-radius:50%;border:.5px solid var(--dsw-alias-border-l2)}

/* ---------- main ---------- */
.main{display:flex;flex-direction:column;min-width:0;position:relative}
.top{height:48px;display:flex;align-items:center;justify-content:space-between;padding:0 20px;
     border-bottom:.5px solid var(--dsw-alias-border-l1);color:var(--dsw-alias-label-secondary);font-size:13px}
.top .pill{border:.5px solid var(--dsw-alias-border-l1);border-radius:999px;padding:3px 10px;
           background:var(--dsw-alias-bg-layer-1)}
.flow{flex:1;overflow:hidden;padding:26px 0 0}
.col{max-width:680px;margin:0 auto;padding:0 24px}
h1.hero{font-size:22px;font-weight:600;line-height:30px;margin-bottom:6px}
.hero-sub{color:var(--dsw-alias-label-secondary);margin-bottom:22px}
.msg{margin-bottom:22px}
.who{font-size:11px;color:var(--dsw-alias-label-caption);margin-bottom:6px}
.bubble{background:var(--dsw-specific-bubble);border-radius:var(--dsw-radius-xl);padding:12px 16px;
        margin-left:120px;color:var(--dsw-alias-label-primary)}
.md p{margin:0 0 10px}
.md h2{font-size:17px;margin:0 0 10px}
.md a{color:var(--dsw-alias-state-business-primary);text-decoration:none;border-bottom:1px solid currentColor}
.md code{font-family:var(--mono);font-size:12px;background:var(--dsw-alias-markdown-code-block);
         border:.5px solid var(--dsw-alias-border-l1);border-radius:6px;padding:1px 5px}
pre{background:var(--dsw-alias-markdown-code-block);border:.5px solid var(--dsw-alias-border-l1);
    border-radius:var(--dsw-radius-md);padding:12px 14px;font-family:var(--mono);font-size:11.5px;
    line-height:18px;overflow:hidden;margin:0 0 12px}
pre .k{color:#b197fc}pre .s{color:#69db7c}pre .c{color:#868e96}pre .n{color:#4dabf7}pre .f{color:#ffa94d}
table{border-collapse:collapse;width:100%;font-size:13px;border:.5px solid var(--dsw-alias-border-l1);
      border-radius:var(--dsw-radius-md);overflow:hidden}
th,td{padding:7px 12px;border-bottom:.5px solid var(--dsw-alias-border-l1);text-align:left}
th{background:var(--dsw-alias-bg-layer-1);font-weight:500;color:var(--dsw-alias-label-secondary)}
td .ok{color:var(--dsw-alias-state-success-primary)}
td .no{color:var(--dsw-alias-state-error-primary)}
.tools{display:flex;gap:8px;align-items:center;color:var(--dsw-alias-label-tertiary);font-size:12px;margin-top:2px}
.tool{border:.5px solid var(--dsw-alias-border-l1);border-radius:999px;padding:3px 10px;background:var(--dsw-alias-bg-layer-1)}

/* ---------- composer ---------- */
.dock{padding:14px 0 18px}
.composer{max-width:680px;margin:0 auto;background:var(--dsw-alias-bg-layer-1);
          border:.5px solid var(--dsw-alias-border-l2);border-radius:var(--dsw-radius-panel);
          padding:14px 18px 12px;box-shadow:0 4px 16px rgba(0,0,0,.18)}
.composer .ph{color:var(--dsw-alias-label-tertiary);margin-bottom:22px}
.crow{display:flex;align-items:center;gap:8px;color:var(--dsw-alias-label-secondary);font-size:12px}
.chip{border:.5px solid var(--dsw-alias-border-l1);border-radius:var(--dsw-radius-md);padding:4px 10px;
      background:var(--dsw-alias-bg-module-platform)}
.send{margin-left:auto;width:28px;height:28px;border-radius:50%;background:var(--dsw-alias-brand-primary);
      color:var(--dsw-alias-brand-primary-invert);display:grid;place-items:center;font-size:14px}

/* ---------- skin layers (the only thing a skinned pane adds) ---------- */
.wallpaper{position:fixed;inset:0;z-index:0;background-size:cover;background-position:right center;
           opacity:var(--wp-opacity,.86)}
.scrim{position:fixed;inset:0;z-index:1;
       background:linear-gradient(90deg,var(--dsw-alias-bg-base) 0%,
                  color-mix(in srgb,var(--dsw-alias-bg-base) 88%,transparent) 38%,
                  color-mix(in srgb,var(--dsw-alias-bg-base) 22%,transparent) 70%,
                  transparent 100%)}
.mascot{position:fixed;right:18px;bottom:14px;width:132px;z-index:3;filter:drop-shadow(0 6px 18px rgba(0,0,0,.5))}
.brandrow{display:flex;align-items:center;gap:10px;margin-bottom:10px}
.brandrow img{width:44px;height:44px;border-radius:50%;object-fit:cover;object-position:70% 25%;
              border:1px solid var(--dsw-alias-border-l2)}
"""


def css_block(tokens: dict) -> str:
    return ":root{" + ";\n".join(f"{k}:{v}" for k, v in tokens.items()) + ";}\n"


def shell(*, skin: dict | None) -> str:
    mascot = ""
    hero = '<div class="hero-sub">Describe a task and the agent will plan, edit and verify it.</div>'
    if skin:
        mascot = f'<img class="mascot" src="{skin["wallpaper"] and MASCOT}" alt="">'
        mascot = f'<img class="mascot" src="{MASCOT}" alt="">'
        hero = (
            '<div class="brandrow"><img src="' + skin["wallpaper"] + '" alt="">'
            "<div><h1 class=\"hero\">青花大小姐 · 已就位</h1>"
            '<div class="hero-sub">Porcelain Starlight — theme tokens folded into <code>--dsw-*</code></div></div></div>'
        )
    return f"""
<div class="app">
  <aside class="side">
    <div class="brand"><span class="mark">D</span><span class="name">DeepSeek Harness</span></div>
    <div class="newbtn">＋ New session</div>
    <div class="search">⌕  Search sessions</div>
    <div class="group">TODAY</div>
    <div class="sess">
      <div class="row on"><span class="dot"></span><span class="t">千问大小姐皮肤移植到 DSH</span><span class="m">now</span></div>
      <div class="row"><span class="dot"></span><span class="t">sglang QSA rebase onto main</span><span class="m">2h</span></div>
      <div class="row"><span class="dot"></span><span class="t">reme 工具瘦身 · disabledTools</span><span class="m">5h</span></div>
    </div>
    <div class="group">YESTERDAY</div>
    <div class="sess">
      <div class="row"><span class="dot"></span><span class="t">token-usage 面板修复</span><span class="m">1d</span></div>
      <div class="row"><span class="dot"></span><span class="t">AIME 2026 benchmark run</span><span class="m">1d</span></div>
    </div>
    <div class="foot"><span class="av"></span>lovedheart · ⚙ Settings</div>
  </aside>

  <section class="main">
    <div class="top"><span>千问大小姐皮肤移植到 DSH</span><span class="pill">Web GUI · 127.0.0.1:3080</span></div>
    <div class="flow"><div class="col">
      {hero}
      <div class="msg"><div class="who">You</div>
        <div class="bubble">Possible port to dsh and show the skin?</div></div>
      <div class="msg"><div class="who">Assistant · Qwen3.8</div>
        <div class="md">
          <p>Port is feasible. The 千问 skin is a flat <code>--ty-*</code> colour table, and every entry
          maps onto a DSH alias token — see <a>the mapping table</a> below.</p>
          <table>
            <tr><th>千问 token</th><th>DSH alias token</th><th>Verified</th></tr>
            <tr><td>--ty-background-base</td><td>--dsw-alias-bg-base</td><td class="ok">yes</td></tr>
            <tr><td>--ty-background-card</td><td>--dsw-alias-bg-layer-2</td><td class="ok">yes</td></tr>
            <tr><td>--ty-theme-primary</td><td>--dsw-alias-brand-primary</td><td class="ok">yes</td></tr>
            <tr><td>--ty-background-pc-sidebar</td><td>--dsw-specific-sidebar-fill</td><td class="ok">yes</td></tr>
            <tr><td>wallpaper layer</td><td>no colour token accepts url()</td><td class="no">unverified</td></tr>
          </table>
          <pre><span class="c">// ctx.theme.overrideTokens — one layer per skin pack</span>
<span class="f">ctx</span>.<span class="f">theme</span>.<span class="f">overrideTokens</span>(<span class="s">'dsh-skin-qianwen'</span>, {{
  <span class="s">'--dsw-alias-bg-base'</span>:  {{ light: <span class="s">'#eef1fa'</span>, dark: <span class="s">'#0e1224'</span> }},
  <span class="s">'--dsw-alias-brand-primary'</span>: {{ light: <span class="s">'#8a6a1f'</span>, dark: <span class="s">'#e5b969'</span> }},
}})</pre>
          <div class="tools"><span class="tool">✦ Palette</span><span class="tool">✦ Mascot</span><span class="tool">✦ Hero art</span><span>13 tokens folded · revision 4</span></div>
        </div>
      </div>
    </div></div>
    <div class="dock"><div class="composer">
      <div class="ph">Ask anything, or type / for commands…</div>
      <div class="crow"><span class="chip">Qwen3.8-Flash-Next</span><span class="chip">⌥ High reasoning</span>
        <span class="chip">danger-full-access</span><span class="send">↑</span></div>
    </div></div>
  </section>
</div>
"""


def page(title: str, tokens: dict, skin: dict | None, font: str, mono: str) -> str:
    extra = ""
    skin_css = ""
    if skin:
        wp = skin["wallpaper"]
        extra = (f'<div class="wallpaper" style="--wp-opacity:{SKINS_WALLPAPER_OPACITY.get(skin_key[0],0.86)};'
                 f'background-image:url("{wp}")"></div><div class="scrim"></div>'
                 f'<img class="mascot" src="{MASCOT}" alt="">')
        if skin.get("radius"):
            skin_css = ":root{" + ";".join(
                f"{k}:{skin['radius']}" for k in
                ("--dsw-radius-md", "--dsw-radius-lg", "--dsw-radius-xl", "--dsw-radius-panel")) + "}"
    return f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>{title}</title>
<style>{css_block({**DSH_DARK, **(skin['map'] if skin else {})})}
:root{{--font:{font};--mono:{mono}}}
{SHELL_CSS}{skin_css}</style></head><body>{extra}{shell(skin=skin)}</body></html>"""


MASCOT = "mascot-chibi.png"
SKINS_WALLPAPER_OPACITY = {"01-porcelain-starlight": 0.86, "07-velvet-veil": 0.92, "03-neon-cyber": 0.88}
skin_key = [""]

FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif'
MONO = '"SF Mono", "JetBrains Mono", Consolas, Menlo, monospace'

pages = {"vanilla-dsh-dark": page("DSH · vanilla dark", DSH_DARK, None, FONT, MONO)}
for key, skin in SKINS.items():
    skin_key[0] = key
    pages[f"skin-{key}"] = page(skin["label"], DSH_DARK, skin, FONT, MONO)

for name, html in pages.items():
    (OUT / f"{name}.html").write_text(html, encoding="utf-8")
    print("wrote", name + ".html")
