# -*- coding: utf-8 -*-
"""
«Python + Ұлттық мұра» - авторлық веб-тренажер
Іске қосу:  streamlit run app.py
"""

import os
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

import storage
import tasks as T
from lessons import LESSONS

# ================= БАПТАУЛАР (мұғалім өзгерте алады) =================
APP_TITLE = "Python + Ұлттық мұра"
CLASSES = ["9 «А»", "9 «Г»"]          # сыныптар тізімі
TEACHER_PASSWORD = "ustaz2027"        # компьютерде іске қосқандағы құпиясөз
RESULTS_FILE = "results.csv"
DIAG_FILE = "diagnostics.csv"
KZ_TIME = timezone(timedelta(hours=5))  # Қазақстан уақыты (UTC+5)
# =====================================================================

RESULTS_COLS = ["uaqyt", "oqushy", "synyp", "tapsyrma", "dengei", "durys", "talpynys"]
DIAG_COLS = (["uaqyt", "oqushy", "synyp", "kezen", "upai", "max"]
             + [f"s{i+1}" for i in range(len(T.SURVEY_QUESTIONS))])

# Бұлтта (Streamlit Cloud) құпиясөз Secrets бөлімінен алынады
try:
    TEACHER_PASSWORD = st.secrets["TEACHER_PASSWORD"]
except Exception:
    pass

# ---------------- Деректер (storage.py арқылы) ----------------
def append_row(name, cols, row):
    storage.append_row(name, cols, row)


def load(name, cols):
    return storage.load(name, cols)


def now():
    return datetime.now(KZ_TIME).strftime("%Y-%m-%d %H:%M")


def solved_ids(name, klass):
    df = load(RESULTS_FILE, RESULTS_COLS)
    if df.empty:
        return set()
    m = (df["oqushy"] == name) & (df["synyp"] == klass) & (df["durys"] == 1)
    return set(df.loc[m, "tapsyrma"])


def unlocked_level(solved):
    """Алдыңғы деңгейдің барлық тапсырмасы орындалса, келесі деңгей ашылады."""
    level = 1
    for lv in sorted(T.LEVELS):
        ids = {t["id"] for t in T.TASKS if t["level"] == lv}
        if ids <= solved:
            level = lv + 1
        else:
            break
    return min(level, max(T.LEVELS))


BADGES = {
    1: ("🥉", "Шәкірт"),
    2: ("🥈", "Шебер"),
    3: ("🥇", "Білгір"),
    4: ("🏆", "Тоғызқұмалақ шебері"),
}


# ---------------- Дизайн ----------------
st.set_page_config(page_title=APP_TITLE, page_icon="🇰🇿", layout="wide")

st.markdown(
    """
<style>
:root { --kok:#00AFCA; --altyn:#FEC50C; --qoyu:#0B3C5D; }
.stApp { background: linear-gradient(180deg,#f4fbfd 0%,#ffffff 60%); }
.banner {
  background: linear-gradient(120deg,var(--qoyu) 0%,var(--kok) 70%);
  border-radius: 18px; padding: 22px 28px; color:white; margin-bottom: 18px;
  border-bottom: 6px solid var(--altyn); box-shadow: 0 6px 18px rgba(0,0,0,.12);
}
.banner h1 { color:white; margin:0; font-size: 2.1rem; }
.banner p { margin:6px 0 0 0; opacity:.92; font-size:1.05rem; }
.oyu { color: var(--altyn); letter-spacing: 6px; font-size: 1.1rem; }
.card {
  background:white; border-radius:16px; padding:18px 20px; margin-bottom:12px;
  border-left: 6px solid var(--kok); box-shadow: 0 3px 12px rgba(0,0,0,.07);
}
.card.altyn { border-left-color: var(--altyn); }
.fact {
  background: #fff8e1; border:2px dashed var(--altyn); border-radius:14px;
  padding:14px 18px; font-size:1.05rem;
}
.badge {
  display:inline-block; background:white; border-radius:14px; padding:10px 16px;
  margin:4px; box-shadow:0 2px 8px rgba(0,0,0,.08); font-weight:600;
}
.badge.off { opacity:.35; filter: grayscale(1); }
/* --- Оқуға ыңғайлы қаріп: қара түс, үлкенірек өлшем --- */
html, body, .stApp { font-family: "Segoe UI", Arial, sans-serif; }
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMain"] td, [data-testid="stMain"] th,
section.main p, section.main li, section.main label, section.main td, section.main th {
  color: #111111 !important; font-size: 18px !important; line-height: 1.6;
}
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4,
section.main h1, section.main h2, section.main h3, section.main h4 { color: #0B3C5D !important; }
.banner h1, .banner p, .banner div { color: white !important; }
.banner p { font-size: 19px !important; }
.oyu { color: var(--altyn) !important; }
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label { font-size: 17px !important; }
textarea { font-family: "Consolas","Courier New",monospace !important; font-size: 16px !important; }
div.stButton > button { border-radius: 12px; font-weight: 600; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#0B3C5D,#0d5c7a); }
section[data-testid="stSidebar"] * { color: white; }
section[data-testid="stSidebar"] input { color: black !important; }
section[data-testid="stSidebar"] div[data-baseweb="select"] * { color: black !important; }
</style>
""",
    unsafe_allow_html=True,
)


