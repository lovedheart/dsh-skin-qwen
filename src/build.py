#!/usr/bin/env python3
"""Build the dsh-skin-qianwen bundle client module.

Inputs (raw/):  skin.json + wallpapers fetched from NanmiCoder/qwen-skin-plugin,
                shared mascot PNG.
Output:        ../client.js — DSH Client module: 7 skins mapped onto --dsw-*
               alias tokens (dark values verbatim from each skin's --ty-*
               table; light values derived), wallpaper/mascot as data URIs.

Layering model (mirrors upstream's wallpaper + scrim + translucent surfaces):
wallpaper and scrim are injected as body::before / body::after at z-index -1,
under the app; the colour tokens for the surfaces above them carry alpha so
the wallpaper shows through, exactly like upstream's surfaceOpacity.
"""

import base64
import io
import re
import json
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"

# --ty-* (千问 semantic token) -> --dsw-* (DSH alias token). Verbatim values.
MAP = {
    "--dsw-alias-bg-base": "--ty-background-base",
    "--dsw-alias-bg-layer-1": "--ty-background-area",
    "--dsw-alias-bg-layer-2": "--ty-background-card",
    "--dsw-alias-bg-module-platform": "--ty-background-capsule",
    "--dsw-alias-bg-overlay": "--ty-background-pop",
    "--dsw-alias-border-l1": "--ty-line-border",
    "--dsw-alias-border-l2": "--ty-line-heavier",
    "--dsw-alias-brand-primary": "--ty-theme-primary",
    "--dsw-alias-brand-primary-invert": "--ty-text-on-inverse",
    "--dsw-alias-label-primary": "--ty-text-primary",
    "--dsw-alias-label-secondary": "--ty-text-secondary",
    "--dsw-alias-label-tertiary": "--ty-text-caption",
    "--dsw-alias-label-caption": "--ty-text-caption",
    "--dsw-alias-state-business-primary": "--ty-text-link",
    "--dsw-alias-markdown-code-block": "--ty-background-setting",
    "--dsw-specific-sidebar-fill": "--ty-background-pc-sidebar",
    "--dsw-specific-bubble": "--ty-background-user-query",
    "--dsw-specific-menu": "--ty-background-menu",
}

# Surfaces that must stay translucent so the wallpaper layer reads through.
TRANSLUCENT_DARK = {
    # bg-base is painted by the app shell's own divs (frame/root), which sit in
    # the normal flow ABOVE the z-index:-1 wallpaper layer; opaque there = the
    # wallpaper never shows. Opaque surfaces keep falling back to bg-overlay.
    "--dsw-alias-bg-base": 0.42,
    "--dsw-alias-bg-layer-1": 0.82,
    "--dsw-alias-bg-layer-2": 0.86,
    "--dsw-specific-sidebar-fill": 0.88,
    "--dsw-specific-bubble": 0.90,
}
TRANSLUCENT_LIGHT = {
    "--dsw-alias-bg-base": 0.5,
    "--dsw-alias-bg-layer-1": 0.90,
    "--dsw-alias-bg-layer-2": 0.92,
    "--dsw-specific-sidebar-fill": 0.93,
    "--dsw-specific-bubble": 0.95,
}

SKINS = [
    # First entry: the user-supplied artwork; also the shipped default.
    ("custom-veil", "custom", "Veil Light · 灯影帷幕"),
    ("velvet-veil", "07-velvet-veil", "Velvet Veil · 帘影流光"),
    ("porcelain-starlight", "01-porcelain-starlight", "Porcelain Starlight · 青花星穹"),
    ("cloud-milktea", "02-cloud-milktea", "Cloud Milktea · 云间茶会"),
    ("neon-cyber", "03-neon-cyber", "Neon Cyber · 赛博霓虹"),
    ("sakura-twilight", "04-sakura-twilight", "Sakura Twilight · 落樱书阁"),
    ("ink-jade", "05-ink-jade", "Ink Jade · 墨韵宣纸"),
    ("amber-atelier", "06-amber-atelier", "Amber Atelier · 暖金夜读"),
]


