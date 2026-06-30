
import streamlit as st
import pandas as pd
from pathlib import Path
import re
from datetime import datetime

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

st.set_page_config(page_title="Module 3 Change Checker", page_icon="💊", layout="wide")

if "reset_version" not in st.session_state:
    st.session_state["reset_version"] = 0
RESET_VERSION = st.session_state["reset_version"]

st.markdown("""
<style>
.block-container {padding-top: 1.3rem; padding-bottom: 2rem;}
.main-title {font-size: 2.2rem; font-weight: 850; color: #111827; margin-bottom: .1rem;}
.sub-title {color: #6b7280; font-size: .98rem; margin-bottom: 1.2rem;}
.card {background:#fff;border:1px solid #e5e7eb;border-radius:16px;padding:1rem 1.15rem;box-shadow:0 1px 2px rgba(16,24,40,.05);margin-bottom:.85rem;}
.card-blue {background:linear-gradient(135deg,#eff6ff 0%,#fff 82%);border:1px solid #bfdbfe;}
.card-green {background:linear-gradient(135deg,#ecfdf5 0%,#fff 82%);border:1px solid #a7f3d0;}
.card-yellow {background:linear-gradient(135deg,#fffbeb 0%,#fff 82%);border:1px solid #fde68a;}
.card-red {background:linear-gradient(135deg,#fef2f2 0%,#fff 82%);border:1px solid #fecaca;}
.badge {display:inline-block;padding:.28rem .62rem;border-radius:999px;font-weight:800;font-size:.86rem;margin-right:.35rem;}
.badge-ar {background:#e0f2fe;color:#075985;}
.badge-ir {background:#dcfce7;color:#166534;}
.badge-cmin {background:#fef3c7;color:#92400e;}
.badge-cmaj {background:#fee2e2;color:#991b1b;}
.badge-gray {background:#f3f4f6;color:#374151;}
.step {display:flex;align-items:center;gap:.55rem;font-weight:800;color:#111827;font-size:1.14rem;margin:1.1rem 0 .65rem;}
.step-num {width:30px;height:30px;border-radius:50%;background:#2563eb;color:white;display:inline-flex;align-items:center;justify-content:center;font-size:.92rem;}
.metric-label {color:#6b7280;font-size:.82rem;margin-bottom:.18rem;}
.metric-value {font-size:1.25rem;font-weight:850;color:#111827;}
.small-muted {color:#6b7280;font-size:.88rem;}
.result-title {font-size:1.2rem;font-weight:850;color:#111827;margin-bottom:.45rem;}
ul.compact {margin-top:.2rem;padding-left:1.1rem;}
</style>
""", unsafe_allow_html=True)

def read_any(name):
    csv = DATA / f"{name}.csv"
    if csv.exists():
        return pd.read_csv(csv, dtype=str).fillna("")
    for xlsx in DATA.glob("*.xlsx"):
        try:
            return pd.read_excel(xlsx, sheet_name=name, dtype=str).fillna("")
        except Exception:
            pass
    return pd.DataFrame()

@st.cache_data
def load_data():
    items = read_any("change_items")
    conditions = read_any("conditions")
    if conditions.empty:
        conditions = read_any("condition_master")
    rules = read_any("decision_rules")
    docs = read_any("documents")
    if docs.empty:
        docs = read_any("document_master")
    notes = read_any("notes")
    return items, conditions, rules, docs, notes

def norm(x):
    return re.sub(r"\s+", " ", str(x).lower()).strip()

def expand_refs(x):
    x = str(x).strip()
    if not x or x == "-":
        return []
    refs = []
    for p in [p.strip() for p in re.split(r"[,;/\s]+", x) if p.strip()]:
        if re.fullmatch(r"\d+\-\d+", p):
            a, b = map(int, p.split("-"))
            step = 1 if a <= b else -1
            refs.extend([str(i) for i in range(a, b + step, step)])
        else:
            refs.append(p)
    out, seen = [], set()
    for r in refs:
        if r not in seen:
            out.append(r)
            seen.add(r)
    return out

def risk_rank(t):
    return {"AR":1, "IR":2, "Cmin":3, "Cmaj":4}.get(str(t).strip(), 9)

def badge(t):
    t = str(t).strip()
    cls = {"AR":"badge-ar", "IR":"badge-ir", "Cmin":"badge-cmin", "Cmaj":"badge-cmaj"}.get(t, "badge-gray")
    return f"<span class='badge {cls}'>{t}</span>"

def reset_selected_keys(change_id=None):
    """
    체크박스/입력창 key에 사용되는 reset_version을 증가시켜
    모든 선택 위젯을 새로 생성합니다.
    """
    st.session_state["reset_version"] = st.session_state.get("reset_version", 0) + 1

