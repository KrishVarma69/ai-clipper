"""post_queue.csv, captions.txt and review.html."""
from __future__ import annotations

import csv
import datetime as dt
import html
import json
import math
import random
from pathlib import Path

from .util import banned_hits, fmt_time, log

PLATFORM_TAGS = {"youtube": ["#shorts"], "tiktok": [], "instagram": ["#reels"]}


def _norm_tag(t: str, prefix: str) -> str:
    t = str(t).strip()
    if not t:
        return ""
    return t if t.startswith(prefix) else prefix + t.lstrip("#@")


def tags_for(clip_i: int, platform: str, cfg: dict, rng: random.Random) -> tuple[str, list[str]]:
    camp = cfg.get("campaign") or {}
    mentions = [_norm_tag(m, "@") for m in camp.get("required_mentions") or []]
    required = [_norm_tag(h, "#") for h in camp.get("required_hashtags") or []]
    extra = [_norm_tag(h, "#") for h in camp.get("extra_hashtags") or []]
    rng.shuffle(extra)
    tags = required + extra[:4] + PLATFORM_TAGS.get(platform, [])
    seen, uniq = set(), []
    for t in tags:
        if t and t.lower() not in seen:
            seen.add(t.lower())
            uniq.append(t)
    rng.shuffle(uniq)
    text = " ".join([m for m in mentions if m] + uniq)
    return text, [m for m in mentions if m] + required


