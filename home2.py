from __future__ import annotations

import html
import json
import random
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_FILE = Path("space_data.json")

st.set_page_config(
    page_title="Мій простір",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_DATA = {
    "messages": [],
    "ideas": [
        {"Назва": "ШІ-помічник для навчання", "Статус": "В розробці"},
        {"Назва": "Telegram-бот для моніторингу", "Статус": "Ідея"},
        {"Назва": "Трекер звичок із аналітикою", "Статус": "Готово"},
    ],
    "goals": [
        {"text": "Зібрати портфоліо з 3 проєктів на Python", "done": True},
        {"text": "Запустити власного корисного бота", "done": False},
        {"text": "Прокачати навички роботи з LLM та API", "done": False},
    ],
}

STATUSES = ["Ідея", "В розробці", "Готово"]


def load_data() -> dict:
    """Завантажує дані; якщо файла ще немає або він пошкоджений — бере шаблон."""
    if DATA_FILE.exists():
        try:
            raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return {
                "messages": raw.get("messages", []),
                "ideas": raw.get("ideas", DEFAULT_DATA["ideas"]),
                "goals": raw.get("goals", DEFAULT_DATA["goals"]),
            }
        except (json.JSONDecodeError, OSError, TypeError):
            st.warning("Не вдалося прочитати файл даних. Завантажено початковий шаблон.")

    return {
        "messages": [dict(x) for x in DEFAULT_DATA["messages"]],
        "ideas": [dict(x) for x in DEFAULT_DATA["ideas"]],
        "goals": [dict(x) for x in DEFAULT_DATA["goals"]],
    }


def save_data() -> None:
    """Зберігає поточний стан у JSON."""
    payload = {
        "messages": st.session_state.messages,
        "ideas": st.session_state.ideas,
        "goals": st.session_state.goals,
    }
    DATA_FILE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if "initialized" not in st.session_state:
    initial = load_data()
    st.session_state.messages = initial["messages"]
    st.session_state.ideas = initial["ideas"]
    st.session_state.goals = initial["goals"]
    st.session_state.profile_photo = None
    st.session_state.initialized = True

if "secret_number" not in st.session_state:
    st.session_state.secret_number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.session_state.feedback = None


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --accent: #8b7cff;
        --accent-2: #5eead4;
        --ink: #f3f2ff;
        --muted: #a8a5c5;
        --panel: rgba(28, 27, 52, .72);
        --line: rgba(180, 174, 255, .16);
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 10% 0%, rgba(112, 92, 255, .18), transparent 35%),
            radial-gradient(ellipse at 95% 15%, rgba(45, 212, 191, .10), transparent 30%),
            linear-gradient(145deg, #0b0b18 0%, #111126 48%, #0c1420 100%);
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: rgba(13, 13, 31, .94);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.4rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; letter-spacing: -.035em; }
    h1 { font-weight: 800; }
    h2, h3 { font-weight: 700; }
    p, label, .stCaption { color: #c5c2df; }
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1420px; }

    .brand {
        display: flex; align-items: center; gap: .75rem;
        padding: .25rem 0 1.4rem;
    }
    .brand-icon {
        display: grid; place-items: center; width: 44px; height: 44px;
        border-radius: 15px; font-size: 1.35rem;
        background: linear-gradient(135deg, #8b7cff, #54d6c7);
        box-shadow: 0 8px 30px rgba(139,124,255,.28);
    }
    .brand-name { font: 800 1.15rem 'Manrope', sans-serif; color: #fff; }
    .brand-sub { color: #8f8bad; font-size: .75rem; margin-top: -.1rem; }

    .hero {
        position: relative; overflow: hidden;
        padding: 2rem 2.1rem; border-radius: 26px;
        background: linear-gradient(115deg, rgba(113, 94, 255, .24), rgba(36, 193, 177, .10));
        border: 1px solid rgba(182, 174, 255, .22);
        box-shadow: 0 18px 60px rgba(0,0,0,.18);
        margin-bottom: 1.5rem;
    }
    .hero:after {
        content: "✦"; position: absolute; right: 5%; top: -30px;
        font-size: 12rem; color: rgba(255,255,255,.055); transform: rotate(15deg);
    }
    .eyebrow {
        color: #a9a0ff; text-transform: uppercase; letter-spacing: .16em;
        font-size: .72rem; font-weight: 800; margin-bottom: .65rem;
    }
    .hero h1 { color: white; font-size: clamp(2rem, 4vw, 3.1rem); margin: 0 0 .55rem; }
    .hero p { max-width: 690px; color: #cfcced; font-size: 1.02rem; margin: 0; }
    .section-kicker {
        color: #a9a0ff; text-transform: uppercase; letter-spacing: .14em;
        font-size: .7rem; font-weight: 800; margin-bottom: .35rem;
    }
    .panel {
        background: var(--panel); border: 1px solid var(--line);
        border-radius: 20px; padding: 1.2rem 1.35rem;
        box-shadow: 0 12px 35px rgba(0,0,0,.12);
    }
    .metric-label { color: #aaa7c8; font-size: .82rem; }
    .metric-value { color: white; font: 800 1.8rem 'Manrope', sans-serif; }
    .metric-note { color: #8e8ba9; font-size: .75rem; margin-top: .15rem; }
    .skill-row { display:flex; justify-content:space-between; gap:1rem; margin:.8rem 0 .35rem; }
    .skill-name { color:#e4e1fa; font-weight:600; }
    .skill-value { color:#a9a0ff; font-weight:800; }
    .idea-card {
        display:flex; justify-content:space-between; align-items:center; gap:1rem;
        padding:1rem 1.1rem; margin:.55rem 0;
        background:rgba(255,255,255,.035); border:1px solid var(--line);
        border-radius:15px;
    }
    .idea-name { color:#f2f0ff; font-weight:700; }
    .tag {
        white-space:nowrap; border-radius:999px; padding:.28rem .7rem;
        font-size:.72rem; font-weight:800;
    }
    .tag-idea { color:#b9b0ff; background:rgba(139,124,255,.16); }
    .tag-dev { color:#ffd18b; background:rgba(245,158,11,.15); }
    .tag-done { color:#72e6c7; background:rgba(16,185,129,.14); }
    .message {
        background:rgba(255,255,255,.035); border:1px solid var(--line);
        border-left:3px solid #8b7cff; border-radius:13px;
        padding:.85rem 1rem; margin:.6rem 0;
    }
    .message strong { color:#fff; }
    .message p { margin:.25rem 0 0; color:#c5c2df; }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,.035); border:1px solid var(--line);
        padding: .9rem 1rem; border-radius: 16px;
    }
    div[data-testid="stMetric"] label { color:#aaa7c8; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#fff; }
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 12px; border: 1px solid rgba(169,160,255,.35);
        background: linear-gradient(135deg, #8171f5, #6658d9);
        color: white; font-weight: 700; transition: .2s ease;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        border-color: #b7adff; color: white; transform: translateY(-1px);
        box-shadow: 0 8px 22px rgba(129,113,245,.22);
    }
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(255,255,255,.045); border-color: var(--line); border-radius: 11px;
    }
    .stProgress > div > div { background: linear-gradient(90deg, #8b7cff, #5eead4); }
    [data-testid="stDataEditor"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
    hr { border-color: var(--line); }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


def hero(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <section class="hero">
            <div class="eyebrow">{html.escape(eyebrow)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(description)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def status_tag(status: str) -> str:
    css = {
        "Ідея": ("tag-idea", "💡 Ідея"),
        "В розробці": ("tag-dev", "⚙️ В розробці"),
        "Готово": ("tag-done", "✓ Готово"),
    }
    class_name, label = css.get(status, ("tag-idea", status))
    return f'<span class="tag {class_name}">{html.escape(label)}</span>'


with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-icon">✦</div>
            <div>
                <div class="brand-name">Мій простір</div>
                <div class="brand-sub">PERSONAL DASHBOARD</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    page = st.radio(
        "НАВІГАЦІЯ",
        [
            "✨  Головна",
            "⏱️  Калькулятор часу",
            "🚀  Ідеї проєктів",
            "🎯  Цілі та нотатки",
            "🔗  Корисні посилання",
            "🎲  Вгадай число",
        ],
        label_visibility="visible",
        key="nav_page",
    )
    st.divider()
    st.caption(f"💬 Повідомлень: **{len(st.session_state.messages)}**")
    st.caption(f"🚀 Проєктів: **{len(st.session_state.ideas)}**")
    st.caption("Зміни автоматично зберігаються у `space_data.json`.")


def render_home() -> None:
    hero(
        "ТВІЙ DIGITAL SPACE",
        "Ідеї перетворюються на реальність.",
        "Особистий простір для навчання, експериментів, проєктів і маленьких перемог. "
        "Плануй, відстежуй прогрес і створюй щось круте.",
    )

    col_photo, col_info = st.columns([0.85, 1.65], gap="large")

    with col_photo:
        st.markdown('<div class="section-kicker">ПРОФІЛЬ</div>', unsafe_allow_html=True)
        st.subheader("Твоє фото")
        uploaded = st.file_uploader(
            "Додай зображення профілю",
            type=["png", "jpg", "jpeg", "webp"],
            key="profile_uploader",
        )
        if uploaded is not None:
            st.session_state.profile_photo = uploaded.getvalue()

        if st.session_state.profile_photo:
            st.image(st.session_state.profile_photo, width="stretch")
            if st.button("Видалити фото", width="stretch"):
                st.session_state.profile_photo = None
                st.rerun()
        else:
            st.markdown(
                """
                <div class="panel" style="text-align:center;padding:2.2rem 1rem;">
                    <div style="font-size:3.4rem;">🪐</div>
                    <div style="font-weight:700;color:#eeeaff;">Твій профіль</div>
                    <div style="font-size:.82rem;color:#9692b5;">Завантаж фото, щоб персоналізувати простір</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_info:
        st.markdown('<div class="section-kicker">ПРО МЕНЕ</div>', unsafe_allow_html=True)
        st.subheader("Створюю, навчаюся, досліджую")
        st.write(
            "Мене захоплюють Python, штучний інтелект, автоматизація та ігри. "
            "Моя мета — створювати корисні інструменти, ботів і власні цифрові продукти."
        )

        st.markdown("#### Навички та розвиток")
        skills = [
            ("Python та автоматизація", 75),
            ("ШІ та розробка ботів", 65),
            ("Вебінтерфейси · Streamlit", 55),
        ]
        for name, value in skills:
            st.markdown(
                f'<div class="skill-row"><span class="skill-name">{html.escape(name)}</span>'
                f'<span class="skill-value">{value}%</span></div>',
                unsafe_allow_html=True,
            )
            st.progress(value)

    st.divider()
    st.markdown('<div class="section-kicker">ЗВОРОТНИЙ ЗВʼЯЗОК</div>', unsafe_allow_html=True)
    st.subheader("Залишити повідомлення")
    with st.form("contact_form", clear_on_submit=True):
        sender_name = st.text_input("Твоє ім'я", placeholder="Як до тебе звертатися?")
        sender_msg = st.text_area("Повідомлення", placeholder="Напиши щось приємне або поділися ідеєю…")
        submitted = st.form_submit_button("Надіслати повідомлення", width="stretch")

    if submitted:
        if sender_name.strip() and sender_msg.strip():
            st.session_state.messages.append(
                {"name": sender_name.strip(), "msg": sender_msg.strip()}
            )
            save_data()
            st.success("Дякую! Повідомлення збережено 💜")
            st.rerun()
        else:
            st.warning("Будь ласка, заповни ім'я та повідомлення.")

    if st.session_state.messages:
        st.markdown("#### Останні повідомлення")
        for item in reversed(st.session_state.messages[-8:]):
            name = html.escape(str(item.get("name", "Гість")))
            msg = html.escape(str(item.get("msg", ""))).replace("\n", "<br>")
            st.markdown(
                f'<div class="message"><strong>{name}</strong><p>{msg}</p></div>',
                unsafe_allow_html=True,
            )
    else:
        st.caption("Тут поки тихо. Будь першим, хто залишить повідомлення.")


def render_hobby() -> None:
    hero(
        "TIME TRACKER",
        "Куди зникає твій час?",
        "Розподіли години між захопленнями та подивися, скільки часу вони займають за тиждень і рік.",
    )
    left, right = st.columns([1.05, 1], gap="large")

    with left:
        st.markdown('<div class="section-kicker">ЩОДЕННИЙ РОЗКЛАД</div>', unsafe_allow_html=True)
        st.subheader("Годин на день")
        python_h = st.slider("🐍 Python", 0.0, 12.0, 2.0, 0.5)
        ai_h = st.slider("🤖 ШІ та технології", 0.0, 12.0, 1.5, 0.5)
        games_h = st.slider("🎮 Ігри", 0.0, 12.0, 2.0, 0.5)
        other_h = st.slider("🌿 Інше / відпочинок", 0.0, 12.0, 2.0, 0.5)

    total_day = python_h + ai_h + games_h + other_h
    total_week = total_day * 7
    total_year = total_day * 365

    with right:
        st.markdown('<div class="section-kicker">ТВОЯ АНАЛІТИКА</div>', unsafe_allow_html=True)
        st.subheader("Підсумок")
        a, b = st.columns(2)
        a.metric("За день", f"{total_day:.1f} год")
        b.metric("За тиждень", f"{total_week:.1f} год")
        st.metric("За рік", f"{total_year:,.0f} год".replace(",", " "))
        st.caption("Розрахунок умовний: однаковий розклад для кожного дня.")

    values = {
        "Python": python_h * 7,
        "ШІ та технології": ai_h * 7,
        "Ігри": games_h * 7,
        "Інше / відпочинок": other_h * 7,
    }
    chart_data = pd.DataFrame(
        {"Занять": list(values.keys()), "Годин на тиждень": list(values.values())}
    )
    st.divider()
    st.markdown('<div class="section-kicker">ВІЗУАЛІЗАЦІЯ</div>', unsafe_allow_html=True)
    st.subheader("Тижневий розподіл часу")
    if sum(values.values()) > 0:
        fig = px.bar(
            chart_data,
            x="Занять",
            y="Годин на тиждень",
            text_auto=".1f",
            color="Занять",
            template="plotly_dark",
        )
        fig.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=20, b=10),
            font_color="#d8d5f0",
        )
        fig.update_traces(marker_line_width=0, textposition="outside")
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("Додай години хоча б до одного заняття, щоб побачити графік.")


def render_ideas() -> None:
    hero(
        "PROJECT LAB",
        "Майстерня ідей.",
        "Збирай задуми в одному місці, відстежуй їхній статус і поступово перетворюй на готові проєкти.",
    )

    ideas = st.session_state.ideas
    total = len(ideas)
    in_dev = sum(x.get("Статус") == "В розробці" for x in ideas)
    done = sum(x.get("Статус") == "Готово" for x in ideas)
    k1, k2, k3 = st.columns(3)
    k1.metric("Усього проєктів", total, help="Усі збережені ідеї")
    k2.metric("У роботі", in_dev)
    k3.metric("Завершено", done)

    st.divider()
    st.markdown('<div class="section-kicker">НОВИЙ ПРОЄКТ</div>', unsafe_allow_html=True)
    with st.form("idea_form", clear_on_submit=True):
        c1, c2, c3 = st.columns([3, 1.5, 1])
        title = c1.text_input("Назва", placeholder="Наприклад: AI-помічник для нотаток")
        status = c2.selectbox("Статус", STATUSES)
        submitted = c3.form_submit_button("＋ Додати", width="stretch")
    if submitted:
        if title.strip():
            st.session_state.ideas.append({"Назва": title.strip(), "Статус": status})
            save_data()
            st.success("Проєкт додано!")
            st.rerun()
        else:
            st.warning("Спочатку введи назву проєкту.")

    st.divider()
    st.markdown('<div class="section-kicker">ТВОЯ КОЛЕКЦІЯ</div>', unsafe_allow_html=True)
    st.subheader("Усі ідеї")
    f1, f2 = st.columns([2, 1])
    query = f1.text_input("Пошук", placeholder="Знайти проєкт…")
    filter_status = f2.selectbox("Статус", ["Усі"] + STATUSES)

    filtered = [
        item for item in ideas
        if (filter_status == "Усі" or item.get("Статус") == filter_status)
        and query.strip().casefold() in item.get("Назва", "").casefold()
    ]

    if not filtered:
        st.info("Нічого не знайдено. Спробуй змінити фільтр або додай нову ідею.")
    else:
        for item in filtered:
            safe_title = html.escape(str(item.get("Назва", "Без назви")))
            tag = status_tag(str(item.get("Статус", "Ідея")))
            st.markdown(
                f'<div class="idea-card"><span class="idea-name">{safe_title}</span>{tag}</div>',
                unsafe_allow_html=True,
            )

    with st.expander("✏️ Редагувати список проєктів"):
        edited = st.data_editor(
            pd.DataFrame(ideas, columns=["Назва", "Статус"]),
            num_rows="dynamic",
            hide_index=True,
            width="stretch",
            column_config={
                "Назва": st.column_config.TextColumn("Назва", required=True),
                "Статус": st.column_config.SelectboxColumn(
                    "Статус", options=STATUSES, required=True
                ),
            },
            key="ideas_editor",
        )
        if st.button("Зберегти зміни", key="save_ideas"):
            records = edited.fillna("").to_dict(orient="records")
            records = [
                {"Назва": str(x["Назва"]).strip(), "Статус": x["Статус"] or "Ідея"}
                for x in records if str(x["Назва"]).strip()
            ]
            st.session_state.ideas = records
            save_data()
            st.success("Список оновлено.")
            st.rerun()


def render_goals() -> None:
    hero(
        "PROGRESS MODE",
        "Крок за кроком до цілі.",
        "Великі результати складаються з маленьких дій. Додавай цілі, відмічай виконане та спостерігай за прогресом.",
    )

    goals = st.session_state.goals
    completed = sum(bool(g.get("done")) for g in goals)
    total = len(goals)
    pct = round(completed / total * 100) if total else 0

    p1, p2, p3 = st.columns(3)
    p1.metric("Усього цілей", total)
    p2.metric("Виконано", completed)
    p3.metric("Прогрес", f"{pct}%")
    st.progress(pct)

    st.divider()
    st.markdown('<div class="section-kicker">НОВИЙ КРОК</div>', unsafe_allow_html=True)
    with st.form("goal_form", clear_on_submit=True):
        c1, c2 = st.columns([4, 1])
        new_goal = c1.text_input("Ціль або нотатка", placeholder="Наприклад: завершити Telegram-бота")
        add = c2.form_submit_button("＋ Додати", width="stretch")
    if add:
        if new_goal.strip():
            goals.append({"text": new_goal.strip(), "done": False})
            save_data()
            st.rerun()
        else:
            st.warning("Напиши назву цілі.")

    st.divider()
    st.markdown('<div class="section-kicker">МОЇ ЗАВДАННЯ</div>', unsafe_allow_html=True)
    if not goals:
        st.info("Список поки порожній — додай першу ціль вище.")
    else:
        changed = False
        for idx, goal in enumerate(goals):
            col_check, col_delete = st.columns([8, 1])
            checked = col_check.checkbox(
                goal.get("text", "Без назви"),
                value=bool(goal.get("done", False)),
                key=f"goal_{idx}_{goal.get('text', '')}",
            )
            if checked != bool(goal.get("done", False)):
                goal["done"] = checked
                changed = True
            if col_delete.button("✕", key=f"delete_goal_{idx}", help="Видалити ціль"):
                st.session_state.goals.pop(idx)
                save_data()
                st.rerun()

        if changed:
            save_data()
            st.rerun()

    if any(g.get("done") for g in goals):
        if st.button("Прибрати всі виконані цілі"):
            st.session_state.goals = [g for g in goals if not g.get("done")]
            save_data()
            st.rerun()


def render_links() -> None:
    hero(
        "BOOKMARKS HUB",
        "Корисні посилання.",
        "Швидкий доступ до навчальних ресурсів, документації, платформ і улюблених ігор.",
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown('<div class="section-kicker">НАВЧАННЯ ТА РОЗРОБКА</div>', unsafe_allow_html=True)
        st.subheader("📚 Корисні сайти")
        st.markdown(
            """
            <div class="panel">
                <ul style="line-height: 2.0; margin: 0; padding-left: 1.2rem;">
                    <li>🐍 <a href="https://docs.python.org/3/" target="_blank">Документація Python</a></li>
                    <li>⚡ <a href="https://docs.streamlit.io/" target="_blank">Документація Streamlit</a></li>
                    <li>🐙 <a href="https://github.com/" target="_blank">GitHub</a></li>
                    <li>💻 <a href="https://developer.mozilla.org/" target="_blank">MDN Web Docs</a></li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown('<div class="section-kicker">РОЗВАГИ ТА ІГРИ</div>', unsafe_allow_html=True)
        st.subheader("🎮 Ігрові майданчики")
        st.markdown(
            """
            <div class="panel">
                <ul style="line-height: 2.0; margin: 0; padding-left: 1.2rem;">
                    <li>🕹️ <a href="https://store.steampowered.com/" target="_blank">Steam</a></li>
                    <li>🧱 <a href="https://www.roblox.com/" target="_blank">Roblox</a></li>
                    <li>⛏️ <a href="https://www.minecraft.net/" target="_blank">Minecraft</a></li>
                    <li>🎬 <a href="https://www.youtube.com/" target="_blank">YouTube</a></li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_guess_game() -> None:
    hero(
        "MINI GAME",
        "Вгадай число.",
        "Спробуй вгадати загадане число від 1 до 100 за найменшу кількість спроб.",
    )

    col_game, col_stats = st.columns([1.4, 0.8], gap="large")

    with col_game:
        st.markdown('<div class="section-kicker">ІГРОВЕ ПОЛЕ</div>', unsafe_allow_html=True)
        st.subheader("🎲 Введи число від 1 до 100")

        user_guess = st.number_input(
            "Твій варіант:",
            min_value=1,
            max_value=100,
            step=1,
            key="guess_number_input",
        )

        b1, b2 = st.columns(2)
        check_btn = b1.button(
            "Перевірити",
            width="stretch",
            disabled=st.session_state.game_over,
            key="check_guess_btn",
        )
        reset_btn = b2.button(
            "Зіграти знову",
            width="stretch",
            key="reset_guess_btn",
        )

        if check_btn:
            st.session_state.attempts += 1
            target = st.session_state.secret_number
            if user_guess < target:
                st.session_state.feedback = ("info", "📈 Загадане число БІЛЬШЕ!")
            elif user_guess > target:
                st.session_state.feedback = ("info", "📉 Загадане число МЕНШЕ!")
            else:
                st.session_state.feedback = (
                    "success",
                    f"🎉 Вітаємо! Ви вгадали число {target} за {st.session_state.attempts} спроб!",
                )
                st.session_state.game_over = True

        if reset_btn:
            st.session_state.secret_number = random.randint(1, 100)
            st.session_state.attempts = 0
            st.session_state.game_over = False
            st.session_state.feedback = None
            st.rerun()

        if st.session_state.feedback:
            level, text = st.session_state.feedback
            if level == "success":
                st.success(text)
            else:
                st.info(text)

    with col_stats:
        st.markdown('<div class="section-kicker">СТАТИСТИКА</div>', unsafe_allow_html=True)
        st.subheader("Прогрес раунду")
        st.metric("Кількість спроб", st.session_state.attempts)
        st.caption("Діапазон: від 1 до 100. Стан зберігається у `st.session_state`.")


if page == "✨  Головна":
    render_home()
elif page == "⏱️  Калькулятор часу":
    render_hobby()
elif page == "🚀  Ідеї проєктів":
    render_ideas()
elif page == "🎯  Цілі та нотатки":
    render_goals()
elif page == "🔗  Корисні посилання":
    render_links()
else:
    render_guess_game()