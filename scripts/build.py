#!/usr/bin/env python3
"""docs/topics/*.json + docs/config/variables.json -> 엑셀 모양 HTML 일괄 재생성 + 이력 갱신.
사용: python3 scripts/build.py
"""
import json, sys, datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CFG = json.loads((DOCS / "config/variables.json").read_text(encoding="utf-8"))
HIST = DOCS / "history/history.json"


def load_runs():
    runs = []
    for f in sorted((DOCS / "topics").glob("*.json")):
        runs.append((f.stem, json.loads(f.read_text(encoding="utf-8"))))
    return runs


def validate(runs):
    errs, seen = [], {}
    for run, items in runs:
        if len(items) != CFG["topics_per_run"]:
            print(f"[경고] {run}: {len(items)}개 (설정값 {CFG['topics_per_run']}개)")
        for it in items:
            i = it.get("id", "?")
            if i in seen:
                errs.append(f"{i}: 중복 id ({seen[i]}, {run})")
            seen[i] = run
            # 모든 항목은 출처(근거데이터)와 http 링크 필수
            if not it.get("evidence", "").strip():
                errs.append(f"{i}: 출처(근거데이터) 없음")
            if not it.get("link", "").startswith("http"):
                errs.append(f"{i}: 근거 링크 없음")
            if it.get("verdict") not in CFG["verdicts"]:
                errs.append(f"{i}: 판정값 오류 {it.get('verdict')}")
            if it.get("verdict") == "확정" and not it.get("quote", "").strip():
                errs.append(f"{i}: 원문 문장 없이 '확정' 불가")
            if it.get("product") not in CFG["products"]:
                errs.append(f"{i}: 없는 제품 키 {it.get('product')}")
    return errs


def update_history(runs):
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else {"runs": {}, "topics": {}}
    now = datetime.datetime.now().isoformat(timespec="seconds")
    for run, items in runs:
        hist["runs"].setdefault(run, {"built_first": now, "count": len(items)})
        for it in items:
            prev = hist["topics"].get(it["id"])
            cur = {"run": run, "month": it["month"], "topic": it["topic"], "verdict": it["verdict"]}
            if prev is None:
                hist["topics"][it["id"]] = {**cur, "changes": []}
            elif any(prev[k] != v for k, v in cur.items()):
                # 판정·주제가 바뀌면 이전 값을 남겨 둠
                prev["changes"].append({"at": now, "from": {k: prev[k] for k in cur}})
                prev.update(cur)
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")
    return hist


def product(key):
    # 제품 값은 "이름" 또는 {"name","url"}(세스코몰 링크)
    v = CFG["products"][key]
    return (v, "") if isinstance(v, str) else (v["name"], v.get("url", ""))


def product_html(key):
    name, url = product(key)
    return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(name)}</a>' if url else escape(name)


def season_html(it):
    # season_fit=false → 월별 이슈 해당 없음, season_note만 있으면 다른 달에서 옮겨온 항목
    note = escape(it.get("season_note", ""))
    if it.get("season_fit") is False:
        return f'<span class="badge na">월별 이슈 해당 없음</span> <small>{note}</small>'
    if note:
        return f'<span class="badge mv">월 이동</span> <small>{note}</small>'
    return '<span class="badge ok">계절 이슈 맞음</span>'


def linkify(url):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(url)}</a>' if url else ""


def item_table(n, it):
    p = product_html(it["product"])
    badge = "ok" if it["verdict"] == "확정" else "chk"
    rows = [
        ("구분", f"<b>{p}</b>"),
        ("주제", f"<b>{escape(it['topic'])}</b>"),
        ("발행 희망 월", f"{it['month']}월 · {escape(it['month_reason'])}"),
        ("계절 판단", season_html(it)),
        ("키포인트", escape(it["keypoint"])),
        ("출처·근거데이터", escape(it["evidence"])),
        ("근거 링크", linkify(it["link"])),
        ("원문 문장", escape(it["quote"]).replace(" / ", "<br>") or '<span class="empty">(비어 있음 · 원문 확인 필요)</span>'),
        ("판정", f'<span class="badge {badge}">{escape(it["verdict"])}</span>'),
        ("메모", escape(it.get("note", ""))),
        ("타겟", escape(it.get("target", ""))),
        ("주요키워드", escape(it.get("keywords", ""))),
    ]
    trs = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows if v)
    return f'<table class="sheet" id="{escape(it["id"])}"><caption>{n}. {escape(it["topic"])}</caption>{trs}</table>'


