# -*- coding: utf-8 -*-
# 把 TMX 里所有 globalMessage 重新换行:每行不超过 MAXW 字(默认 30)
# 做法:句子中间的折行先拼回整段(以 。！？…”」』）： 结尾才算一段的结束),再整段重排。
# 保证:去掉换行后的文字与原文逐字一致(仅半角标点统一成全角)。
import sys, re
sys.path.insert(0, '/home/claude/rw-map-editor/tools/mapgen')
import tmxtext as tt
from tmxtext import Tmx, Obj, reflow, fw

WIDTH, MAXW = 27, 30
SRC, DST = sys.argv[1], sys.argv[2]
TERM = '。！？…”」』）：'


def paragraphs(text):
    paras, cur = [], ''
    for ln in text.split('\n'):
        cur += ln
        if ln and ln[-1] in TERM:
            paras.append(cur); cur = ''
    if cur:
        paras.append(cur)
    return paras


T = Tmx(SRC)
n = changed = 0
worst = 0
for o in T.parts:
    if not isinstance(o, Obj) or o.dead:
        continue
    old = o.get('globalMessage')
    if old is None:
        continue
    n += 1
    new = '\n'.join(reflow(p, WIDTH, MAXW) for p in paragraphs(old))
    # 校验:文字不丢不改
    assert fw(old.replace('\n', '')) == new.replace('\n', ''), (o.name, old[:40], new[:40])
    for ln in new.split('\n'):
        worst = max(worst, len(ln))
        assert len(ln) <= MAXW + 1, (o.name, len(ln), ln)
    if new != old:
        o.set('globalMessage', new); changed += 1
T.save(DST)
print(f'消息 {n} 条,重排 {changed} 条,最长行 {worst} 字 → {DST}')