# --- colour helpers -----------------------------------------------------------
def to_rgb(value):
    v = value.strip()
    if v.startswith("rgb(") or v.startswith("rgba("):
        return tuple(float(x) for x in v[v.index("(") + 1:v.index(")")].split(",")[:3])
    v = v.lstrip("#")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(c))) for c in rgb))


def hsl(rgb):
    r, g, b = (c / 255 for c in rgb)
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        return 0.0, 0.0, l
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = ((g - b) / d + (6 if g < b else 0)) / 6
    elif mx == g:
        h = ((b - r) / d + 2) / 6
    else:
        h = ((r - g) / d + 4) / 6
    return h, s, l


def from_hsl(h, s, l):
    if s == 0:
        v = round(l * 255)
        return (v, v, v)

    def f(t):
        t %= 1.0
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    return tuple(round(255 * f(h + off)) for off in (1 / 3, 0, -1 / 3))


def set_l(hex_color, target_l, target_s=None):
    h, s, _ = hsl(to_rgb(hex_color))
    return to_hex(from_hsl(h, s if target_s is None else target_s, target_l))


def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def contrast(a, b):
    def lum(rgb):
        r, g, b_ = (lin(c) for c in to_rgb(rgb)[:3])
        return 0.2126 * r + 0.7152 * g + 0.0722 * b_
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def rgba(hex_color, alpha):
    r, g, b = (round(c) for c in to_rgb(hex_color)[:3])
    return f"rgba({r}, {g}, {b}, {alpha})"


def derive_light(dark):
    """Dark-only 千问 skins -> readable light palette (hue preserved, L inverted)."""
    light = {
        "--dsw-alias-bg-base": set_l(dark["--dsw-alias-bg-base"], 0.97),
        "--dsw-alias-bg-layer-1": set_l(dark["--dsw-alias-bg-layer-1"], 0.985),
        "--dsw-alias-bg-layer-2": set_l(dark["--dsw-alias-bg-layer-2"], 1.0),
        "--dsw-alias-bg-module-platform": set_l(dark["--dsw-alias-bg-module-platform"], 0.93),
        "--dsw-alias-bg-overlay": "#ffffff",
        "--dsw-alias-border-l1": "rgba(0, 0, 0, 0.07)",
        "--dsw-alias-border-l2": "rgba(0, 0, 0, 0.14)",
        "--dsw-alias-brand-primary": set_l(dark["--dsw-alias-brand-primary"], 0.36, target_s=0.55),
        "--dsw-alias-brand-primary-invert": "#ffffff",
        "--dsw-alias-label-primary": set_l(dark["--dsw-alias-bg-base"], 0.16),
        "--dsw-alias-label-secondary": set_l(dark["--dsw-alias-bg-base"], 0.38),
        "--dsw-alias-label-tertiary": set_l(dark["--dsw-alias-bg-base"], 0.5),
        "--dsw-alias-label-caption": set_l(dark["--dsw-alias-bg-base"], 0.55),
        "--dsw-alias-state-business-primary": set_l(dark["--dsw-alias-state-business-primary"], 0.4, target_s=0.65),
        "--dsw-alias-markdown-code-block": set_l(dark["--dsw-alias-bg-base"], 0.945),
        "--dsw-specific-sidebar-fill": set_l(dark["--dsw-alias-bg-base"], 0.945),
        "--dsw-specific-bubble": set_l(dark["--dsw-specific-bubble"], 0.90),
        "--dsw-specific-menu": "#ffffffee",
    }
    # Readability floor: primary label >= 7:1 on both surfaces. Darker label
    # (lower L) raises contrast against the near-white light surfaces.
    # Readability floors. Darker label (lower L) raises contrast against the
    # near-white light surfaces; one cursor shared by both surfaces so fixing
    # the second can never re-lighten past the first.
    l = 0.16
    while any(contrast(light["--dsw-alias-label-primary"], light[s]) < 7.0
              for s in ("--dsw-alias-bg-base", "--dsw-alias-bg-layer-1")):
        if l <= 0.0:
            raise RuntimeError("light palette cannot reach 7:1 on both surfaces")
        l -= 0.02
        light["--dsw-alias-label-primary"] = set_l(dark["--dsw-alias-bg-base"], l)
    for role, token, surface, floor in (
            ("label-tertiary", "--dsw-alias-label-tertiary", "--dsw-alias-bg-base", 4.5),
            ("label-caption", "--dsw-alias-label-caption", "--dsw-alias-bg-base", 4.5)):
        l = 0.5 if role == "label-tertiary" else 0.55
        while contrast(light[token], light[surface]) < floor:
            if l <= 0.0:
                raise RuntimeError(f"light palette: {role} cannot reach {floor}:1 on {surface}")
            l -= 0.02
            light[token] = set_l(dark["--dsw-alias-bg-base"], l)
    return light