def colname(df, *names):
    for n in names:
        if n in df.columns:
            return n
    return None

def score_item(query, row):
    q = norm(query)
    fields = ["change_id","guideline_no","ctd_section","product_scope","category","change_title","description","keywords","search_keywords"]
    text = norm(" ".join(str(row.get(c, "")) for c in fields))
    if not q:
        return 0
    s = 0
    if q in text:
        s += 80
    for term in [t for t in re.split(r"[\s,./·()_\-]+", q) if len(t) >= 2]:
        if term in text:
            s += 12
    return s

def required_all(rule, rules_df):
    c = colname(rules_df, "required_all", "required_conditions", "required_condition_numbers", "condition_refs")
    return expand_refs(rule.get(c, "")) if c else []

def required_any(rule, rules_df):
    c = colname(rules_df, "required_any")
    return expand_refs(rule.get(c, "")) if c else []

def match_rule_for_subchange(rules_df, selected_subchange, selected_conditions):
    selected_set = set(map(str, selected_conditions))
    sub_col = colname(rules_df, "subchange_text", "subchange", "change_detail")
    target_rules = rules_df[rules_df[sub_col].astype(str) == str(selected_subchange)].copy() if sub_col else rules_df.copy()

    matches, fallbacks = [], []
    for _, rule in target_rules.iterrows():
        req_all = set(required_all(rule, rules_df))
        req_any = set(required_any(rule, rules_df))

        if not req_all and not req_any:
            fallbacks.append(rule)
            continue

        all_ok = req_all.issubset(selected_set) if req_all else True
        any_ok = bool(req_any.intersection(selected_set)) if req_any else True

        if all_ok and any_ok:
            specificity = len(req_all) + (1 if req_any else 0)
            matches.append((specificity, risk_rank(rule.get("report_type", "")), rule))

    if matches:
        return sorted(matches, key=lambda x: (-x[0], x[1]))[0][2], "matched", target_rules
    if fallbacks:
        return sorted(fallbacks, key=lambda r: risk_rank(r.get("report_type", "")))[-1], "fallback", target_rules
    return None, "none", target_rules

items, conditions, rules, docs, notes = load_data()

st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:1.1rem;">
  <div>
    <div class='main-title'>💊 Module 3 Change Checker</div>
    <div class='sub-title'>CMC Post-Approval Change Assessment System</div>
  </div>
  <div style="text-align:right;">
    <span class='badge badge-gray'>Version 1.0</span>
    <span class='badge badge-ir'>MFDS Guideline</span>
    <span class='badge badge-ar'>Module 3 · CMC</span>
  </div>
</div>
""", unsafe_allow_html=True)

if items.empty or rules.empty or conditions.empty:
    st.error("DB를 읽지 못했습니다. data 폴더의 DB 파일을 확인하세요.")
    st.stop()

with st.sidebar:
    st.markdown("### 💊 Module 3 Change Checker")
    st.caption("CMC Post-Approval Change Assessment System")
    st.markdown("**Version 1.0** · MFDS Guideline · Module 3")
    st.divider()
    st.markdown("### 📌 사용 흐름")
    st.markdown("1. 변경사항 검색\n2. 변경항목 선택\n3. 세부변경항목 표 확인/체크\n4. 충족조건 체크\n5. 판정 결과 확인")
    st.divider()
    st.markdown(badge("AR") + badge("IR") + badge("Cmin") + badge("Cmaj"), unsafe_allow_html=True)

st.markdown("<div class='step'><span class='step-num'>1</span>변경사항 검색</div>", unsafe_allow_html=True)
query = st.text_input("변경사항을 입력하세요", placeholder="예: 비무균제제 제조 규모 변경, 10배수 초과, 제조규모 변경", label_visibility="collapsed")

if not query:
    st.info("검색어를 입력하세요.")
    st.stop()

cand = items.copy()
cand["score"] = cand.apply(lambda r: score_item(query, r), axis=1)
cand = cand.sort_values("score", ascending=False).head(10)

st.markdown("<div class='step'><span class='step-num'>2</span>변경항목 선택</div>", unsafe_allow_html=True)
labels = [f"{r.get('change_id','')} | {r.get('guideline_no','')} | {r.get('ctd_section','')} | {r.get('change_title','')}" for _, r in cand.iterrows()]
selected_label = st.selectbox("후보 중 해당 변경항목을 선택하세요", labels)
change_id = selected_label.split("|")[0].strip()
item = items[items["change_id"].astype(str) == change_id].iloc[0]

st.markdown(f"""
<div class='card card-blue'>
  <div class='result-title'>{item.get('change_title','')}</div>
  <div class='small-muted'>변경항목 ID · {item.get('change_id','')} / CTD · {item.get('ctd_section','')} / 근거 · {item.get('source_page','')}</div>
