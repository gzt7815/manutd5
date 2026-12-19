# 曼联5 · 再赢一场

[![曼联5 · 再赢一场，老特拉福德的夜场看台](docs/poster.jpg)](https://github.com/gzt7815/manutd5/releases/tag/v1.0.0)

**一部 12 分 46 秒的独立球迷纪录短片**　普通话 · 中文字幕 · 17 个章节 · 2026 年 12 月 19 日

[下载 1080p 公开版](https://github.com/gzt7815/manutd5/releases/download/v1.0.0/ManU5-open-1080p.mp4)　·　[下载 720p 轻量版](https://github.com/gzt7815/manutd5/releases/download/v1.0.0/ManU5-open-720p.mp4)　·　[原片与时间码](CREDITS.md)　·　[字幕](captions/ManU5-open.srt)

曼联连赢五场，弗兰克就去剪头发。四场已经赢完了。第五场，客场打西汉姆联。

要理解一个人为什么肯为一场球等上两年，得先回诺坎普看一眼。比赛到了第九十分钟，曼联自己的门将跑进了拜仁的禁区。

## 从哪一段看起

| 公开版 | 镜头 |
| --- | --- |
| 00:00 | 《赛后情书》，同一张桌子，相隔 322 天 |
| 00:47 | 老特拉福德外墙上的钟，1958 年的英语新闻片 |
| 01:50 | 两个角球、三座奖杯，以及莫斯科的点球点 |
| 02:59 | 英超给“弗格森时间”排了一次名 |
| 03:53 | 莫耶斯拿到一份六年合同。这六年谁坐过那个位置？ |
| 05:56 | 维拉一役。请开声音，注意前排那顶毛线帽 |
| 06:30 | 帕尔默的帽子戏法和球迷口中的“祖训” |
| 08:05 | 卡里克的四后卫，王楚淇看见的第五个人 |
| 08:53 | 伦敦碗，补时第六分钟 |
| 09:41 | 二月说保级队难踢。到了十二月，谁是保级队？ |
| 10:59 | 同样踢完十五场，两支曼联差了二十五分 |
| 12:03 | 一个自称不看球的人，给自己定了闹钟 |

<img src="docs/bus.webp" width="49%" alt="三冠王游行的敞篷大巴"> <img src="docs/villa4.webp" width="49%" alt="2023 年老特拉福德看台录像">
<img src="docs/roll.webp" width="49%" alt="莫耶斯的六年合同期间"> <img src="docs/carrick.webp" width="49%" alt="迪亚洛回撤后的防守站位示意">

## 看片说明

片名拿《复联5》开了个玩笑。“纯路人”是编出来的球迷，没人替他背锅。比赛、积分、新闻片和看台录像都给出了出处。时间停在英超第 15 轮之后，曼联积 11 分，排名第 19，距第 17 名两分，**降级仍是悬念**。[英超球队页](https://www.premierleague.com/en/clubs/1/manchester-united/overview)会随新赛果更新。

[王楚淇的原片时间码](CREDITS.md#王楚淇及比赛资料的原片索引)区分《赛后情书》、即时解说和球迷二剪。公开版采用独立旁白转述和战术示意图，不含未取得再发行许可的博主原声、商业赛事转播或社交媒体照片。源站的授权状态可能变化。影片与 BBC、漫威及被提到的个人、俱乐部和机构没有合作或背书关系。

## 重建公开版

实测环境为 Windows、Python 3.12 和系统字体。中文使用 Noto Sans SC 与 Noto Serif SC 的可变字体，西文使用 Arial、Consolas 和 Impact。可用 `MANU5_FONTS` 指定含对应文件的字体目录，映射见 [lens.py](studio/lens.py)。依赖中包含 FFmpeg。源素材约 471 MB，另需给中间文件和影片留出数 GB。下载与合成语音需要联网，取决于原站和语音服务可用性。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe studio/fetch.py
.\.venv\Scripts\python.exe studio/voice.py
.\.venv\Scripts\python.exe studio/mix.py open
.\.venv\Scripts\python.exe studio/render.py open --jobs 2
.\.venv\Scripts\python.exe studio/check.py open --archive
```

- [台本](film/script.json)中的竖线标明字幕分句。语音引擎返回词级时间，剪辑、字幕、音乐及章节据此对齐。服务更新后重建的时长可能有差异。
- [画面](studio/picture.py)、[乐谱](studio/music.py)和[混音](studio/mix.py)可以分别修改。每条镜头单独编码，默认缓存到 `.cache`。设置 `MANU5_CACHE` 可换到独立目录。
- 公开片输出到 `outputs/ManU5-open-1080p.mp4`。工程内的 `studio` 审片分支需要另行取得的素材，仓库不提供抓取这些视频的工具，也不需要它们即可重建公开版。
- [完整署名](CREDITS.md)由 [三个来源清单](media) 生成。参见[复用说明](LICENSE.md)。
