# -*- coding: utf-8 -*-
# 大亚洲战争 v0.9.1:在另一位作者的 v0.9 上修逻辑错误 + 太约补强
import sys, re, json, math
sys.path.insert(0, '/home/claude/w8')
from common import *          # Tmx, reflow, fw, put, timed, follow, split_story ... (WIDTH=33, MAXW=36)
from tmxtext import Obj

SRC = '/home/claude/w9/v09.tmx'
V8 = '/home/claude/w8/out/大亚洲战争_v0.8.tmx'
DST = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/w9/out/大亚洲战争_v0.9.1.tmx'
T = Tmx(SRC)
O = Tmx(V8)
C = json.load(open('/home/claude/wg/out/asia_cities.json'))
stat = {}

NAME = {0: '中部战区', 1: '日本', 2: '东部战区', 3: '韩国', 4: '南部战区', 5: '澳大利亚', 6: '西部战区', 7: '印度', 8: '北部战区',
        9: '菲律宾', 10: '朝鲜', 11: '泰国', 12: '巴基斯坦', 13: '印度尼西亚', 14: '缅甸', 15: '马来西亚', 16: '孟加拉国',
        17: '越南', 18: '柬埔寨', 19: '斯里兰卡'}


def text_of(o):
    return o.get('globalMessage')


def color_of(o):
    return o.get('globalMessage_textColor')


# ───────────────────────── 1. 太约补强:印度(7)、澳大利亚(5)
add = json.load(open('/home/claude/w9/add_units.json'))
for team in (7, 5):
    anchor = [p for p in T.parts if isinstance(p, Obj) and not p.name and p.get('unit') and p.get('team') == str(team)][-1]
    i = T.parts.index(anchor)
    segs = []
    for u in [x for x in add if x['team'] == team]:
        segs.append('<object id="%d" x="%d" y="%d" width="20" height="20"><properties><property name="unit" value="%s"/>'
                    '<property name="team" value="%d"/></properties></object>' % (T.nextid, u['c'] * 20, u['r'] * 20, u['unit'], team))
        T.nextid += 1
    for j, s in enumerate(segs):
        T.parts.insert(i + 1 + 2 * j, '\n'); T.parts.insert(i + 2 + 2 * j, Obj(s))
    stat[f'补兵{team}'] = len(segs)

# ───────────────────────── 2. 开场:年份顺序、胜利条件、十城名单
dated = ['开场2', '开场3', '开场4', '开场5', '开场6', '开场7', '开场8', '开场9', '开场1']          # 2026 → 2029.2.27
col = {n: color_of(T.by[n]) for n in ['开场10', '开场11', '开场1+11'] + dated}
items = [(text_of(T.by[n]), col[n]) for n in dated]
items += [
    ('【阵营】亚洲分裂成两大集团：东亚防御倡议协定，与太平洋防务条约组织。\n单数号玩家属于东亚防御倡议协定，双数号玩家属于太平洋防务条约组织。\n中国以五大战区的名义参战：中部、东部、南部、西部、北部战区各占一席。', col['开场10']),
    (text_of(O.by['开场10']), col['开场11']),                                            # 胜利条件 + 十城名单
    (text_of(O.by['开场11']), col['开场1+11']),                                          # 己方五座也要守住 + ★
    ('【作战须知】摧毁城市的指挥中心之后，用地面部队占领新出现的中立指挥中心。\n「火已经点着了。」', col['开场1+11']),
]
names = ['开场1', '开场2', '开场3', '开场4', '开场5', '开场6', '开场7', '开场8', '开场9', '开场10', '开场11', '开场1+11']
timed(T, names, items, start=2, gap=1)
stat['开场条数'] = len(items)

# ───────────────────────── 3. 守城倒计时:恢复"十城在手…最后十秒"
for camp in 'AB':
    for k in range(4):
        n = f'守报{camp}{k}'
        T.by[n].set('globalMessage', reflow(text_of(O.by[n])))
stat['守报恢复'] = 8

# ───────────────────────── 4. 国N 阶段提示:恢复每国单写、数字取自阈值的版本
for s in range(1, 21):
    for k in range(3):
        head = f'国{s}_{k}讯'
        if T.msg(head) is None:
            continue
        seq_t = follow(T, head)
        seq_o = follow(O, head)
        msgs = [text_of(o) for o in seq_o]
        put(T, [o.name for o in seq_t], msgs, color_of(seq_t[0]))
        stat['国讯'] = stat.get('国讯', 0) + 1