def banner(title, subtitle):
    st.markdown(
        f"""<div class="banner"><div class="oyu">◆ ❖ ◆ ❖ ◆ ❖ ◆</div>
        <h1>{title}</h1><p>{subtitle}</p></div>""",
        unsafe_allow_html=True,
    )


# ---------------- Бүйір панель: кіру ----------------
with st.sidebar:
    st.markdown("## 🇰🇿 " + APP_TITLE)
    st.markdown("---")
    raw_name = st.text_input("👤 Тегің және атың", key="name",
                             placeholder="Мысалы: Серікова Айгерім")
    # Бос орындарды тазалап, әр сөзді бас әріппен жазамыз:
    # «  серікова   айгерім » -> «Серікова Айгерім» - бір оқушы екі рет шықпайды
    name = " ".join(w[:1].upper() + w[1:].lower() for w in raw_name.split())
    st.caption("Әр кірген сайын тегің мен атыңды дәл осылай жаз.")
    klass = st.selectbox("🏫 Сыныбың", CLASSES, key="klass")
    st.markdown("---")
    page = st.radio(
        "Мәзір",
        ["🏠 Басты бет", "📝 Диагностика", "📚 Үйренеміз", "💻 Тапсырмалар", "🏅 Менің жетістігім", "👩‍🏫 Мұғалім панелі"],
    )

if "attempts" not in st.session_state:
    st.session_state.attempts = {}


def need_login():
    if not name:
        st.warning("⬅️ Алдымен сол жақтағы панельге аты-жөніңді жаз.")
        st.stop()


# ================= БАСТЫ БЕТ =================
if page == "🏠 Басты бет":
    banner(APP_TITLE, "6-8 сыныптарда өткен Python-ды ұлттық мәдениет арқылы қайталаймыз")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="card"><h3>💻 ' + str(len(T.TASKS)) + ' тапсырма</h3>Тоғызқұмалақ, домбыра, бәйге, '
                'Наурыз - бәрі Python тілінде!</div>', unsafe_allow_html=True)
    c2.markdown('<div class="card altyn"><h3>🪜 4 деңгей</h3>6-сынып → 7-сынып → 8-сынып → '
                '3-тоқсанға дайындық. Деңгейлер біртіндеп ашылады.</div>', unsafe_allow_html=True)
    c3.markdown('<div class="card"><h3>🏅 Марапаттар</h3>Әр деңгейді аяқтап, '
                '«Тоғызқұмалақ шебері» атағын ал!</div>', unsafe_allow_html=True)

    st.markdown("### Қалай жұмыс істейміз?")
    st.markdown(
        "1. Сол жақта **аты-жөніңді** жаз және **сыныбыңды** таңда.\n"
        "2. Алғашқы сабақта **📝 Диагностиканы** («Бастапқы») тапсыр.\n"
        "3. **📚 Үйренеміз** бөлімінде тақырыпты еске түсір және мысалдарды байқап көр.\n"
        "4. **💻 Тапсырмалар** бөлімінде кодыңды жазып, **Тексеру** батырмасын бас.\n"
        "5. Дұрыс орындасаң, ұлттық мәдениет туралы **қызық дерек** ашылады!\n"
        "6. Жоба соңында **📝 Диагностиканы** («Қорытынды») қайта тапсыр."
    )