</div>
""", unsafe_allow_html=True)


# Reset button
reset_col1, reset_col2 = st.columns([1, 5])
with reset_col1:
    if st.button("🔄 선택 초기화", use_container_width=True):
        reset_selected_keys(change_id)
        st.rerun()
with reset_col2:
    st.caption("세부변경항목 체크, 충족조건 체크, 조건번호 직접입력을 모두 초기화합니다.")

# Get rules for item
if "change_id" in rules.columns:
    rules_for_change = rules[rules["change_id"].astype(str) == str(change_id)].copy()
else:
    rule_change_col = colname(rules, "item_id")
    rules_for_change = rules[rules[rule_change_col].astype(str).str.startswith(str(change_id))].copy()

if rules_for_change.empty:
    st.error("이 변경항목에 연결된 판정규칙이 없습니다.")
    st.stop()

# 3. Subchange table (NO STOP here)
st.markdown("<div class='step'><span class='step-num'>3</span>세부변경항목 표</div>", unsafe_allow_html=True)
st.caption("세부변경항목은 표에서 확인할 수 있습니다. 먼저 체크하지 않아도 아래 충족조건은 항상 표시됩니다.")

sub_col = colname(rules_for_change, "subchange_text", "subchange", "change_detail")
if sub_col is None:
    st.error("판정규칙 DB에 세부변경항목 컬럼(subchange_text)이 없습니다.")
    st.stop()

sub_rows = []
for sub, g in rules_for_change.groupby(sub_col, sort=False):
    report_types = ", ".join(sorted(g["report_type"].astype(str).unique(), key=risk_rank)) if "report_type" in g.columns else ""
    cond_sets = []
    doc_sets = []
    for _, rr in g.iterrows():
        cond_sets.append(rr.get("required_all", rr.get("required_conditions", rr.get("condition_refs", ""))))
        doc_sets.append(rr.get("required_documents", rr.get("document_refs", "")))
    sub_rows.append({
        "subchange_text": sub,
        "report_types": report_types,
        "condition_sets": " / ".join([x for x in cond_sets if str(x).strip()]),
        "document_sets": " / ".join([x for x in doc_sets if str(x).strip()])
    })
sub_df = pd.DataFrame(sub_rows)

selected_subchanges = []
for i, row in sub_df.iterrows():
    cols = st.columns([0.45, 2.4, 1.0, 1.2, 1.2])
    with cols[0]:
        checked = st.checkbox("선택", key=f"sub_{RESET_VERSION}_{change_id}_{i}", label_visibility="collapsed")
    with cols[1]:
        st.write(row["subchange_text"])
    with cols[2]:
        st.markdown(" ".join([badge(x.strip()) for x in row["report_types"].split(",") if x.strip()]), unsafe_allow_html=True)
    with cols[3]:
        st.write(row["condition_sets"])
    with cols[4]:
        st.write(row["document_sets"])
    if checked:
        selected_subchanges.append(row["subchange_text"])

# 4. Conditions ALWAYS visible
st.markdown("<div class='step'><span class='step-num'>4</span>충족조건 체크리스트</div>", unsafe_allow_html=True)
st.caption("세부변경항목 선택 여부와 관계없이 충족조건을 먼저 확인하고 체크할 수 있습니다.")

change_col = colname(conditions, "change_id", "group_id")
cond_no_col = colname(conditions, "condition_no")
cond_text_col = colname(conditions, "condition_text", "충족조건")

if change_col is None or cond_no_col is None or cond_text_col is None:
    st.error("조건 DB 컬럼명이 맞지 않습니다.")
    st.stop()

conds = conditions[conditions[change_col].astype(str) == str(change_id)].copy()
if conds.empty:
    st.warning("이 변경항목에 등록된 충족조건이 없습니다.")
    st.stop()

conds["_sort"] = conds[cond_no_col].apply(lambda x: int(x) if str(x).isdigit() else 999)
conds = conds.sort_values("_sort")

selected_conditions = []
for _, r in conds.iterrows():
    no = str(r[cond_no_col])
    txt = str(r[cond_text_col])
    if st.checkbox(f"조건 {no}. {txt}", key=f"cond_{RESET_VERSION}_{change_id}_{no}"):
        selected_conditions.append(no)

manual = st.text_input("조건번호 직접 입력", placeholder="예: 1,2,3", key=f"manual_conditions_{RESET_VERSION}_{change_id}")
for n in expand_refs(manual):
    if n not in selected_conditions:
        selected_conditions.append(n)

selected_conditions = sorted(set(selected_conditions), key=lambda x: int(x) if str(x).isdigit() else 999)
st.markdown(f"<div class='card card-yellow'><b>선택한 조건번호</b><br><span style='font-size:1.2rem;font-weight:800;'>{', '.join(selected_conditions) if selected_conditions else '없음'}</span></div>", unsafe_allow_html=True)

# Do not judge until both selected
if len(selected_subchanges) == 0:
    st.info("충족조건은 먼저 확인/체크할 수 있습니다. 판정 결과를 보려면 위 표에서 세부변경항목을 하나 체크하세요.")
    st.stop()

if len(selected_subchanges) > 1:
    st.warning("판정은 세부변경항목 1개 기준입니다. 하나만 체크해 주세요.")
    st.stop()

if not selected_conditions:
    st.info("세부변경항목은 선택되었습니다. 충족조건을 체크하면 판정 결과가 표시됩니다.")
    st.stop()

selected_subchange = selected_subchanges[0]

selected_rule, match_status, target_rules = match_rule_for_subchange(rules_for_change, selected_subchange, selected_conditions)

st.markdown("<div class='step'><span class='step-num'>5</span>판정 결과</div>", unsafe_allow_html=True)

if selected_rule is None:
    st.error("선택한 세부변경항목과 충족조건 조합에 맞는 판정규칙이 없습니다.")
    st.stop()

report_type = selected_rule.get("report_type", "")
doc_col = colname(rules_for_change, "required_documents", "required_document_numbers", "document_refs")
doc_refs_raw = selected_rule.get(doc_col, "") if doc_col else ""
doc_refs = expand_refs(doc_refs_raw)

doc_change_col = colname(docs, "change_id", "group_id")
doc_no_col = colname(docs, "document_no")
doc_text_col = colname(docs, "document_text", "필요서류")
needed_docs = docs.copy()
if doc_change_col:
    needed_docs = needed_docs[needed_docs[doc_change_col].astype(str) == str(change_id)]
if doc_no_col:
    needed_docs = needed_docs[needed_docs[doc_no_col].astype(str).isin(doc_refs)]

note_id = selected_rule.get("note_id", "")
note_text = ""
if "note_id" in notes.columns and note_id:
    note_match = notes[notes["note_id"].astype(str) == str(note_id)]
    if len(note_match):
        note_text = note_match.iloc[0].get("note_text", "")

card_class = {"AR":"card-blue", "IR":"card-green", "Cmin":"card-yellow", "Cmaj":"card-red"}.get(report_type, "card")
st.markdown(f"""
<div class='card {card_class}'>
  <div class='result-title'>최종 보고유형</div>
  {badge(report_type)}
  <div class='small-muted' style='margin-top:.5rem;'>세부변경항목: {selected_subchange}<br>필요서류: {doc_refs_raw}</div>