# ───────────────────────── 5. A 方结局:停战口吻改成胜利口吻(B 方原文保留)
A_END = {
    '终A1': '东亚防御倡议协定的旗，同时升在了十座城市的旗杆上。\n从平壤到悉尼，这条线横跨了大半个亚洲。守军们用三分钟证明了一件事：\n这不是一时的运气。倒计时走完的时候，北京的指挥部里没有人欢呼，\n只有人把攥了一整夜的对讲机，轻轻放回了桌上。',
    '终A2': '太平洋防务条约组织的前线各部，在同一个小时里收到了同一份电报：\n停止抵抗，就地待命。电文只有两行。\n发报员发完以后摘下耳机，在桌前坐了很久，\n直到有人替他把窗户推开。',
    '终A3': '东京的受降仪式没有安排在宫殿里，而是一间普通的会议室。\n签字的间隙，一位翻译忽然说了一句不属于任何议程的话：\n“外面在下雪。这是这一代人第一次在春天看雪。”\n没有人去纠正他，也没有人接话。',
}
for n, t in A_END.items():
    T.by[n].set('globalMessage', reflow(t))
stat['A结局重写'] = 3

# ───────────────────────── 6. 占城头条的模板错误 + 陷落补写占领方
def fix_head(t_obj, ci, t):
    c = C[ci]['zh']; N = NAME[t]
    raw = t_obj.get('globalMessage'); lines = raw.split('\n')
    l0 = lines[0]; new = None
    tpl = [
        (f'【反攻】{c}回到{c}手中。', f'【反攻】{c}回到{N}手中。'),
        (f'【占领】{c}部队开进{c}，中立的旗帜降了下来。', f'【占领】{N}部队开进{c}，中立的旗帜降了下来。'),
        (f'【占领】{c}落入{c}之手。', f'【占领】{c}落入{N}之手。'),
    ]
    for a_, b_ in tpl:
        if l0 == a_:
            new = b_; key = '模板错误'
    if new is None and l0.startswith(f'【陷落】{c}城破。'):
        new = l0.replace(f'{c}城破。', f'{c}城破，{N}的部队进入城区。', 1); key = '补占领方'
    if new is None:
        return None
    if len(new) > 36:
        new = reflow(new)
    t_obj.set('globalMessage', '\n'.join([new] + lines[1:]))
    return key


for k in list(T.by):
    m = re.fullmatch(r'占(\d+)_(\d+)讯', k)
    if m:
        r = fix_head(T.by[k], int(m[1]), int(m[2]))
        if r:
            stat[r] = stat.get(r, 0) + 1

# ───────────────────────── 7. 播报节奏:按上一条字数定间隔(1~3 秒),头条 1 秒
def gap_for(prev_text):
    n = len(prev_text.replace('\n', ''))
    return '1s' if n <= 60 else ('2s' if n <= 110 else '3s')


for o in [p for p in T.parts if isinstance(p, Obj) and not p.dead and p.get('globalMessage') is not None]:
    w = o.get('warmup')
    if w not in ('1s', '2s', '3s', '4s', '5s'):
        continue
    act = (o.get('activatedBy') or '').strip()
    prev = T.by.get(act) if act and ',' not in act else None
    if prev is not None and prev.get('globalMessage') is not None:
        o.set('warmup', gap_for(prev.get('globalMessage')))
    else:
        o.set('warmup', O.by[o.name].get('warmup') if o.name in O.by else '1s')      # 头条:沿用 v0.8 的值

# ───────────────────────── 8. 清场时间 = 结局播完 + 6 秒
def sec(v):
    if not v: return 0.0
    mm = re.fullmatch(r'([\d.]+)(ms|s)?', v.strip()); return float(mm.group(1)) * (0.001 if mm.group(2) == 'ms' else 1)


def last_time(root):
    ch = {}
    for p in T.parts:
        if isinstance(p, Obj) and not p.dead:
            for s_ in (p.get('activatedBy') or '').split(','):
                if s_.strip(): ch.setdefault(s_.strip(), []).append(p)
    best = 0.0; st = [(root, 0.0)]
    while st:
        n, t0 = st.pop()
        for c in ch.get(n, []):
            tc = t0 + sec(c.get('warmup')) + sec(c.get('delay'))
            if c.get('globalMessage') is not None: best = max(best, tc)
            st.append((c.name, tc))
    return best


for camp in 'AB':
    wait = math.ceil(last_time(f'胜{camp}')) + 6
    for p in T.parts:
        if isinstance(p, Obj) and not p.dead and p.name.startswith(f'清{camp}_'):
            p.set('warmup', f'{wait}s')
    stat[f'结局{camp}播完+6s'] = f'{wait}s'

import os
os.makedirs(os.path.dirname(DST), exist_ok=True)
T.save(DST)
print(stat, DST)
