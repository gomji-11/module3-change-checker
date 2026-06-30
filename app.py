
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
.block-container {padding-top: 3.2rem; padding-bottom: 2rem;}
.main-title {font-size: 1.85rem; font-weight: 850; color: #111827; margin-bottom: .35rem; line-height: 1.45; padding-top: .35rem; overflow: visible;}
.sub-title {color: #6b7280; font-size: .98rem; margin-bottom: 1.3rem; line-height: 1.55;}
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

.subchange-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    overflow: hidden;
    background: white;
    margin-bottom: 1rem;
}
.subchange-table-header {
    display: grid;
    grid-template-columns: 70px minmax(360px, 2.2fr) 140px 170px 170px;
    gap: 0;
    background: #f8fafc;
    border: 1px solid #e5e7eb;
    border-radius: 14px 14px 0 0;
    font-weight: 850;
    color: #111827;
}
.subchange-table-header div {
    padding: .85rem .75rem;
    border-right: 1px solid #e5e7eb;
}
.subchange-table-header div:last-child {
    border-right: none;
}
.subchange-row {
    display: grid;
    grid-template-columns: 70px minmax(360px, 2.2fr) 140px 170px 170px;
    gap: 0;
    align-items: center;
    border-left: 1px solid #e5e7eb;
    border-right: 1px solid #e5e7eb;
    border-bottom: 1px solid #e5e7eb;
    background: #ffffff;
}
.subchange-row:hover {
    background: #f9fafb;
}
.subchange-row div {
    padding: .75rem .75rem;
    border-right: 1px solid #e5e7eb;
    min-height: 44px;
}
.subchange-row div:last-child {
    border-right: none;
}
.subchange-row-last {
    border-radius: 0 0 14px 14px;
}
.col-help {
    display:block;
    color:#6b7280;
    font-size:.78rem;
    font-weight:500;
    margin-top:.15rem;
}
.center-cell {
    display:flex;
    align-items:center;
    justify-content:center;
}


.inline-note {
    margin-top: .35rem;
    padding: .45rem .65rem;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 10px;
    color: #1d4ed8;
    font-size: .86rem;
    line-height: 1.55;
}
.inline-note-label {
    display:inline-block;
    font-weight:800;
    margin-right:.35rem;
    color:#1e40af;
}
.doc-row-note {
    margin-top:.35rem;
    padding:.35rem .55rem;
    background:#f8fafc;
    border:1px solid #dbeafe;
    border-radius:8px;
    color:#1d4ed8;
    font-size:.84rem;
}


.footnote-box {margin:.75rem 0 1rem 0;padding:.75rem .9rem;background:#fffbeb;border:1px solid #fde68a;border-radius:12px;color:#374151;font-size:.9rem;line-height:1.6;}
.footnote-title {font-weight:850;color:#92400e;margin-bottom:.35rem;}
.footnote-line {margin:.18rem 0;}

.m3-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    overflow: hidden;
    background: white;
    margin: .75rem 0 1rem 0;
    table-layout: fixed;
}
.m3-table th {
    background: #f8fafc;
    color: #111827;
    font-weight: 850;
    padding: .8rem .7rem;
    border-right: 1px solid #e5e7eb;
    border-bottom: 1px solid #e5e7eb;
    text-align: center;
    vertical-align: middle;
}
.m3-table th:last-child {
    border-right: none;
}
.m3-table td {
    padding: .7rem .7rem;
    border-right: 1px solid #e5e7eb;
    border-bottom: 1px solid #e5e7eb;
    vertical-align: middle;
    text-align: center;
}
.m3-table td:last-child {
    border-right: none;
}
.m3-table tr:last-child td {
    border-bottom: none;
}
.m3-table .left {
    text-align: left;
}
.m3-table .select-col { width: 70px; }
.m3-table .subchange-col { width: 46%; }
.m3-table .report-col { width: 130px; }
.m3-table .condition-col { width: 160px; }
.m3-table .document-col { width: 160px; }
.th-help {
    display: block;
    margin-top: .18rem;
    color: #6b7280;
    font-weight: 500;
    font-size: .78rem;
}

</style>
""", unsafe_allow_html=True)

def read_any(name):
    csv = DATA / f"{name}.csv"
    if csv.exists():
        return pd.read_csv(csv, dtype=str).fillna("")
    root_csv = BASE / f"{name}.csv"
    if root_csv.exists():
        return pd.read_csv(root_csv, dtype=str).fillna("")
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

def badge_with_marker(t, marker_html=""):
    t = str(t).strip()
    cls = {"AR":"badge-ar", "IR":"badge-ir", "Cmin":"badge-cmin", "Cmaj":"badge-cmaj"}.get(t, "badge-gray")
    marker_text = re.sub(r"<[^>]+>", "", str(marker_html)).strip()
    label = f"{t} {marker_text}".strip()
    return f"<span class='badge {cls}'>{label}</span>"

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

def split_note_ids(cell):
    ids = []
    for nid in re.split(r"[,;/\s]+", str(cell)):
        nid = nid.strip()
        if nid and nid not in ids:
            ids.append(nid)
    return ids

def get_note_text(notes_df, note_id):
    if notes_df is None or notes_df.empty or not str(note_id).strip():
        return ""
    if "note_id" not in notes_df.columns:
        return ""
    m = notes_df[notes_df["note_id"].astype(str) == str(note_id)]
    if m.empty:
        return ""
    row = m.iloc[0]
    for c in ["note_text", "note", "description", "설명", "주석"]:
        if c in m.columns and str(row.get(c, "")).strip():
            return str(row.get(c, "")).strip()
    return ""



def get_note_marker(notes_df, note_id):
    if notes_df is None or notes_df.empty or not str(note_id).strip():
        return ""
    if "note_id" not in notes_df.columns:
        return ""
    m = notes_df[notes_df["note_id"].astype(str) == str(note_id)]
    if m.empty:
        return ""
    if "note_marker" in m.columns and str(m.iloc[0].get("note_marker", "")).strip():
        return str(m.iloc[0].get("note_marker", "")).strip()
    txt = get_note_text(notes_df, note_id)
    m2 = re.match(r"^((?:주\s*)?\d+\))", str(txt).strip())
    return m2.group(1) if m2 else ""


def format_note_marker_text(notes_df, note_ids, scope):
    scoped = filter_note_ids_by_scope(notes_df, note_ids, scope)
    markers = []
    for nid in scoped:
        mk = get_note_marker(notes_df, nid)
        if mk and mk not in markers:
            markers.append(mk)
    return " ".join(markers)

def format_note_markers(notes_df, note_ids, scope):
    scoped = filter_note_ids_by_scope(notes_df, note_ids, scope)
    markers = []
    for nid in scoped:
        mk = get_note_marker(notes_df, nid)
        if mk and mk not in markers:
            markers.append(mk)
    return "".join([f"<sup style='font-size:.72rem;margin-left:.15rem;color:#92400e;'>{m}</sup>" for m in markers])

def get_note_scope(notes_df, note_id):
    if notes_df is None or notes_df.empty or not str(note_id).strip():
        return ""
    if "note_id" not in notes_df.columns or "note_scope" not in notes_df.columns:
        return ""
    m = notes_df[notes_df["note_id"].astype(str) == str(note_id)]
    if m.empty:
        return ""
    return str(m.iloc[0].get("note_scope", "")).strip().lower()

def filter_note_ids_by_scope(notes_df, note_ids, scope):
    result = []
    for nid in note_ids:
        ns = get_note_scope(notes_df, nid)
        # scope가 비어 있으면 호출 위치의 성격을 따름. scope가 있으면 정확히 일치할 때만 표시.
        if (not ns or ns == scope) and nid not in result:
            result.append(nid)
    return result

def collect_note_texts(notes_df, note_ids):
    out = []
    for nid in note_ids:
        txt = get_note_text(notes_df, nid)
        if txt and txt not in out:
            out.append(txt)
    return out

def format_footnotes(note_texts):
    clean = []
    for t in note_texts:
        t = str(t).strip()
        if t and t not in clean:
            clean.append(t)
    if not clean:
        return ""
    lines = []
    for i, txt in enumerate(clean, 1):
        line = txt if re.match(r"^(주\s*)?\d+\)", txt) else f"{i}) {txt}"
        lines.append(f"<div class='footnote-line'>{line}</div>")
    return "<div class='footnote-box'><div class='footnote-title'>※ 주)</div>" + "".join(lines) + "</div>"

def render_footnotes(note_texts):
    html = format_footnotes(note_texts)
    if html:
        st.markdown(html, unsafe_allow_html=True)

def get_rule_note_ids_for_subchange(rules_df, subchange_text):
    sub_col = colname(rules_df, "subchange_text", "subchange", "change_detail")
    if rules_df is None or rules_df.empty or "note_id" not in rules_df.columns:
        return []
    rows = rules_df[rules_df[sub_col].astype(str) == str(subchange_text)] if sub_col else rules_df
    out = []
    for cell in rows["note_id"].astype(str).tolist():
        for nid in split_note_ids(cell):
            if nid not in out:
                out.append(nid)
    return out

def get_condition_note_ids(cond_row):
    out = []
    for c in ["note_id", "notes", "주석ID"]:
        if c in cond_row.index:
            out += split_note_ids(cond_row.get(c, ""))
    return out

def get_doc_note_ids(doc_row):
    out = []
    for c in ["note_id", "notes", "주석ID"]:
        if c in doc_row.index:
            out += split_note_ids(doc_row.get(c, ""))
    return out

def rename_rule_columns_for_display(df):
    rename_map = {
        "subchange_text": "세부변경항목 이름",
        "subchange": "세부변경항목 이름",
        "change_detail": "세부변경항목 이름",
        "report_type": "보고유형",
        "required_all": "충족조건 번호 조합",
        "required_any": "선택조건 번호",
        "required_conditions": "충족조건 번호 조합",
        "condition_refs": "충족조건 번호 조합",
        "required_documents": "필요서류 번호",
        "document_refs": "필요서류 번호",
        "note_id": "주석 ID",
        "rule_id": "판정규칙 ID",
    }
    return df.rename(columns={k:v for k,v in rename_map.items() if k in df.columns})

def get_note_text(notes_df, note_id):
    if notes_df is None or notes_df.empty or not str(note_id).strip():
        return ""
    if "note_id" not in notes_df.columns:
        return ""
    note_match = notes_df[notes_df["note_id"].astype(str) == str(note_id)]
    if note_match.empty:
        return ""
    row = note_match.iloc[0]
    for c in ["note_text", "note", "description", "설명", "주석"]:
        if c in note_match.columns and str(row.get(c, "")).strip():
            return str(row.get(c, "")).strip()
    return " / ".join([str(v) for v in row.tolist() if str(v).strip()])


def note_html(note_text, label="주석"):
    if not str(note_text).strip():
        return ""
    return f"<div class='inline-note'><span class='inline-note-label'>📌 {label}</span>{note_text}</div>"

def split_note_ids(cell):
    ids = []
    for nid in re.split(r"[,;/\s]+", str(cell)):
        nid = nid.strip()
        if nid and nid not in ids:
            ids.append(nid)
    return ids

def collect_note_texts(notes_df, note_ids):
    texts = []
    for nid in note_ids:
        txt = get_note_text(notes_df, nid)
        if txt and txt not in texts:
            texts.append(txt)
    return texts

def get_doc_note_ids(doc_row):
    out = []
    for c in ["note_id", "notes", "주석ID"]:
        if c in doc_row.index:
            out.extend(split_note_ids(doc_row.get(c, "")))
    return out

def get_condition_note_ids(cond_row):
    out = []
    for c in ["note_id", "notes", "주석ID"]:
        if c in cond_row.index:
            out.extend(split_note_ids(cond_row.get(c, "")))
    return out

def get_rule_note_ids_for_subchange(rules_df, subchange_text):
    sub_col = colname(rules_df, "subchange_text", "subchange", "change_detail")
    if rules_df is None or rules_df.empty or "note_id" not in rules_df.columns:
        return []
    rows = rules_df[rules_df[sub_col].astype(str) == str(subchange_text)] if sub_col else rules_df
    out = []
    for cell in rows["note_id"].astype(str).tolist():
        for nid in split_note_ids(cell):
            if nid not in out:
                out.append(nid)
    return out

def render_note_box(note_text, title="주석/설명"):
    if str(note_text).strip():
        st.markdown(
            f"""
            <div class='card card-blue'>
              <div class='result-title'>📝 {title}</div>
              <div style='white-space:pre-wrap; line-height:1.65;'>{note_text}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

def get_related_note_ids(rules_df):
    if rules_df is None or rules_df.empty or "note_id" not in rules_df.columns:
        return []
    ids = []
    for cell in rules_df["note_id"].astype(str).tolist():
        for nid in re.split(r"[,;/\s]+", cell):
            nid = nid.strip()
            if nid and nid not in ids:
                ids.append(nid)
    return ids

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
<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:1.7rem;">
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
st.markdown("<div class='step'><span class='step-num'>3</span>세부변경항목 선택 표</div>", unsafe_allow_html=True)
st.caption("아래 표는 선택한 변경항목에 포함되는 세부변경항목 목록입니다. 각 행의 조건조합은 해당 세부변경항목이 어떤 충족조건 조합일 때 어떤 보고유형이 되는지를 의미합니다.")
st.caption("해당 변경항목에서 나올 수 있는 세부변경항목을 선택하세요.")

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


# 세부변경항목 표: 명확한 컬럼명 포함
selected_subchanges = []

# 정렬이 깨지지 않도록 헤더와 행을 같은 HTML table 구조로 표시합니다.
st.markdown("""
<table class="m3-table">
  <colgroup>
    <col class="select-col">
    <col class="subchange-col">
    <col class="report-col">
    <col class="condition-col">
    <col class="document-col">
  </colgroup>
  <thead>
    <tr>
      <th>선택<span class="th-help">1개 선택</span></th>
      <th>세부변경항목 이름<span class="th-help">실제 변경 내용</span></th>
      <th>보고유형<span class="th-help">가능 유형</span></th>
      <th>충족조건 번호<span class="th-help">필요 조건 조합</span></th>
      <th>필요서류 번호<span class="th-help">요구 자료</span></th>
    </tr>
  </thead>
</table>
""", unsafe_allow_html=True)

for i, row in sub_df.iterrows():
    cols = st.columns([0.55, 4.6, 1.3, 1.6, 1.6], gap="small")
    with cols[0]:
        checked = st.checkbox(
            "선택",
            key=f"sub_{RESET_VERSION}_{change_id}_{i}",
            label_visibility="collapsed"
        )
    with cols[1]:
        st.markdown(f"<div style='padding:.42rem 0;text-align:left;'>{row['subchange_text']}</div>", unsafe_allow_html=True)
    with cols[2]:
        st.markdown(
            "<div style='padding:.32rem 0;text-align:center;'>" +
            " ".join([
                badge_with_marker(
                    x.strip(),
                    format_note_marker_text(
                        notes,
                        get_rule_note_ids_for_subchange(rules_for_change, row["subchange_text"]),
                        "report_type"
                    )
                )
                for x in row["report_types"].split(",") if x.strip()
            ]) +
            "</div>",
            unsafe_allow_html=True
        )
    with cols[3]:
        st.markdown(f"<div style='padding:.42rem 0;text-align:center;'>{row['condition_sets']}</div>", unsafe_allow_html=True)
    with cols[4]:
        st.markdown(f"<div style='padding:.42rem 0;text-align:center;'>{row['document_sets']}</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1px;background:#e5e7eb;margin:.1rem 0 .2rem 0;'></div>", unsafe_allow_html=True)

    if checked:
        selected_subchanges.append(row["subchange_text"])

# 세부변경항목 관련 주석은 세부변경항목 표 아래에 한 번만 표시
_sub_note_ids_all = []
_for_subs = selected_subchanges if selected_subchanges else sub_df["subchange_text"].tolist()
for _sub in _for_subs:
    for _nid in get_rule_note_ids_for_subchange(rules_for_change, _sub):
        if _nid not in _sub_note_ids_all:
            _sub_note_ids_all.append(_nid)
_sub_note_ids_all = filter_note_ids_by_scope(notes, _sub_note_ids_all, "subchange")
_sub_note_texts_all = collect_note_texts(notes, _sub_note_ids_all)
render_footnotes(_sub_note_texts_all)

# 보고유형에 붙은 주석은 세부변경항목 표 아래에 한 번만 표시
_report_note_ids_all = []
_for_report_subs = selected_subchanges if selected_subchanges else sub_df["subchange_text"].tolist()
for _sub in _for_report_subs:
    for _nid in get_rule_note_ids_for_subchange(rules_for_change, _sub):
        if _nid not in _report_note_ids_all:
            _report_note_ids_all.append(_nid)
_report_note_ids_all = filter_note_ids_by_scope(notes, _report_note_ids_all, "report_type")
_report_note_texts_all = collect_note_texts(notes, _report_note_ids_all)
# subchange 주석과 동일한 내용은 보고유형 주석에서 중복 제거
_report_note_texts_all = [t for t in _report_note_texts_all if t not in globals().get("_sub_note_texts_all", [])]
render_footnotes(_report_note_texts_all)

# 4. Conditions ALWAYS visible
st.markdown("<div class='step'><span class='step-num'>4</span>충족조건 체크리스트</div>", unsafe_allow_html=True)
st.caption("아래 조건은 선택한 변경항목에 적용되는 충족조건입니다. 실제 변경사항에 해당하고 만족하는 조건을 체크하세요.")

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
st.markdown(f"<div class='card card-yellow'><b>선택한 충족조건 번호</b><br><span style='font-size:1.2rem;font-weight:800;'>{', '.join(selected_conditions) if selected_conditions else '없음'}</span></div>", unsafe_allow_html=True)

# 충족조건 관련 주석은 충족조건 체크리스트 아래에 한 번만 표시
_condition_note_ids_all = []
for _, _cr in conds.iterrows():
    for _nid in get_condition_note_ids(_cr):
        if _nid not in _condition_note_ids_all:
            _condition_note_ids_all.append(_nid)
if str(change_id).upper() == "P011" and "P011_NOTE_1" not in _condition_note_ids_all:
    _condition_note_ids_all.append("P011_NOTE_1")
_condition_note_ids_all = filter_note_ids_by_scope(notes, _condition_note_ids_all, "condition")
render_footnotes(collect_note_texts(notes, _condition_note_ids_all))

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
report_type_marker_html = ""
if "note_id" in selected_rule.index:
    report_type_marker_html = format_note_markers(notes, split_note_ids(selected_rule.get("note_id", "")), "report_type")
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
  {badge_with_marker(report_type, format_note_marker_text(notes, split_note_ids(selected_rule.get('note_id', '')), 'report_type'))}
  <div class='small-muted' style='margin-top:.5rem;'>세부변경항목: {selected_subchange}<br>필요서류 번호: {doc_refs_raw}</div>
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
        _doc_note_ids_all = []
        for _, _dr in needed_docs.iterrows():
            for _nid in get_doc_note_ids(_dr):
                if _nid not in _doc_note_ids_all:
                    _doc_note_ids_all.append(_nid)
        render_footnotes(collect_note_texts(notes, _doc_note_ids_all))
    else:
        st.write("연결된 필요서류가 없습니다.")
    st.markdown("</div>", unsafe_allow_html=True)

conclusion = f"선택한 세부변경항목은 '{selected_subchange}'입니다. 선택한 충족조건 번호는 {', '.join(selected_conditions)}이며, 해당 조합은 보고유형 {report_type}에 해당합니다. 필요서류 번호는 {doc_refs_raw}번입니다. {note_text}"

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