# ================= ДИАГНОСТИКА =================
elif page == "📝 Диагностика":
    need_login()
    banner("📝 Диагностика", "Білімімізді тексереміз: жобаның басында және соңында")
    stage = st.radio("Кезең", ["Бастапқы", "Қорытынды"], horizontal=True)

    ddf = load(DIAG_FILE, DIAG_COLS)
    done = ddf[(ddf["oqushy"] == name) & (ddf["synyp"] == klass) & (ddf["kezen"] == stage)]
    if not done.empty:
        r = done.iloc[-1]
        st.success(f"Сен «{stage}» диагностиканы тапсырып қойдың: **{int(r['upai'])} / {int(r['max'])}** ұпай.")
        st.stop()

    with st.form("diag"):
        answers = {}
        for i, q in enumerate(T.DIAG_QUESTIONS):
            lines = q["q"].split("\n")
            st.markdown(f"**{i+1}.** " + lines[-1])
            if len(lines) > 1:
                st.code("\n".join(lines[:-1]), language="python")
            answers[i] = st.radio(f"Сұрақ {i+1}", q["options"], index=None, key=f"dq{stage}{i}",
                                  label_visibility="collapsed")
        st.markdown("---")
        st.markdown("#### 💭 Өз пікірің (1 - мүлдем келіспеймін, 5 - толық келісемін)")
        survey = []
        for j, sq in enumerate(T.SURVEY_QUESTIONS):
            survey.append(st.slider(sq, 1, 5, 3, key=f"sv{stage}{j}"))
        sent = st.form_submit_button("📨 Жіберу")

    if sent:
        if any(a is None for a in answers.values()):
            st.error("Барлық сұраққа жауап бер.")
        else:
            score = T.score_diagnostic(answers)
            append_row(DIAG_FILE, DIAG_COLS,
                       [now(), name, klass, stage, score, len(T.DIAG_QUESTIONS)] + survey)
            st.success(f"Рақмет! Нәтижең: **{score} / {len(T.DIAG_QUESTIONS)}**")
            st.balloons()

# ================= ҮЙРЕНЕМІЗ =================
elif page == "📚 Үйренеміз":
    banner("📚 Үйренеміз", "Тақырыпты еске түсір, мысалды байқап көр, сосын тапсырмаға өт")
    tabs = st.tabs([f"{L['icon']} {lv}-деңгей · {L['grade']}" for lv, L in LESSONS.items()])
    for tab, (lv, L) in zip(tabs, LESSONS.items()):
        with tab:
            st.markdown(f'<div class="card"><small>{L["grade"]}</small>'
                        f'<h3>{L["icon"]} {L["title"]}</h3></div>', unsafe_allow_html=True)
            st.markdown("#### 📖 Теория")
            st.markdown(L["theory"])

            st.markdown("#### 🧪 Мысал: өзгертіп, іске қосып көр")
            ex = st.text_area("Мысал коды", value=L["example"], height=260,
                              key=f"ex_{lv}", label_visibility="collapsed")
            if st.button("▶️ Іске қосу", key=f"exrun_{lv}"):
                out, err = T.run_code(ex)
                st.code(out if out else "(бос)", language=None)
                if err:
                    st.error("🐞 " + T.explain_error(err))

            st.markdown("#### 📌 Есте сақта")
            st.markdown('<div class="fact">' + "<br>".join("✔️ " + r for r in L["remember"])
                        + "</div>", unsafe_allow_html=True)

            st.markdown("#### ❓ Өзіңді тексер")
            qz = L["quiz"]
            st.markdown(qz["q"])
            pick = st.radio("Жауап", qz["options"], index=None, key=f"lq_{lv}",
                            label_visibility="collapsed")
            if st.button("Жауапты тексеру", key=f"lqb_{lv}"):
                if pick is None:
                    st.warning("Алдымен жауапты таңда.")
                elif pick == qz["answer"]:
                    st.success("✅ Дұрыс! " + qz["why"])
                else:
                    st.error("❌ Қате. " + qz["why"])
            st.info(f"Дайынсың ба? **💻 Тапсырмалар** бөліміне өтіп, {lv}-деңгей тапсырмаларын орында!")

