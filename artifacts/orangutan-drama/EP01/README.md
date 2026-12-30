# 猩动豪门 EP01：外卖妹竟是首富夫人

原创二维拟人红毛猩猩短剧；头部、面部、服装、衣饰、动作、镜头、场景、道具、字幕和环境音效由 render.py 程序绘制及合成，不包含素材库/影视作品画面，不使用版权音乐或真人/动物素材。中文台词以可视字幕呈现，当前无配音。

## 文件
- script.md：剧情和分镜剧本
- ep01.srt：可用于剪辑或补配音的中文字幕
- render.py：独立可复现的 Python 渲染程序
- 猩动豪门_EP01.mp4：58秒竖屏成片，含合成拟音（如单独提供）

## 复现
Python 3，Pillow，NumPy，FFmpeg（libx264/aac），Noto Sans/Serif CJK 字体。
```bash
python render.py
```
静帧预览：`python render.py --sample`。