def apply_alpha(table, spec):
    out = dict(table)
    for token, alpha in spec.items():
        value = out[token]
        if not value.startswith("#"):
            raise RuntimeError(f"{token}={value!r}: translucency only supported for hex values")
        out[token] = rgba(value, alpha)
    return out


def transpose(light_table, dark_table):
    """overrideTokens takes Record<token, {light, dark}>, not per-mode tables."""
    names = sorted(set(light_table) | set(dark_table))
    missing = [n for n in names if n not in light_table or n not in dark_table]
    if missing:
        raise RuntimeError(f"token tables disagree: {missing}")
    return {n: {"light": light_table[n], "dark": dark_table[n]} for n in names}


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def main():
    themes = []
    checks = []
    for slug, dirname, label in SKINS:
        spec = json.loads((RAW / f"{dirname}.json").read_text(encoding="utf-8"))
        ty = spec["tokens"]
        missing = [d + " <- " + src for d, src in MAP.items() if src not in ty]
        if missing:
            raise RuntimeError(f"{dirname}: missing source tokens {missing}")
        dark_full = {d: ty[s] for d, s in MAP.items()}
        light_full = derive_light(dark_full)
        # opaque-palette readability gate (menus/modals keep opaque fallbacks)
        for pair in (("--dsw-alias-label-primary", "--dsw-alias-bg-base"),
                     ("--dsw-alias-label-secondary", "--dsw-alias-bg-layer-1"),
                     ("--dsw-alias-label-tertiary", "--dsw-alias-bg-base"),
                     ("--dsw-alias-label-caption", "--dsw-alias-bg-base")):
            for mode, table in (("dark", dark_full), ("light", light_full)):
                r = contrast(table[pair[0]], table[pair[1]])
                checks.append((r, slug, mode, pair[0]))
                if r < 4.5:
                    raise RuntimeError(f"{slug} {mode} {pair[0]} contrast {r:.2f} < 4.5")
        img = Image.open(RAW / f"{dirname}-wp.jpg").convert("RGB")
        if img.width > 1440:
            img = img.resize((1440, round(img.height * 1440 / img.width)), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=62, optimize=True)
        wp_path = RAW / f"{dirname}-1440.jpg"
        wp_path.write_bytes(buf.getvalue())
        dark_t = apply_alpha(dark_full, TRANSLUCENT_DARK)
        light_t = apply_alpha(light_full, TRANSLUCENT_LIGHT)
        base, base_light = dark_full["--dsw-alias-bg-base"], light_full["--dsw-alias-bg-base"]
        for value in (base, base_light):
            if re.fullmatch(r"#[0-9a-fA-F]{6}", value) is None:
                raise RuntimeError(f"{slug}: scrim base must be #rrggbb, got {value!r}")
        themes.append({
            "id": slug,
            "label": label,
            "opacity": spec.get("defaults", {}).get("wpOpacity", 0.86),
            "base": base,
            "baseLight": base_light,
            "tokens": transpose(light_t, dark_t),
            "wallpaper": data_uri(wp_path, "image/jpeg"),
        })

    mascot = Image.open(RAW / "mascot-chibi.png")
    mascot.thumbnail((220, 320), Image.LANCZOS)
    mbuf = io.BytesIO()
    mascot.save(mbuf, "WEBP", quality=78)
    (RAW / "mascot.webp").write_bytes(mbuf.getvalue())

    payload = json.dumps({"themes": themes,
                          "mascot": data_uri(RAW / "mascot.webp", "image/webp")},
                         ensure_ascii=False)
    (ROOT / "client.js").write_text(CLIENT_TEMPLATE.replace("__DATA__", payload),
                                    encoding="utf-8")
    print(f"wrote client.js ({len(payload)/1e6:.2f} MB payload), {len(themes)} skins")
    for r, slug, mode, tok in sorted(checks)[:4]:
        print(f"  tightest contrast {r:.2f}:1  {slug} {mode} {tok}")