# ================= ТАПСЫРМАЛАР =================
elif page == "💻 Тапсырмалар":
    need_login()
    banner("💻 Тапсырмалар", f"{name}, {klass} · Кодыңды жаз да, тексер!")

    solved = solved_ids(name, klass)
    max_lv = unlocked_level(solved)
    st.progress(len(solved) / len(T.TASKS), text=f"Орындалды: {len(solved)} / {len(T.TASKS)}")

    available = [t for t in T.TASKS if t["level"] <= max_lv]

    def label(t):
        mark = "✅" if t["id"] in solved else "⬜"
        return f"{mark} {t['level']}-деңгей · {t['icon']} {t['title']}"

    left, right = st.columns([1, 2.3])
    with left:
        st.markdown("#### Тапсырмалар тізімі")
        choice_id = st.radio("Тапсырма", [t["id"] for t in available],
                             format_func=lambda i: label(T.TASK_BY_ID[i]),
                             label_visibility="collapsed")
        for lv in T.LEVELS:
            if lv > max_lv:
                st.markdown(f"🔒 {T.LEVELS[lv]}")
        st.caption("Келесі деңгей алдыңғы деңгейдің барлық тапсырмасын орындағанда ашылады.")

    task = T.TASK_BY_ID[choice_id]
    with right:
        st.markdown(
            f'<div class="card"><small>{T.LEVELS[task["level"]]}</small>'
            f'<h3>{task["icon"]} {task["title"]}</h3></div>',
            unsafe_allow_html=True,
        )
        st.markdown(task["story"])
        L = LESSONS[task["level"]]
        with st.expander(f"📚 Еске түсір: {L['title']}"):
            st.markdown("\n".join("- " + r for r in L["remember"]))
            st.code(L["example"], language="python")
        with st.expander("👀 Күтілетін нәтиже"):
            st.code(task["expected"], language=None)

        code = st.text_area("Сенің кодың:", value=task["starter"], height=230,
                            key=f"code_{name}_{klass}_{task['id']}")
        b1, b2, _ = st.columns([1, 1, 2])
        run = b1.button("▶️ Іске қосу")
        check = b2.button("✅ Тексеру", type="primary")

        if run:
            out, err = T.run_code(code)
            st.markdown("**Бағдарлама нәтижесі:**")
            st.code(out if out else "(бос)", language=None)
            if err:
                st.error("🐞 " + T.explain_error(err))
                st.code(err.strip().splitlines()[-1] if err != "Timeout" else "Timeout", language=None)

        if check:
            key = (name, klass, task["id"])
            st.session_state.attempts[key] = st.session_state.attempts.get(key, 0) + 1
            res = T.check_task(task, code)
            append_row(RESULTS_FILE, RESULTS_COLS,
                       [now(), name, klass, task["id"], task["level"], int(res["ok"]),
                        st.session_state.attempts[key]])
            if res["ok"]:
                st.success("🎉 " + res["message"])
                st.markdown(f'<div class="fact">🇰🇿 <b>Білесің бе?</b> {task["fact"]}</div>',
                            unsafe_allow_html=True)
                st.balloons()
                if task["id"] not in solved and unlocked_level(solved | {task["id"]}) > max_lv:
                    st.info("🔓 Жаңа деңгей ашылды! Тізімді жаңарту үшін басқа тапсырманы таңда.")
            else:
                st.error("❌ " + res["message"])
                if res["error"]:
                    st.code(res["error"], language=None)
                elif res["output"] is not None and not res["missing"]:
                    c1, c2 = st.columns(2)
                    c1.markdown("**Сенің нәтижең:**")
                    c1.code(res["output"] or "(бос)", language=None)
                    c2.markdown("**Күтілетін нәтиже:**")
                    c2.code(task["expected"], language=None)

        tries = st.session_state.attempts.get((name, klass, task["id"]), 0)
        if tries >= 1:
            with st.expander("💡 Кеңес керек пе?"):
                st.info(task["hint"])

