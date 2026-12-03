# 千问大小姐皮肤 · Qianwen skins

Ports the seven built-in skins of [NanmiCoder/qwen-skin-plugin](https://github.com/NanmiCoder/qwen-skin-plugin)
(the 千问 desktop-app skin mod) to the DSH Web GUI as declarative themes.

## What is ported

- **Palette** — each skin's `skin.json` `--ty-*` colour table maps 1:1 onto the
  DSH alias tokens (`--dsw-alias-bg-base`, `--dsw-alias-brand-primary`,
  `--dsw-specific-sidebar-fill`, …) and is applied through the supported
  `ctx.theme.overrideTokens()` layer. The original dark values are used
  verbatim; a readable light-mode pair is derived per skin (hue preserved,
  lightness inverted, WCAG gate ≥ 4.5:1 at build time).
- **Wallpaper + scrim + mascot** — painted under the app frame on body
  pseudo-elements; the surfaces above them carry alpha, mirroring the
  upstream wallpaper / scrim / surfaceOpacity layering. The mascot and the ✦
  chip live in the `shell.overlay` slot.

## Usage

Click the **mascot** (bottom right) or the **✦ chip** to cycle through the
seven skins; the last stop restores the vanilla DSH look. The choice is
persisted per browser in localStorage.

## Not ported (and why)

The upstream MV3 extension, CDP injection daemon, full-screen intro
animation and particle engine are coupled to the 千问 desktop app's DOM and
were intentionally left behind; artwork and palettes are all that transfer.
Artwork © NanmiCoder, used from the public repository for local personal use.