CLIENT_TEMPLATE = r"""// Generated by src/build.py — 千问大小姐 skins ported to DSH --dsw-* tokens.
// Wallpaper + scrim live on body pseudo-elements (z-index:-1, under the app);
// surfaces above them carry alpha, mirroring upstream's wallpaper+scrim+surfaceOpacity
// model. Paint-order dependency: these stay visible because no element paints a
// background on <html> (body background propagates to the canvas). Verified for the
// shipped stylesheets (2026-12-03); an html background rule would bury them.
window.__ModuleLoader__.load({
  id: '@local/dsh-skin-qianwen',
  factory: function (require) {
    var React = require('react');
    var DATA = __DATA__;
    var STORAGE_KEY = 'dsh-skin-qianwen.active.v2';
    var DEFAULT_SKIN = 'custom-veil';

    function readSaved() {
      try {
        var saved = localStorage.getItem(STORAGE_KEY);
        if (saved === 'off') { return 'off'; }
        if (saved && DATA.themes.some(function (t) { return t.id === saved; })) { return saved; }
      } catch (ignored) {}
      return DEFAULT_SKIN;
    }

    var listeners = new Set();
    var current = readSaved();
    function skin() {
      if (current === 'off') { return null; }
      var found = null;
      for (var i = 0; i < DATA.themes.length; i++) { if (DATA.themes[i].id === current) { found = DATA.themes[i]; break; } }
      return found === null ? DATA.themes[0] || null : found;
    }
    function setSkin(id) { current = id; try { localStorage.setItem(STORAGE_KEY, id); } catch (ignored) {} listeners.forEach(function (fn) { fn(); }); }
    function cycle() {
      var ids = DATA.themes.map(function (t) { return t.id; });
      if (ids.length === 0) { return; }
      if (current === 'off') { setSkin(ids[0]); return; }
      var i = ids.indexOf(current);
      setSkin(i === ids.length - 1 ? 'off' : ids[i + 1]);
    }
    function subscribe(fn) { listeners.add(fn); return function () { listeners.delete(fn); }; }

    var CHROME_CSS = [
      '.qwq-mascot{position:fixed;right:16px;bottom:96px;width:118px;',
        'border:0;padding:0;background:none;cursor:pointer;line-height:0;',
        'filter:drop-shadow(0 6px 18px rgba(0,0,0,.45));animation:qwq-rise .5s ease}',
      '.qwq-mascot img{width:100%;border-radius:12px}',
      '@media (prefers-reduced-motion: reduce){.qwq-mascot{animation:none}}',
      '@keyframes qwq-rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}',
      '.qwq-chip{position:fixed;right:16px;bottom:66px;',
        'display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;',
        'border-radius:13px;cursor:pointer;font:500 12px/16px var(--dsw-font-family,inherit);',
        'color:var(--dsw-alias-label-secondary);background:var(--dsw-alias-bg-module-platform);',
        'border:.5px solid var(--dsw-alias-border-l2)}',
      '.qwq-chip:hover{background:var(--dsw-alias-interactive-bg-hover)}',
    ].join('\n');

    function hexToRgb(hex) {
      var v = hex.replace('#', '');
      var parts = [parseInt(v.slice(0, 2), 16), parseInt(v.slice(2, 4), 16), parseInt(v.slice(4, 6), 16)];
      if (parts.some(isNaN)) { return null; }
      return parts.join(',');
    }

    // Wallpaper and scrim: body pseudo-elements, painted under the app frame.
    // Wallpaper part is written only on skin change; the scrim gradient follows
    // the active palette mode (theme/change), so the big data URI is never re-parsed.
    function wallpaperCss(active) {
      if (active === null) { return ''; }
      return 'body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;'
        + 'background:url(' + active.wallpaper + ') right center/cover no-repeat;'
        + 'opacity:' + active.opacity + '}';
    }
    function scrimCss(active, scheme) {
      if (active === null) { return ''; }
      var rgb = hexToRgb(scheme === 'dark' ? active.base : active.baseLight);
      if (rgb === null) { return ''; }
      var stop = function (a) { return 'rgba(' + rgb + ',' + a + ')'; };
      return 'body::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;'
        + 'background:linear-gradient(90deg,' + stop(0.94) + ' 0%,' + stop(0.80) + ' 34%,'
        + stop(0.32) + ' 64%,' + stop(0.06) + ' 100%)}';
    }

    return {
      name: '@local/dsh-skin-qianwen',
      inject: ['theme', 'slots'],
      apply: function (ctx) {
        var style = document.createElement('style');
        style.dataset.qwq = 'chrome';
        var wpStyle = document.createElement('style');
        wpStyle.dataset.qwq = 'wallpaper';
        var scrimStyle = document.createElement('style');
        scrimStyle.dataset.qwq = 'scrim';
        var tokenDispose = function () {};
        var lastSkinId;      // id whose wallpaper is in wpStyle (undefined = none)
        var lastScrim = null;

        // Resources first: everything below is owned by this effect's disposer.
        ctx.effect(function () {
          document.head.append(style, wpStyle, scrimStyle);
          style.textContent = CHROME_CSS;
          return function () {
            tokenDispose();
            style.remove(); wpStyle.remove(); scrimStyle.remove();
          };
        }, 'qwq: resources');

        // overrideTokens replaces the previous layer of the same source, so
        // switching only sets the new one (one theme/change per click).
        var paintTokens = function () {
          var active = skin();
          tokenDispose = active === null ? function () {} : ctx.theme.overrideTokens('skin', active.tokens);
        };
        // Wallpaper text is rebuilt only when the skin changes (data URI ~150 KB).
        var paintWallpaper = function () {
          var active = skin();
          var id = active === null ? null : active.id;
          if (id === lastSkinId) { return; }
          lastSkinId = id;
          wpStyle.textContent = wallpaperCss(active);
        };
        var paintScrim = function (snapshot) {
          var active = skin();
          var scheme = snapshot && snapshot.active ? snapshot.active.colorScheme
            : (document.body.hasAttribute('data-ds-dark-theme') ? 'dark' : 'light');
          var css = scrimCss(active, scheme);
          if (css !== lastScrim) { lastScrim = css; scrimStyle.textContent = css; }
        };

        var repaint = function () {
          paintTokens();
          paintWallpaper();
          paintScrim();
        };
        repaint();
        ctx.effect(function () { return subscribe(repaint); }, 'qwq: skin subscription');
        ctx.effect(function () { return ctx.on('theme/change', paintScrim); }, 'qwq: palette watcher');

        ctx.slots.inject('shell.overlay', function () {
          return ctx.slots.register({ name: 'shell.overlay', id: 'qianwen-skin', order: 5 },
            function QwqOverlay() {
              React.useSyncExternalStore(subscribe, function () { return current; });
              var active = skin();
              var h = React.createElement;
              var title = '千问大小姐皮肤 · Qianwen skin (click to switch)';
              if (active === null) {
                // Stay reachable while off: this chip is the only way back in.
                return h('button', { className: 'qwq-chip', type: 'button', title: title, onClick: cycle },
                  '✦ 千问 · off');
              }
              return h(React.Fragment, null,
                h('button', { className: 'qwq-mascot', type: 'button', title: title, onClick: cycle },
                  h('img', { src: DATA.mascot, alt: '' })),
                h('button', { className: 'qwq-chip', type: 'button', title: title, onClick: cycle },
                  '✦ ' + active.label));
            });
        });
      },
    };
  },
});
"""

if __name__ == "__main__":
    main()