# ================= МЕНІҢ ЖЕТІСТІГІМ =================
elif page == "🏅 Менің жетістігім":
    need_login()
    banner("🏅 Менің жетістігім", f"{name}, {klass}")
    solved = solved_ids(name, klass)

    c1, c2, c3 = st.columns(3)
    c1.metric("Орындалған тапсырма", f"{len(solved)} / {len(T.TASKS)}")
    c2.metric("Ашылған деңгей", unlocked_level(solved))
    ddf = load(DIAG_FILE, DIAG_COLS)
    mine = ddf[(ddf["oqushy"] == name) & (ddf["synyp"] == klass)]
    b = mine[mine["kezen"] == "Бастапқы"]
    q = mine[mine["kezen"] == "Қорытынды"]
    if not b.empty and not q.empty:
        delta = int(q.iloc[-1]["upai"]) - int(b.iloc[-1]["upai"])
        c3.metric("Диагностика", f"{int(q.iloc[-1]['upai'])} / {len(T.DIAG_QUESTIONS)}", f"{delta:+d}")
    elif not b.empty:
        c3.metric("Бастапқы диагностика", f"{int(b.iloc[-1]['upai'])} / {len(T.DIAG_QUESTIONS)}")

    st.markdown("### Марапаттарым")
    html = ""
    for lv, (icon, title) in BADGES.items():
        ids = {t["id"] for t in T.TASKS if t["level"] == lv}
        cls = "badge" if ids <= solved else "badge off"
        html += f'<span class="{cls}">{icon} {title}</span>'
    st.markdown(html, unsafe_allow_html=True)

    st.markdown("### 🇰🇿 Мен білген ұлттық деректер")
    for t in T.TASKS:
        if t["id"] in solved:
            st.markdown(f"- {t['icon']} {t['fact']}")
    if not solved:
        st.caption("Тапсырманы орындасаң, мұнда қызық деректер жиналады.")

    st.markdown("### 🏆 Сынып рейтингі")
    df = load(RESULTS_FILE, RESULTS_COLS)
    if not df.empty:
        ok = df[(df["durys"] == 1) & (df["synyp"] == klass)]
        rating = (ok.groupby("oqushy")["tapsyrma"].nunique()
                  .sort_values(ascending=False).head(10).reset_index())
        rating.columns = ["Оқушы", "Орындалған тапсырма"]
        rating.index = rating.index + 1
        st.dataframe(rating)

