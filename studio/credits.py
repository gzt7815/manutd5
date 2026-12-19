"""Build human-readable credits from the three ledgers. Does not access external sites."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load(key):
    return json.loads((ROOT/'media'/(key+'.json')).read_text(encoding='utf8'))
def stamp(t):
    return f'{int(t//60):02d}:{t%60:05.2f}'
def outlink(s,url):
    return f'[{s.replace("|","·")}]({url.replace("(","%28").replace(")","%29")})'
def build():
    archive=load('archive')
    lines=['# 《曼联5 · 再赢一场》片源与署名','',
        '独立球迷作品。统计和选材截止日为 2026 年 12 月 19 日。音频、历史资料和观点转述分别列在下方。片内“纯路人”是虚构来电角色，台词为原创。',
        '',
        '## 王楚淇及比赛资料的原片索引','',
        '点击原片时间可跳往哔哩哔哩。时间码对应所列上传版本。日期按发布时的北京时间列出，比赛日按当地时间。平台重新剪辑或修改权限可能影响定位。上传者与赛事影像权利方可能不同。',
        '',
        '公开影片没有收录这组视频、音轨或弗兰克的社交平台照片。采访式片段并非新录采访。关于战术、判断和网络梗的表述来自看片后的独立转述。未克隆任何评论员的声音。','',
        '| 账号与节目 | 发布日期 | 原片起止 | 对应内容 |',
        '| --- | --- | --- | --- |']
    for src in load('watch'):
        for clip in src['clips']:
            name=outlink(src['author']+' · '+src['title'],src['url'])
            link=outlink(stamp(clip['start'])+' – '+stamp(clip['end']),src['url']+'?t='+str(int(clip['start'])))
            lines.append(f'| {name} | {src["date"]} | {link} | {clip["description"]} |')
    lines+=['','## 公开影片用到的影像与声音','',
        '照片经裁切、调色和取景运动处理，影片经节选、缩放、调色、局部定格或慢放。新增片头、字幕、图表和原创配乐。个别看台、交通与训练环境声作为跨场声音使用。署名不代表原作者参与或认可本片。按原页面列出的可选许可选用下表中的许可。',
        '',
        '航拍署名按摄影师要求列出。Photo/Map: Arne Müseler / [arne-mueseler.com](https://www.arne-mueseler.com/) / [CC-BY-SA-3.0](https://creativecommons.org/licenses/by-sa/3.0/de/deed.de)',
        '',
        '片中 1958 年英语新闻片来自 Universal Studios。2023 年节礼日对维拉的手机录像与该段现场声由 Locked Down Spectator 拍摄。理发店空镜由 Oxlaey 在槟城拍摄，仅用于说明理发这一动作。训练画面拍于 2011 年，美国新泽西州红牛竞技场。电车镜头摄于 2018 年。不同年份的资料照只说明人物或地点，不能用来推断当场人员与阵型。',
        '',
        '普通话旁白与来电为合成语音，分别使用云健和云希。五音主题与配乐为本片编写，以 GeneralUser GS 音源演奏。仓库不提供原始音色库。','',
        '| 文件与原页面 | 作者或来源 | 许可 |','| --- | --- | --- |']
    priority={'ogv':0,'webm':0,'mp3':1,'sf2':2}
    for f,it in sorted(archive.items(),key=lambda x:(priority.get(x[0].split('.')[-1],3),x[0])):
        name=outlink(it['name'],it['page'])
        author=it['author'].replace('|','·')
        license=outlink(it['license'],it['license_url'])
        lines.append(f'| {name} | {author} | {license} |')
    lines+=['','## 赛史与统计口径','']
    for entry in load('context'):
        lines += ['### '+entry['name'],'',entry['summary']+'  '+' · '.join(outlink(k['label'],k['url']) for k in entry['links']),'']
    lines+=['## 其他参考','',
        '研究球迷反串时参考了[虎扑的降级讨论](https://bbs.hupu.com/644351231.html)、[球迷的表演与“输学”](https://www.thepaper.cn/newsDetail_forward_32414838?commTag=true)、[反串的语言环境](https://www.huxiu.com/article/4870007.html?type=text)和[鸡锟苗师傅的视频](https://www.bilibili.com/video/BV1gu411o7Ei/)。没有引用用户 ID、复刻真实聊天截图或把虚构台词归给真实网友。',
        '',
        '素材清单见 [media/archive.json](media/archive.json)，原片定位见 [media/watch.json](media/watch.json)，事实来源见 [media/context.json](media/context.json)。复用前请阅读 [LICENSE.md](LICENSE.md)。']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    (ROOT/'CREDITS.md').write_text(build(),encoding='utf8')
