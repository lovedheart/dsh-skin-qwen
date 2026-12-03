# dsh-skin-qianwen

千问大小姐 skins (https://github.com/NanmiCoder/qwen-skin-plugin) ported to the
DSH Web GUI as seven declarative `--dsw-*` themes plus a wallpaper, scrim and
mascot layer. Click the mascot to cycle skins.

Rebuild the client module (palettes, resized wallpapers, mascot) after
changing `raw/`:

    python3 src/build.py && node --check client.js