def schedule_times(n: int, cfg: dict) -> list[str]:
    sc = cfg.get("schedule") or {}
    per_day = max(1, int(sc.get("posts_per_day", 3)))
    first = int(sc.get("first_post_hour", 10))
    gap = float(sc.get("hours_between_posts", 4))
    if gap > 0:  # only as many as fit before midnight; the rest move to the next day
        per_day = min(per_day, max(1, math.ceil((24 - first) / gap)))
    day0 = dt.date.today() + dt.timedelta(days=1)
    out = []
    for i in range(n):
        d = day0 + dt.timedelta(days=i // per_day)
        when = dt.datetime.combine(d, dt.time(0, 0)) + dt.timedelta(hours=first + (i % per_day) * gap)
        out.append(when.strftime("%Y-%m-%d %H:%M"))
    return out


def write_outputs(folder: Path, meta: dict, clips: list[dict], cfg: dict, warnings: list[str]) -> dict:
    platforms = (cfg.get("schedule") or {}).get("platforms") or ["tiktok", "instagram", "youtube"]
    times = schedule_times(len(clips), cfg)
    rows = []
    for i, c in enumerate(clips):
        rng = random.Random(f"{c['file']}-tags")
        c["posts"] = []
        c["suggested_post_time"] = times[i]
        for p_i, platform in enumerate(platforms):
            cap = c["captions"][(i + p_i) % len(c["captions"])]
            tag_text, required = tags_for(i, platform, cfg, rng)
            post = {"platform": platform, "caption": cap, "tags": tag_text}
            c["posts"].append(post)
            rows.append({"file": c["file"], "title": c["title"], "caption": cap,
                         "mentions_hashtags": tag_text, "platform": platform,
                         "suggested_post_time": times[i], "score": c["score"],
                         "seconds": round(c["duration"]), "views": ""})
        c["required_tags"] = required if platforms else []
        # Moments where a banned word is spoken are dropped earlier; this covers the written captions.
        c["banned_hits"] = banned_hits(" ".join(p["caption"] for p in c["posts"]), cfg)
        if c["banned_hits"]:
            warnings.append(f"A caption for '{c['title']}' contains banned word(s): "
                            f"{', '.join(c['banned_hits'])}. Change it before posting.")
            log("WARNING: " + warnings[-1])
    with open(folder / "post_queue.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["file", "title", "caption", "mentions_hashtags", "platform",
                                          "suggested_post_time", "score", "seconds", "views"])
        w.writeheader()
        w.writerows(rows)

    lines = [f"AI Clipper captions - {meta.get('title', '')}", "=" * 60, ""]
    for c in clips:
        lines += [f"{c['file']}  |  {c['title']}  |  score {c['score']}  |  {fmt_time(c['start'])}-{fmt_time(c['end'])}",
                  ""]
        for p in c["posts"]:
            lines += [f"[{p['platform']}]", f"{p['caption']}", f"{p['tags']}".strip(), ""]
        lines += ["-" * 60, ""]
    (folder / "captions.txt").write_text("\n".join(lines), encoding="utf-8")

    data = {"title": meta.get("title"), "source": meta.get("source"), "campaign": (cfg.get("campaign") or {}).get("name"),
            "brief": (cfg.get("campaign") or {}).get("brief"), "clips": clips, "warnings": warnings}
    (folder / "clips.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    (folder / "review.html").write_text(review_html(data), encoding="utf-8")
    return data


def review_html(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(data.get("title") or "Clips")
    return REVIEW_TEMPLATE.replace("__TITLE__", title).replace("__DATA__", payload)


REVIEW_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>Review: __TITLE__</title>
<style>
/* Type: 14 / 16 / 20 / 26. Spacing: multiples of 4. Accent = things you can act on. */
:root{--bg:#f3f4f2;--card:#fff;--ink:#191c1a;--muted:#565d58;--line:#d9dcd8;--edge:#7d857f;--accent:#1d4fd0;--on-accent:#fff;--warn:#8a3b00;--warn-bg:#fdf0e3;--ok:#0b6b41;--ok-bg:#e4f4eb}
@media (prefers-color-scheme:dark){:root{--bg:#121413;--card:#1c1f1d;--ink:#eceeec;--muted:#a6ada8;--line:#343936;--edge:#7f8882;--accent:#9dbbff;--on-accent:#0d1a3a;--warn:#ffbe85;--warn-bg:#38260f;--ok:#7fdcab;--ok-bg:#15301f}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-wrap:anywhere}
.wrap{max-width:1040px;margin:0 auto;padding-inline:16px}
h1,h2,h3,p,ul{margin:0}
h1{font-size:26px;line-height:1.2;letter-spacing:-.01em;text-wrap:balance}
h2{font-size:20px;line-height:1.3;text-wrap:balance}
h3{font-size:14px;font-weight:600;color:var(--muted)}
header{padding-top:32px;padding-bottom:16px;display:grid;gap:12px}
.sub,.meta{color:var(--muted);font-size:14px}
summary{cursor:pointer;font-weight:600;padding:8px 0}
.brief{white-space:pre-wrap;max-width:68ch;color:var(--muted)}
.alert{background:var(--warn-bg);color:var(--warn);border-radius:8px;padding:12px 16px}
.alert ul{padding-left:20px}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}

.bar{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line)}
#export{margin-left:auto;flex:none}#export[hidden]{display:none}
.bar .wrap{display:flex;align-items:center;gap:16px;padding-top:8px;padding-bottom:8px}
#progress{font-weight:600;white-space:nowrap}
#jump{display:flex;gap:4px;overflow-x:auto;padding:4px}
#jump a{flex:none;min-width:44px;height:44px;padding:0 8px;display:grid;place-items:center;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);text-decoration:none;font-weight:600;font-variant-numeric:tabular-nums}
#jump a:hover{border-color:var(--accent)}
#jump a.alerted{color:var(--warn);background:var(--warn-bg);border-color:currentColor}
#jump a.ready{color:var(--ok);background:var(--ok-bg);border-color:currentColor}

main{padding-top:24px;padding-bottom:64px;display:grid;gap:24px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:24px;display:grid;grid-template:"video head" auto "video body" 1fr / 300px minmax(0,1fr);gap:16px 32px;scroll-margin-top:84px}
.video{grid-area:video}.head{grid-area:head;display:grid;gap:8px}.body{grid-area:body;display:grid;gap:16px;align-content:start}
video{display:block;width:100%;aspect-ratio:9/16;background:#000;border-radius:8px}
.top{display:flex;gap:16px;align-items:start;justify-content:space-between}
.status{flex:none;font-size:14px;font-weight:600;line-height:26px;color:var(--muted)}
.status.alerted{color:var(--warn)}.status.ready{color:var(--ok)}
.meta b{color:var(--ink)}
.reason{max-width:62ch}
.stack{display:grid;gap:8px}
.cap{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 16px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.cap .tags{color:var(--muted);font-size:14px}
.cap .plat{font-size:14px;font-weight:600;color:var(--muted)}
button{font:inherit;font-weight:600;min-width:88px;min-height:44px;padding:0 16px;border:1px solid var(--accent);border-radius:8px;background:transparent;color:var(--accent);cursor:pointer}
button:hover{background:var(--accent);color:var(--on-accent)}
button.done,button.done:hover{background:var(--ok-bg);border-color:var(--ok);color:var(--ok)}
.checks{display:grid;grid-template-columns:1fr 1fr;column-gap:24px}
.check label{display:flex;gap:12px;align-items:center;min-height:44px;cursor:pointer}
.check input{flex:none;width:20px;height:20px;margin:0;accent-color:var(--accent)}
.auto{display:block;font-size:14px;color:var(--ok)}.auto.bad{color:var(--warn)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}

@media (max-width:760px){
  header{padding-top:24px}
  .bar .wrap{flex-wrap:wrap;gap:4px 16px}
  #jump{order:1;flex:1 1 100%}
  .card{grid-template:"head" auto "video" auto "body" auto / minmax(0,1fr);padding:16px;gap:16px}
  .checks{grid-template-columns:minmax(0,1fr)}
  .video{background:#000;border-radius:8px}
  video{width:auto;max-width:100%;height:min(56vh,480px);margin:0 auto}
}
</style></head><body>
<header class="wrap"><h1>__TITLE__</h1><p class="sub" id="sub"></p><div id="warns"></div><div id="brief"></div></header>
<nav class="bar" aria-label="Clips"><div class="wrap"><span id="progress"></span><div id="jump"></div><button type="button" id="export" hidden>Save ready queue</button></div></nav>
<main class="wrap" id="list"></main>
<div class="sr" id="live" role="status"></div>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const $ = id => document.getElementById(id);
const store = (()=>{try{localStorage.setItem('_t','1');localStorage.removeItem('_t');return localStorage}catch(e){return null}})();
const key = 'ai-clipper:' + location.pathname;
let state = {}; try{ state = JSON.parse((store && store.getItem(key)) || '{}') }catch(e){}
const save = ()=>{ try{ store && store.setItem(key, JSON.stringify(state)) }catch(e){} };
const fmt = s => { s=Math.round(s); const h=Math.floor(s/3600), m=Math.floor(s%3600/60), x=s%60; return (h? h+':'+String(m).padStart(2,'0') : m)+':'+String(x).padStart(2,'0') };
const esc = s => String(s ?? '').replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const when = t => { const m=/^(\d+)-(\d+)-(\d+) (\d+):(\d+)$/.exec(t||''); return m ? new Date(m[1],m[2]-1,m[3],m[4],m[5]).toLocaleString([], {weekday:'short',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'}) : '' };
const PLATFORM = {tiktok:'TikTok', instagram:'Instagram', youtube:'YouTube'};
const REFRAME = {face:'follows the speaker', blur:'blurred background', split:'split screen'};

function copy(text, btn){
  const ok=()=>{btn.textContent='Copied';btn.classList.add('done');$('live').textContent='Caption copied';setTimeout(()=>{btn.textContent='Copy';btn.classList.remove('done');$('live').textContent=''},1400)};
  if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(ok, fallback) } else fallback();
  function fallback(){ const t=document.createElement('textarea'); t.value=text; t.style.position='fixed'; t.style.opacity='0'; document.body.appendChild(t); t.select(); let done=false; try{done=document.execCommand('copy')}catch(e){} t.remove(); btn.focus(); if(done) ok(); else prompt('Copy this caption:', text) }
}

$('sub').textContent = (D.campaign? `Campaign: ${D.campaign}. `:'') + 'Watch each clip and tick its checks before you post it.';
if ((D.warnings||[]).length) $('warns').innerHTML = `<div class="alert"><ul>${D.warnings.map(w=>`<li>${esc(w)}</li>`).join('')}</ul></div>`;
if (D.brief) $('brief').innerHTML = `<details ${String(D.brief).length<280?'open':''}><summary>Campaign brief</summary><div class="brief">${esc(D.brief)}</div></details>`;

const clips = D.clips.map((c, i) => {
  const req = c.required_tags || [], banned = c.banned_hits || [], posts = c.posts || [];
  // Every post needs every required tag, matched as a whole word (#acme is not #acmepartner).
  const missing = posts.flatMap(p => { const has=String(p.tags).toLowerCase().split(/\s+/); return req.filter(t=>!has.includes(t.toLowerCase())).map(t=>`${t} (${PLATFORM[p.platform]||p.platform})`) });
  const checks = [
    {k:'hook', label:'Hook lands within 2 seconds'},
    {k:'wm', label:'No watermark or other logos'},
  ];
  if (D.campaign || D.brief || banned.length) checks.push({k:'brief', label:'Follows the campaign brief'});
  if (req.length) checks.push({k:'tags', label:'Required tags in every caption', note: missing.length? 'Missing: '+missing.join(', ') : 'Checked automatically', bad: missing.length>0, on: !missing.length});
  // Ticks belong to the clip itself, not its position, so a re-render can't move them to another clip.
  const id = `${c.file}|${c.start}|${c.end}|`;
  return {c, i, posts, checks, id, banned, alerted: banned.length>0 || missing.length>0};
});
const isOn = (x, k) => state[x.id+k.k] ?? !!k.on;

const list = $('list');
clips.forEach(x => {
  const {c, i} = x, el = document.createElement('section');
  el.className='card'; el.id='clip-'+(i+1); el.setAttribute('aria-labelledby','t'+i);
  const t = when(c.suggested_post_time);
  el.innerHTML = `
   <div class="head">
     <div class="top"><h2 id="t${i}">${i+1}. ${esc(c.title)}</h2><span class="status"></span></div>
     <p class="meta"><b>${esc(c.score)}/10</b> · ${Math.round(c.duration)} seconds, from ${fmt(c.start)} to ${fmt(c.end)} · ${esc(REFRAME[c.reframe]||c.reframe)}${c.reframe_note? ' ('+esc(c.reframe_note)+')':''}<br>${t? `Suggested post time: <b>${esc(t)}</b> · `:''}${esc(c.file)}</p>
   </div>
   <div class="video"><video controls playsinline preload="metadata" src="${esc(String(c.file).split('/').map(encodeURIComponent).join('/'))}" aria-label="Clip ${i+1}"></video></div>
   <div class="body">
     ${x.banned.length? `<div class="alert"><b>Banned word in a caption:</b> ${esc(x.banned.join(', '))}. Change the caption before you post.</div>`:''}
     ${c.opening? `<p class="reason"><b>Opens with:</b> “${esc(c.opening)}…”</p>`:''}
     ${c.reason? `<p class="reason">${esc(c.reason)}</p>`:''}
     <div class="stack"><h3>Captions</h3><div>${x.posts.map((p,j)=>{const n=esc(PLATFORM[p.platform]||p.platform); return `<div class="cap"><div><div class="plat">${n}</div><div>${esc(p.caption)}</div><div class="tags">${esc(p.tags)}</div></div><button type="button" data-c="${i}" data-p="${j}" aria-label="Copy ${n} caption for clip ${i+1}">Copy</button></div>`}).join('')}</div></div>
     <div class="check"><h3>Before you post</h3><div class="checks">${x.checks.map((k,j)=>`<label><input type="checkbox" data-c="${i}" data-k="${j}" ${isOn(x,k)?'checked':''}><span>${esc(k.label)}${k.note?`<span class="auto ${k.bad?'bad':''}">${esc(k.note)}</span>`:''}</span></label>`).join('')}</div></div>
   </div>`;
  list.appendChild(el);
  const a = document.createElement('a'); a.href='#'+el.id; $('jump').appendChild(a);
  x.status = el.querySelector('.status'); x.link = a;
});

// Same columns as post_queue.csv, but only the clips marked ready.
let readyClips = [];
$('export').addEventListener('click', () => {
  const cell = v => '"'+String(v ?? '').replace(/"/g,'""')+'"';
  const rows = [['file','title','caption','mentions_hashtags','platform','suggested_post_time','score','seconds','views']];
  readyClips.forEach(x => x.posts.forEach(p => rows.push([x.c.file, x.c.title, p.caption, p.tags, p.platform, x.c.suggested_post_time, x.c.score, Math.round(x.c.duration), ''])));
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['\ufeff'+rows.map(r=>r.map(cell).join(',')).join('\r\n')+'\r\n'], {type:'text/csv'}));
  a.download = 'post_queue_ready.csv'; a.click(); setTimeout(()=>URL.revokeObjectURL(a.href), 1000);
});

function refresh(){
  let ready = 0; readyClips = [];
  clips.forEach(x => {
    const left = x.checks.filter(k=>!isOn(x,k)).length;
    const s = !left && !x.alerted ? 'ready' : x.alerted ? 'alerted' : '';
    if (s==='ready') { ready++; readyClips.push(x) }
    const text = s==='ready' ? 'Ready to post' : s==='alerted' ? 'Needs a fix' : `${left} check${left>1?'s':''} left`;
    x.status.textContent = text; x.status.className = 'status '+s;
    x.link.textContent = (x.i+1)+(s==='ready'?' ✓':s==='alerted'?' !':''); x.link.className = s;
    x.link.setAttribute('aria-label', `Clip ${x.i+1}: ${text}`);
  });
  $('export').hidden = !ready;
  $('progress').textContent = `${ready} of ${clips.length} ready`;
}
refresh();
list.addEventListener('click', e => { const b=e.target.closest('button[data-c]'); if(!b) return; const p=clips[b.dataset.c].posts[b.dataset.p]; copy((p.caption+'\n\n'+p.tags).trim(), b) });
list.addEventListener('change', e => { const d=e.target.dataset; if(d.k===undefined) return; const x=clips[d.c]; state[x.id+x.checks[d.k].k]=e.target.checked; save(); refresh() });
// Only one clip plays at a time.
list.addEventListener('play', e => { list.querySelectorAll('video').forEach(v=>{ if(v!==e.target) v.pause() }) }, true);
</script></body></html>
"""