def render(runs):
    by_month = {}
    for run, items in runs:
        for it in items:
            by_month.setdefault(it["month"], []).append((run, it))
    # 1~12월 탭을 항상 만들어 두고, 데이터가 쌓이면 해당 탭에 채워짐
    latest = max(by_month) if by_month else 1
    tabs = "".join(
        f'<button role="tab" data-m="{m}" aria-selected="{str(m == latest).lower()}"'
        f'{" class=empty-tab" if m not in by_month else ""}>{m}월<span>{len(by_month.get(m, []))}</span></button>'
        for m in range(1, 13))
    secs = []
    for m in range(1, 13):
        lst = by_month.get(m, [])
        hidden = "" if m == latest else " hidden"
        head = f'<h2>{m}월 <small>· 계절 키워드: {escape(", ".join(CFG["seasonal"].get(str(m), [])))}</small></h2>'
        why = CFG.get("month_reasons", {}).get(str(m), "")
        if why:
            head += f'<p class="why"><b>{m}월 선정 이유</b>{escape(why)}</p>'
        if not lst:
            secs.append(f'<section role="tabpanel" id="m{m}"{hidden}>{head}<p class="none">아직 쌓인 주제가 없습니다.</p></section>')
            continue
        summary = "".join(
            f'<tr><td>{n}</td><td>{escape(r[:10])}</td><td><a href="#{escape(it["id"])}">{escape(it["topic"])}</a></td><td>{escape(it["month_reason"])}<br>{season_html(it)}</td>'
            f'<td>{product_html(it["product"])}</td><td>{escape(it["evidence"])}</td>'
            f'<td><a href="{escape(it["link"])}" target="_blank" rel="noopener">원문</a></td><td>{escape(it["verdict"])}</td></tr>'
            for n, (r, it) in enumerate(lst, 1))
        details = "".join(item_table(n, it) for n, (_, it) in enumerate(lst, 1))
        secs.append(
            f'<section role="tabpanel" id="m{m}"{hidden}>{head}'
            f'<div class="scroll"><table class="sum"><tr><th>#</th><th>선정일</th><th>주제</th><th>선정 이유</th><th>연결 제품·서비스</th><th>출처</th><th>링크</th><th>판정</th></tr>{summary}</table></div>'
            f'{details}</section>')
    built = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(CFG['page_title'])}</title>
<style>
:root{{--line:#bfbfbf;--head:#d9d9d9;--text:#1f2328;--sub:#59636e;--ok:#1a7f37;--chk:#b54708;--bg:#fff}}
@media (prefers-color-scheme:dark){{:root{{--line:#444;--head:#2d2f33;--text:#e6e6e6;--sub:#9aa0a6;--bg:#16181b;--ok:#4ac26b;--chk:#f0a35e}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.6 -apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all}}
main{{max-width:1100px;margin:0 auto;padding:32px 16px 64px}}
h1{{font-size:22px;margin:0 0 4px}} .meta{{color:var(--sub);font-size:13px;margin:0 0 12px}}
nav{{position:sticky;top:0;background:var(--bg);display:flex;gap:2px;overflow-x:auto;border-bottom:2px solid var(--line);z-index:1}}
nav button{{font:inherit;font-weight:600;color:var(--text);background:var(--head);border:1px solid var(--line);border-bottom:0;padding:6px 14px;cursor:pointer;white-space:nowrap}}
nav button span{{margin-left:4px;font-size:11px;color:var(--sub)}}
nav button.empty-tab{{opacity:.55}}
nav button[aria-selected=true]{{background:var(--bg);color:var(--ok);border-color:var(--ok)}}
.none{{color:var(--sub)}}
.why{{margin:0 0 14px;padding:10px 14px;border-left:3px solid var(--ok);background:var(--head);line-height:1.7}} .why b{{display:block;margin-bottom:2px}}
.sum td:nth-child(4){{min-width:200px;color:var(--sub)}}
h2{{font-size:18px;margin:40px 0 12px}} h2 small{{font-weight:400;color:var(--sub);font-size:13px}}
table{{width:100%;border-collapse:collapse;margin:0 0 24px}}
th,td{{border:1px solid var(--line);padding:6px 10px;vertical-align:top;text-align:left}}
th{{background:var(--head);font-weight:700;white-space:nowrap}}
.sheet th{{width:120px}} .sheet caption{{text-align:left;font-weight:700;padding:6px 0}}
.scroll{{overflow-x:auto;margin:0 0 24px}} .scroll table{{margin:0}}
.sum{{min-width:900px}} .sum td:first-child{{width:36px;text-align:center}} .sum td:nth-child(2){{white-space:nowrap}} .sum td:nth-child(3){{min-width:260px}}
a{{color:inherit;overflow-wrap:anywhere}}
.badge{{font-weight:700}} .badge.na{{color:var(--chk)}} .badge.mv{{color:#2f6fb3}} .badge.ok{{color:var(--ok)}} .badge.chk{{color:var(--chk)}}
.empty{{color:var(--chk)}}
@media (max-width:600px){{.sheet th{{width:84px;white-space:normal}}}}
@media print{{nav{{display:none}} section[hidden]{{display:block}} .sheet{{break-inside:avoid}}}}
</style></head><body><main>
<h1>{escape(CFG['page_title'])}</h1>
<p class="meta">작성 {escape(CFG['author'])} · 최종 생성 {built} · 판정 '확정'은 원문을 직접 열어 문장을 확인한 항목만</p>
<nav role="tablist">{tabs}</nav>
{''.join(secs)}
</main>
<script>
const tabs=document.querySelectorAll('nav button');
function show(m){{tabs.forEach(b=>b.setAttribute('aria-selected',b.dataset.m==m));
document.querySelectorAll('section[role=tabpanel]').forEach(s=>s.hidden=s.id!=='m'+m);}}
tabs.forEach(b=>b.onclick=()=>show(b.dataset.m));
document.querySelector('nav button[aria-selected=true]').scrollIntoView({{inline:'center',block:'nearest'}});
</script>
</body></html>"""


def main():
    runs = load_runs()
    errs = validate(runs)
    if errs:
        print("검증 실패:\n- " + "\n- ".join(errs))
        sys.exit(1)
    hist = update_history(runs)
    out = ROOT / CFG["output_file"]
    out.write_text(render(runs), encoding="utf-8")
    total = sum(len(i) for _, i in runs)
    print(f"완료: {out.relative_to(ROOT)} ({len(runs)}회차, {total}개 주제, 이력 {len(hist['topics'])}건)")


if __name__ == "__main__":
    main()