</div>
""", unsafe_allow_html=True)

colA, colB = st.columns(2)
with colA:
    st.markdown("<div class='card'><div class='result-title'>🧩 세부변경항목</div>", unsafe_allow_html=True)
    st.write(f"- {selected_subchange}")
    st.markdown("</div>", unsafe_allow_html=True)
with colB:
    st.markdown("<div class='card'><div class='result-title'>📄 필요서류</div>", unsafe_allow_html=True)
    if not needed_docs.empty and doc_no_col and doc_text_col:
        st.markdown("<ul class='compact'>" + "".join([f"<li><b>{r[doc_no_col]}</b>. {r[doc_text_col]}</li>" for _, r in needed_docs.iterrows()]) + "</ul>", unsafe_allow_html=True)
    else:
        st.write("연결된 필요서류가 없습니다.")
    st.markdown("</div>", unsafe_allow_html=True)

conclusion = f"선택한 세부변경항목은 '{selected_subchange}'입니다. 선택한 충족조건 번호는 {', '.join(selected_conditions)}이며, 해당 조합은 보고유형 {report_type}에 해당합니다. 필요서류는 {doc_refs_raw}번입니다. {note_text}"

st.markdown("<div class='step'><span class='step-num'>6</span>결론</div>", unsafe_allow_html=True)
st.markdown(f"<div class='card card-green'>{conclusion}</div>", unsafe_allow_html=True)

report_text = "\n".join([
    "Module 3 Change Checker 판정 결과",
    "="*40,
    f"판정일시: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"변경항목: {item.get('change_title','')}",
    f"세부변경항목: {selected_subchange}",
    f"선택 조건: {', '.join(selected_conditions)}",
    f"보고유형: {report_type}",
    f"필요서류 번호: {doc_refs_raw}",
    "",
    "[결론]",
    conclusion,
])

st.download_button("📥 판정 결과 다운로드", data=report_text, file_name=f"decision_{change_id}_{report_type}.txt", mime="text/plain")