# ================= МҰҒАЛІМ ПАНЕЛІ =================
elif page == "👩‍🏫 Мұғалім панелі":
    banner("👩‍🏫 Мұғалім панелі", "Оқушылардың прогресі және жоба нәтижелері")
    pw = st.text_input("Құпиясөз", type="password")
    if pw != TEACHER_PASSWORD:
        if pw:
            st.error("Құпиясөз қате.")
        st.stop()

    if storage.backend() == "github":
        st.success("💾 Нәтижелер GitHub-та тұрақты сақталады.")
    else:
        st.warning("⚠️ Нәтижелер тек осы компьютердегі data папкасында сақталады. "
                   "Бұлтта (Streamlit Cloud) бұл жеткіліксіз: Secrets-ке GITHUB_TOKEN мен DATA_REPO қосыңыз.")
    if storage.last_error():
        st.error("Сақтау қатесі: " + storage.last_error())

    df = load(RESULTS_FILE, RESULTS_COLS)
    ddf = load(DIAG_FILE, DIAG_COLS)
    sel = st.multiselect("Сыныптар", CLASSES, default=CLASSES)
    df = df[df["synyp"].isin(sel)]
    ddf = ddf[ddf["synyp"].isin(sel)]

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Сынып прогресі", "🧩 Тапсырмалар бойынша",
                                      "📈 Диагностика: бұрын → кейін", "💾 Деректер"])

    with tab1:
        if df.empty:
            st.info("Әзірге дерек жоқ.")
        else:
            ok = df[df["durys"] == 1]
            c1, c2, c3 = st.columns(3)
            c1.metric("Оқушылар саны", df["oqushy"].nunique())
            c2.metric("Барлық тексеру", len(df))
            per = ok.groupby(["synyp", "oqushy"])["tapsyrma"].nunique()
            c3.metric("Орташа орындалған", f"{per.mean():.1f} / {len(T.TASKS)}" if len(per) else "0")
            table = per.reset_index()
            table.columns = ["Сынып", "Оқушы", "Орындалған"]
            table["Пайыз"] = (table["Орындалған"] * 100 / len(T.TASKS)).round().astype(int).astype(str) + "%"
            st.dataframe(table.sort_values(["Сынып", "Орындалған"], ascending=[True, False]))

    with tab2:
        if df.empty:
            st.info("Әзірге дерек жоқ.")
        else:
            rows = []
            for t in T.TASKS:
                d = df[df["tapsyrma"] == t["id"]]
                students = d["oqushy"].nunique()
                solvers = d[d["durys"] == 1]["oqushy"].nunique()
                first = d[d["durys"] == 1].groupby("oqushy")["talpynys"].min()
                rows.append({
                    "Тапсырма": f"{t['id']} {t['title']}",
                    "Деңгей": t["level"],
                    "Кірісті": students,
                    "Орындады": solvers,
                    "Орындалу %": round(solvers * 100 / students) if students else 0,
                    "Орташа талпыныс": round(first.mean(), 1) if len(first) else None,
                })
            tdf = pd.DataFrame(rows)
            st.dataframe(tdf)
            st.markdown("**Тапсырмалардың орындалу пайызы**")
            st.bar_chart(tdf.set_index("Тапсырма")["Орындалу %"])
            st.caption("Орындалу пайызы төмен тапсырмалар - оқушыларға қиын тақырыптар. "
                       "Оларды сабақта қосымша түсіндіріңіз.")

    with tab3:
        if ddf.empty:
            st.info("Әзірге диагностика нәтижесі жоқ.")
        else:
            last = ddf.sort_values("uaqyt").groupby(["synyp", "oqushy", "kezen"]).tail(1)
            avg = last.groupby(["synyp", "kezen"])["upai"].mean().unstack()
            for col in ["Бастапқы", "Қорытынды"]:
                if col not in avg.columns:
                    avg[col] = float("nan")
            avg = avg[["Бастапқы", "Қорытынды"]]
            st.markdown(f"**Орташа ұпай (максимум {len(T.DIAG_QUESTIONS)})**")
            st.dataframe(avg.round(2))
            st.bar_chart(avg)

            piv = last.pivot_table(index=["synyp", "oqushy"], columns="kezen",
                                   values="upai", aggfunc="last")
            if {"Бастапқы", "Қорытынды"} <= set(piv.columns):
                piv["Өзгеріс"] = piv["Қорытынды"] - piv["Бастапқы"]
                both = piv.dropna()
                if len(both):
                    up = int((both["Өзгеріс"] > 0).sum())
                    st.success(f"Екі диагностиканы да тапсырған {len(both)} оқушының "
                               f"{up}-еуінің ({round(up * 100 / len(both))}%) нәтижесі жақсарды.")
            st.markdown("**Әр оқушының нәтижесі**")
            st.dataframe(piv)

            st.markdown("**Қызығушылық сауалнамасы (орташа, 1-5)**")
            scols = [f"s{i+1}" for i in range(len(T.SURVEY_QUESTIONS))]
            sv = last.groupby("kezen")[scols].mean().T
            sv.index = T.SURVEY_QUESTIONS
            st.dataframe(sv.round(2))
            st.bar_chart(sv)

    with tab4:
        st.markdown("Деректерді Excel-де ашу үшін жүктеп алыңыз.")
        res_b = storage.download_bytes(RESULTS_FILE)
        if res_b:
            st.download_button("⬇️ Тапсырма нәтижелері (CSV)", res_b, "natijeler.csv", "text/csv")
        diag_b = storage.download_bytes(DIAG_FILE)
        if diag_b:
            st.download_button("⬇️ Диагностика нәтижелері (CSV)", diag_b, "diagnostika.csv", "text/csv")
        with st.expander("🔑 Тапсырмалардың эталон шешімдері"):
            for t in T.TASKS:
                st.markdown(f"**{t['id']} · {t['title']}**")
                st.code(t["solution"], language="python")
