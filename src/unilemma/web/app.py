"""FastAPI application exposing the universal lemmatizer over HTTP.

Two surfaces:

* ``GET /``             - a single self-contained HTML page (no external assets),
                          so it works unchanged at the root or behind an nginx
                          path prefix such as ``/lemmatizer/``.
* ``POST /api/lemmatize`` - JSON in, JSON out. The response carries the full
                          per-tier contract plus a ``summary`` that makes the
                          provenance explicit: which language was detected, which
                          tier produced each lemma, and whether any grammar used
                          was *generated* (provisional) rather than *curated*.

The lemmatizer pipeline itself is unchanged; this module only adapts it to the
web and never hides how a lemma was produced.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from ..config import Config
from ..contract import LemmatizeResult
from ..pipeline import UniversalLemmatizer

_LID_CHOICES = {"auto", "glotlid", "interpretable", "neural"}
_GEN_CHOICES = {"template", "neural"}


class LemmatizeRequest(BaseModel):
    text: str = Field(..., description="raw text in any language/script")
    lid: str = Field("auto", description="language detection variant")
    generate: str = Field("template", description="how to build rules for a rule-less language")
    hint: str | None = Field(None, description="force a language (code or ISO 639-3)")
    lemmatizer: str | None = Field(None, description="explicit lingua-rules lemmatizer code (see /api/languages); overrides detection")
    format: str = Field("json", description="json (full contract) | conllu (CoNLL-U text: UPOS, UD FEATS, all readings in MISC)")


@lru_cache(maxsize=8)
def _lemmatizer(lid: str, generate: str) -> UniversalLemmatizer:
    """One pipeline per (lid, generate); construction scans the rule repos, so cache it."""
    return UniversalLemmatizer(Config(), lid=lid, generation=generate)


def _summarise(result: LemmatizeResult) -> dict:
    languages: list[dict] = []
    seen: set[tuple] = set()
    tiers: list[str] = []
    provisional = False
    token_count = 0
    for seg in result.segments:
        token_count += len(seg.tokens)
        if seg.tier not in tiers:
            tiers.append(seg.tier)
        lang = seg.language
        key = (lang.iso639_3, lang.status, lang.method)
        if key not in seen:
            seen.add(key)
            languages.append({
                "iso639_3": lang.iso639_3,
                "status": lang.status,
                "method": lang.method,
                "confidence": round(lang.confidence, 3),
                "script": lang.script,
            })
        if seg.tier in ("B", "C") or lang.status in ("generated", "unknown"):
            provisional = True
        if seg.grammar is not None and seg.grammar.status == "provisional":
            provisional = True
    return {
        "languages": languages,
        "tiers": tiers,
        "provisional": provisional,
        "token_count": token_count,
    }


_SAFE = re.compile(r"^[a-z0-9_]{1,64}$")


def _code_for(lem: UniversalLemmatizer, seg) -> dict:
    """Which code lemmatized this segment, as a path the UI can show:
    published  lemmatizers/<ISO 639-3>.py         (a curated grammar, or a seed language)
    generated  generated/<target>_from_<donor>.py (no lemmatizer of its own: a related
               language's grammar adapted on the fly, written out on first request)
    donor      lemmatizers/<donor>.py             (neural generation: the LLM answer has no
               code; this is the related grammar it was given)"""
    from ..modules import generated_name, module_name_for
    g = seg.grammar
    if seg.tier == "A" and g is not None:
        return {"lemmatizer_module": f"lemmatizers/{module_name_for(lem.repo, g.id.split('@')[0])}.py",
                "lemmatizer_code_kind": "published", "lemmatizer_code_note": None}
    if g is not None and "@template:" in g.id:
        target, donor = g.id.split("@template:")
        return {"lemmatizer_module": f"generated/{generated_name(target, donor)}.py",
                "lemmatizer_code_kind": "generated",
                "lemmatizer_code_note": f"no lemmatizer of its own: the grammar of "
                                        f"{module_name_for(lem.repo, donor)} adapted on the fly"}
    iso = seg.language.iso639_3
    if iso and iso in set(lem.neural_gen.seeds.languages()) and \
            (lem.cfg.modules_path / f"{iso}.py").is_file():
        return {"lemmatizer_module": f"lemmatizers/{iso}.py", "lemmatizer_code_kind": "published",
                "lemmatizer_code_note": "the service used the on-prem LLM with these seeds; this "
                                        "module is the transparent version built from the same seeds"}
    donor = next((s.split(":", 1)[1] for s in (g.sources if g else []) if s.startswith("donor:")), None)
    if donor and donor != "None" and donor in lem.repo.languages():
        return {"lemmatizer_module": f"lemmatizers/{module_name_for(lem.repo, donor)}.py",
                "lemmatizer_code_kind": "donor",
                "lemmatizer_code_note": "lemmatized by the on-prem LLM; an LLM answer has no code "
                                        "of its own, this is the related grammar it was given"}
    return {"lemmatizer_module": None, "lemmatizer_code_kind": None,
            "lemmatizer_code_note": "no lemmatizer and no related grammar: words returned unchanged"}


def _module_source(lem: UniversalLemmatizer, path: str) -> str:
    """Source of a published or generated module; generated ones are written on first use."""
    folder, _, name = path.partition("/")
    stem = name[:-3] if name.endswith(".py") else ""
    if not _SAFE.match(stem):
        raise HTTPException(status_code=400, detail="bad module path")
    if folder == "lemmatizers":
        f = lem.cfg.modules_path / f"{stem}.py"
        if not f.is_file():
            raise HTTPException(status_code=404, detail=f"no published module {path}")
        return f.read_text(encoding="utf-8")
    if folder != "generated" or "_from_" not in stem:
        raise HTTPException(status_code=400, detail="bad module path")
    out = Path(lem.cfg.generated_path) / "_modules"
    f = out / f"{stem}.py"
    if f.is_file():
        return f.read_text(encoding="utf-8")
    target, donor = stem.split("_from_", 1)
    if donor not in lem.repo.languages():
        raise HTTPException(status_code=404, detail=f"unknown donor {donor}")
    lang_name, target = target, stem                          # display name / grammar folder
    from ..codegen import module_from_lemmatizer
    # only grammars a lemmatize request actually adapted (never build one for an arbitrary
    # name: this endpoint is public), and only if it was cloned from THIS donor
    grepo = lem.template.repo_for_generated()
    gli = grepo.languages().get(target)
    if gli is None:
        raise HTTPException(status_code=404, detail="this generated grammar is not on the server "
                                                    "(any more): lemmatize the text again")
    import yaml
    meta = yaml.safe_load((gli.dir / "lang.yaml").read_text(encoding="utf-8")) or {}
    if meta.get("donor") != donor:
        raise HTTPException(status_code=409, detail=f"'{target}' is now adapted from "
                                                    f"{meta.get('donor')}, not {donor}: lemmatize again")
    # the very lemmatizer the results came from (the donor's cached one while the folder is
    # an unchanged copy), so the code shown matches the output and is not rebuilt cold
    glem = lem.lemmatizer_for_generated(target, donor)
    grepo, gcode = (lem.repo, donor) if glem.repo is lem.repo else (grepo, target)
    dli = lem.repo.languages()[donor]
    language = {"module": stem, "code": lang_name, "name": lang_name, "iso639_3": None,
                "kind": "generated", "donor": donor, "source": f"template adaptation of {donor}"}
    path_out, _ = module_from_lemmatizer(
        glem, grepo, gcode, out, stem,
        f"PROVISIONAL lemmatizer for '{lang_name}' - no lemmatizer of its own; adapted from {dli.name} ({donor})",
        f"the lingua-rules grammar of {dli.name} ({donor}), cloned for '{lang_name}' by template adaptation "
        f"(generated on the fly; NOT a curated grammar of '{lang_name}')", language)
    return path_out.read_text(encoding="utf-8")


def create_app() -> FastAPI:
    app = FastAPI(title="Universal Lemmatizer", docs_url="/api/docs", openapi_url="/api/openapi.json")

    # load GlotLID (~15 s for model_v4.bin) in the background at startup, not on a request
    def _warm():
        try:
            gl = _lemmatizer("auto", "template").glotlid
            if gl.available:
                gl.model()
        except Exception:  # noqa: BLE001 - warm-up is best effort
            pass
    import threading
    threading.Thread(target=_warm, daemon=True).start()

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return INDEX_HTML

    @app.get("/api/languages")
    def languages() -> dict:
        """Every curated lemmatizer a user can select, with the parts of speech it covers."""
        items = [{"code": li.code, "name": str(li.name), "iso639_3": li.iso639_3,
                  "categories": list(li.categories)}
                 for li in _lemmatizer("auto", "template").available_lemmatizers()]
        seeded = [{"iso639_3": iso, "name": name}
                  for iso, name in _lemmatizer("auto", "template").available_seed_languages()]
        return {"count": len(items), "lemmatizers": items, "seeded": seeded,
                "counts": {"rule_based": len(items), "seeded": len(seeded)}}

    @app.get("/api/module", response_class=PlainTextResponse)
    def module(path: str, lid: str = "auto", generate: str = "template") -> PlainTextResponse:
        """Source code of the lemmatizer a result names (lemmatizers/... or generated/...)."""
        lem = _lemmatizer(lid if lid in _LID_CHOICES else "auto",
                          generate if generate in _GEN_CHOICES else "template")
        return PlainTextResponse(_module_source(lem, path), media_type="text/plain; charset=utf-8")

    @app.post("/api/lemmatize")
    def lemmatize(req: LemmatizeRequest) -> JSONResponse:
        if not req.text or not req.text.strip():
            raise HTTPException(status_code=400, detail="input text is empty")
        lid = req.lid if req.lid in _LID_CHOICES else "auto"
        generate = req.generate if req.generate in _GEN_CHOICES else "template"
        hint = (req.hint or "").strip() or None
        chosen = (req.lemmatizer or "").strip() or None
        lem = _lemmatizer(lid, generate)
        if chosen and not lem.repo.has_rules(chosen):
            raise HTTPException(status_code=400, detail=f"unknown lemmatizer: {chosen}")
        if lid == "glotlid" and not chosen and not hint and not lem.glotlid.available:
            raise HTTPException(status_code=503, detail=lem.glotlid.why_unavailable())
        try:
            result = lem.lemmatize(req.text, hint_language=hint, lemmatizer=chosen)
        except Exception as exc:  # noqa: BLE001 - surface failures as 500 JSON, not a stack trace
            raise HTTPException(status_code=500, detail=f"lemmatization failed: {exc}") from exc
        from ..conllu import render
        conllu_text = render(result)
        if req.format == "conllu":
            return PlainTextResponse(conllu_text, media_type="text/plain; charset=utf-8")
        payload = result.to_dict()
        # every segment names the code that lemmatized it (see _code_for)
        for seg, sd in zip(result.segments, payload["segments"]):
            sd.update(_code_for(lem, seg))
        payload["conllu"] = conllu_text
        payload["input"] = req.text
        payload["summary"] = _summarise(result)
        return JSONResponse(payload)

    return app


# --- single-file page: inline CSS + JS, relative API path (prefix-safe) ---------
INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Universal Lemmatizer</title>
<style>
  :root{
    --bg:#f6f7f9; --panel:#ffffff; --ink:#1f2421; --muted:#5b6670; --line:#e2e6ea;
    --accent:#2e3f7a; --accent-ink:#fff; --a:#2e7d32; --c:#a9741c; --warn:#b23b3b;
    --chip:#eef1f6;
  }
  @media (prefers-color-scheme:dark){
    :root:not([data-theme="light"]){
      --bg:#14171a; --panel:#1d2126; --ink:#e8eaed; --muted:#9aa4ad; --line:#2b3138;
      --accent:#9fb3ff; --accent-ink:#14171a; --a:#7bd389; --c:#e0b25a; --warn:#ef8e8e;
      --chip:#262c33;
    }
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);
       font:15px/1.5 ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
  .wrap{max-width:960px;margin:0 auto;padding:24px 16px 64px}
  h1{font-size:22px;margin:0 0 2px}
  .sub{color:var(--muted);margin:0 0 20px;font-size:13.5px}
  .panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:16px}
  textarea{width:100%;min-height:120px;resize:vertical;border:1px solid var(--line);border-radius:8px;
           background:var(--bg);color:var(--ink);padding:10px 12px;font-size:15px;font-family:inherit}
  .row{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;margin-top:12px}
  .field{display:flex;flex-direction:column;gap:4px}
  label{font-size:12px;color:var(--muted)}
  select,input[type=text]{border:1px solid var(--line);border-radius:8px;background:var(--bg);
           color:var(--ink);padding:8px 10px;font-size:14px;min-width:150px}
  button{border:0;border-radius:8px;padding:9px 18px;font-size:14px;font-weight:600;cursor:pointer}
  .go{background:var(--accent);color:var(--accent-ink)}
  .go:disabled{opacity:.6;cursor:progress}
  .examples{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
  .ex{background:var(--chip);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:12.5px;cursor:pointer;color:var(--ink)}
  .seg{border:1px solid var(--line);border-radius:10px;padding:12px;margin-top:12px}
  .badges{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px}
  .chip{display:inline-flex;gap:6px;align-items:center;background:var(--chip);border:1px solid var(--line);
        border-radius:999px;padding:3px 10px;font-size:12.5px}
  .tierA{color:var(--a);font-weight:700}.tierC,.tierB{color:var(--c);font-weight:700}
  .prov{background:rgba(169,116,28,.14);border-color:var(--c);color:var(--c)}
  .cur{background:rgba(46,125,50,.14);border-color:var(--a);color:var(--a)}
  table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:4px}
  th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
  th{color:var(--muted);font-weight:600;font-size:12px}
  td.lemma{font-weight:600}
  .origin{font-size:11.5px;color:var(--muted)}
  .note{font-size:12.5px;color:var(--c);margin-top:8px}
  details{margin-top:14px}summary{cursor:pointer;color:var(--muted);font-size:13px}
  pre.code{max-height:480px;font-size:12px;white-space:pre}
  pre{overflow:auto;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:12px;font-size:12.5px}
  .err{color:var(--warn);margin-top:12px}
  .pick{display:flex;flex-direction:column;gap:6px;margin-top:12px}
  .pick .controls{display:flex;flex-wrap:wrap;gap:8px}
  .pick select{flex:1 1 420px;min-width:260px}
  .pick input{flex:0 1 220px}
  .cov{font-size:12.5px;color:var(--muted)}
  .cov.warn{color:var(--c)}
  footer{color:var(--muted);font-size:12px;margin-top:24px}
</style>
</head>
<body>
<div class="wrap">
  <h1>Universal Lemmatizer</h1>
  <p class="sub">Paste text in <b>any language or script</b>. The system detects the language and either
     applies curated rules directly (Tier&nbsp;A) or, when no rules exist, finds the nearest relatives and
     generates an <b>approximate, provisional</b> grammar (Tier&nbsp;B/C). Provenance is shown for every result.</p>

  <div class="panel">
    <textarea id="text" placeholder="e.g. The cats were running down the street."></textarea>
    <div class="examples" id="examples"></div>
    <div class="pick">
      <label for="lemmatizer">Language &mdash; <span id="lemcount">loading…</span></label>
      <div class="controls">
        <input type="text" id="lemfilter" placeholder="filter: name or code" aria-label="filter lemmatizers">
        <select id="lemmatizer">
          <option value="">auto &mdash; detect the language</option>
        </select>
      </div>
      <div class="cov" id="lemcov">Choose the language explicitly to skip detection and test that lemmatizer directly.</div>
    </div>
    <div class="row">
      <div class="field">
        <label for="lid">Language detection</label>
        <select id="lid">
          <option value="auto">auto</option>
          <option value="interpretable">interpretable (corpora/lexicons)</option>
          <option value="glotlid">GlotLID (fastText, 2,411 languages)</option>
          <option value="neural">neural (LLM)</option>
        </select>
      </div>
      <div class="field">
        <label for="generate">If no rules exist</label>
        <select id="generate">
          <option value="template">template (clone a relative)</option>
          <option value="neural">neural (LLM synthesis)</option>
        </select>
      </div>
      <div class="field">
        <label for="hint">Language hint (optional)</label>
        <input type="text" id="hint" placeholder="e.g. rus, hun, hat">
      </div>
      <button class="go" id="go">Lemmatize</button>
    </div>
  </div>

  <div id="out"></div>
  <footer>Tier A = curated rules applied directly · Tier B/C = grammar generated from relatives (provisional).
    Implements the <i>Mother of Lemmatizers</i> design.</footer>
</div>
<script>
const EXAMPLES = [
  ["English", "The cats were running down the street."],
  ["Русский", "Собаки бежали по улице и громко лаяли."],
  ["Latina",  "Pueri in horto cum canibus currebant."],
  ["Unknown (Haitian)", "Timoun yo ap jwe nan lakou lekòl la."],
];
const $ = s => document.querySelector(s);
const esc = s => (s==null?"":String(s)).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));

function examples(){
  const box = $("#examples");
  EXAMPLES.forEach(([name,txt])=>{
    const b=document.createElement("button");
    b.className="ex"; b.textContent=name;
    b.onclick=()=>{ $("#text").value=txt; };
    box.appendChild(b);
  });
}

const POS = {nouns:"N", verbs:"V", adjectives:"Adj", pronouns:"Pron", articles:"art"};
let LEMS = [], SEEDS = [];
const posTags = cats => cats.map(c=>POS[c]||c).join(" ");

function fillLemmatizers(){
  const q = $("#lemfilter").value.trim().toLowerCase();
  const sel = $("#lemmatizer"), keep = sel.value;
  const shown = LEMS.filter(l => !q || l.name.toLowerCase().includes(q) || l.code.toLowerCase().includes(q)
                                   || (l.iso639_3||"").toLowerCase().includes(q));
  const seeds = SEEDS.filter(l => !q || l.name.toLowerCase().includes(q) || l.iso639_3.toLowerCase().includes(q));
  sel.innerHTML = `<option value="">auto — detect the language</option>` +
    `<optgroup label="Rule-based lemmatizers (curated rules, Tier A) — ${shown.length}">` +
    shown.map(l=>`<option value="rule:${esc(l.code)}">${esc(l.name)} · ${esc(l.code)}${l.iso639_3&&l.iso639_3!==l.code?" ("+esc(l.iso639_3)+")":""} · ${esc(posTags(l.categories))}</option>`).join("") +
    `</optgroup><optgroup label="No rules — LLM with same-language seed examples (provisional) — ${seeds.length}">` +
    seeds.map(l=>`<option value="seed:${esc(l.iso639_3)}">${esc(l.name)} · ${esc(l.iso639_3)} · seeds</option>`).join("") +
    `</optgroup>`;
  const vals = [...sel.options].map(o=>o.value);
  if (vals.includes(keep)) sel.value = keep;
  else if (q && vals.length > 1) sel.value = vals[1];
  const total = LEMS.length + SEEDS.length;
  $("#lemcount").textContent = q ? `${shown.length + seeds.length} of ${total} match`
     : `${total} languages: ${LEMS.length} rule-based + ${SEEDS.length} seed-based`;
  describeChoice();
}

function describeChoice(){
  const v = $("#lemmatizer").value, cov = $("#lemcov");
  $("#lid").disabled = $("#generate").disabled = $("#hint").disabled = !!v;
  if (!v){ cov.className="cov"; cov.textContent="Choose the language explicitly to skip detection and test that lemmatizer directly."; return; }
  if (v.startsWith("seed:")){
    cov.className = "cov warn";
    cov.textContent = "No curated rules for this language: the on-prem LLM lemmatizes it, guided by verified same-language examples. Results are provisional.";
    return;
  }
  const code = v.slice(5);
  const l = LEMS.find(x=>x.code===code); if(!l) return;
  const missing = ["nouns","verbs","adjectives","pronouns"].filter(c=>!l.categories.includes(c));
  cov.className = missing.length ? "cov warn" : "cov";
  cov.textContent = `Covers: ${l.categories.join(", ")}.` + (missing.length
     ? ` Words of other classes (${missing.join(", ")}) get no rule and come back with origin "fallback".`
     : " Full set of major inflecting parts of speech.");
}

async function loadLemmatizers(){
  try{
    const r = await fetch("api/languages"); const d = await r.json();
    LEMS = d.lemmatizers || []; SEEDS = d.seeded || []; fillLemmatizers();
  }catch(e){ $("#lemcount").textContent = "list unavailable: "+(e.message||e); }
}

function badge(txt, cls){ return `<span class="chip ${cls||''}">${txt}</span>`; }

function renderSummary(s){
  const langs = s.languages.map(l=>`${esc(l.iso639_3||'?')} · ${esc(l.status)} · ${esc(l.method)} (${l.confidence})`).join(" , ");
  const prov = s.provisional
     ? badge("⚠ provisional (generated grammar)","prov")
     : badge("✓ curated","cur");
  return `<div class="badges">${badge("languages: "+esc(langs))}${badge("tiers: "+esc(s.tiers.join(", ")))}${prov}${badge(s.token_count+" tokens")}</div>`;
}

function renderSeg(seg){
  const L=seg.language, g=seg.grammar;
  const tierCls = seg.tier==="A"?"tierA":(seg.tier==="B"||seg.tier==="C"?"tierC":"");
  const gchip = g ? badge((g.status==="curated"?"✓ ":"⚠ ")+esc(g.id)+" ("+esc(g.status)+")", g.status==="curated"?"cur":"prov")
                  : badge("no grammar (fallback)","prov");
  let rows = seg.tokens.map(t=>`<tr>
      <td>${esc(t.form)}</td>
      <td class="lemma">${esc(t.lemma)}</td>
      <td>${esc(t.pos||"")}</td>
      <td title="${esc(t.features||"")}">${esc(t.feats||t.features||"")}</td>
      <td class="note">${(t.analyses||[]).length>1 ? t.analyses.map(a=>esc(a.lemma+" "+(a.upos||"")+" "+(a.feats||""))).join("<br>") : ""}</td>
      <td class="origin">${esc(t.origin)}${t.confidence?(" · "+t.confidence):""}</td>
    </tr>`).join("");
  const srcs = g && g.sources && g.sources.length ? `<div class="note">source: ${esc(g.sources.join(", "))}</div>`:"";
  // every supported language has a standalone, readable module in lemmatizers/
  const mod = seg.lemmatizer_module;
  const gh = mod && seg.lemmatizer_code_kind!=="generated"
    ? ` · <a target="_blank" rel="noopener" href="https://github.com/DenisBaliuckij/universal-lemmatizer/blob/main/${encodeURI(mod)}">on GitHub</a>` : "";
  const codeLink = `<div class="note">code of this lemmatizer: ${mod ? `<code>${esc(mod)}</code> (${esc(seg.lemmatizer_code_kind)}) · <a href="#" class="showcode" data-path="${esc(mod)}">show code</a>${gh}` : "none"}${seg.lemmatizer_code_note ? " — "+esc(seg.lemmatizer_code_note) : ""}<pre class="code" hidden></pre></div>`;
  const notes = (seg.notes||[]).map(n=>`<div class="err">⚠ ${esc(n)} — the rules are written in another script than this text, so its words cannot match them.</div>`).join("");
  return `<div class="seg">
     <div class="badges">
       ${badge("lang: "+esc(L.iso639_3||'?')+(L.script?(" / "+esc(L.script)):""))}
       <span class="chip">tier: <span class="${tierCls}">${esc(seg.tier)}</span></span>
       ${badge("detect: "+esc(L.method)+" ("+L.confidence+")")}
       ${gchip}
     </div>
     <table><thead><tr><th>form</th><th>lemma</th><th>UPOS</th><th>features (UD)</th><th>all readings</th><th>origin</th></tr></thead>
     <tbody>${rows}</tbody></table>${notes}${srcs}${codeLink}
   </div>`;
}

function requestBody(text){
  const v = $("#lemmatizer").value;
  if (v.startsWith("rule:")) return {text, lemmatizer: v.slice(5)};
  if (v.startsWith("seed:")) return {text, hint: v.slice(5), generate: "neural"};
  return {text, lid:$("#lid").value, generate:$("#generate").value, hint:$("#hint").value};
}

async function run(){
  const text=$("#text").value;
  if(!text.trim()){ $("#out").innerHTML=`<div class="err">Please enter some text.</div>`; return; }
  const btn=$("#go"); btn.disabled=true; btn.textContent="Working…";
  $("#out").innerHTML="";
  try{
    const res=await fetch("api/lemmatize",{
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify(requestBody(text))
    });
    const data=await res.json();
    if(!res.ok){ $("#out").innerHTML=`<div class="err">Error: ${esc(data.detail||res.status)}</div>`; return; }
    const segs=(data.segments||[]).map(renderSeg).join("");
    $("#out").innerHTML=`<div class="panel">${renderSummary(data.summary)}${segs}
      <details><summary>CoNLL-U (for a dependency parser) · <a href="${URL.createObjectURL(new Blob([data.conllu||""],{type:"text/plain"}))}" download="lemmas.conllu">download</a></summary><pre>${esc(data.conllu||"")}</pre></details>
      <details><summary>Raw JSON</summary><pre>${esc(JSON.stringify(data,null,2))}</pre></details></div>`;
  }catch(e){
    $("#out").innerHTML=`<div class="err">Request failed: ${esc(e.message||e)}</div>`;
  }finally{ btn.disabled=false; btn.textContent="Lemmatize"; }
}

examples();
loadLemmatizers();
$("#lemfilter").addEventListener("input", fillLemmatizers);
$("#lemmatizer").addEventListener("change", describeChoice);
$("#go").addEventListener("click", run);
// "show code": fetch the lemmatizer module a result names and show it under the result
$("#out").addEventListener("click", async e=>{
  const a = e.target.closest(".showcode"); if(!a) return;
  e.preventDefault();
  const pre = a.parentElement.querySelector("pre.code");
  if(!pre.hidden){ pre.hidden=true; a.textContent="show code"; return; }
  a.textContent="loading…";
  try{
    const q = new URLSearchParams({path:a.dataset.path, lid:$("#lid").value, generate:$("#generate").value});
    const r = await fetch("api/module?"+q);
    const t = await r.text();
    pre.textContent = r.ok ? t : ("Error: "+t);
    pre.hidden=false; a.textContent="hide code";
  }catch(err){ pre.textContent="Request failed: "+(err.message||err); pre.hidden=false; a.textContent="show code"; }
});
$("#text").addEventListener("keydown", e=>{ if((e.ctrlKey||e.metaKey)&&e.key==="Enter") run(); });
</script>
</body>
</html>
"""
