
import streamlit as st
import sqlite3
import asyncio
import io
import speech_recognition as sr
import edge_tts
from datetime import datetime

st.set_page_config(
    page_title="AI TEAM",
    page_icon="🤖",
    layout="wide"
)

DB = "aiteam.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                text TEXT
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT,
                done INTEGER DEFAULT 0
            )
        """)

def save_note(text):
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT INTO notes(created_at,text) VALUES(?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), text)
        )

def get_notes():
    with sqlite3.connect(DB) as con:
        return con.execute(
            "SELECT created_at,text FROM notes ORDER BY id DESC"
        ).fetchall()

def add_task(task):
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO tasks(task) VALUES(?)", (task,))

def get_tasks():
    with sqlite3.connect(DB) as con:
        return con.execute(
            "SELECT id,task,done FROM tasks ORDER BY id DESC"
        ).fetchall()

def set_done(task_id, done):
    with sqlite3.connect(DB) as con:
        con.execute(
            "UPDATE tasks SET done=? WHERE id=?",
            (int(done), task_id)
        )

def speech_to_text(audio_bytes):
    recognizer = sr.Recognizer()
    audio_file = sr.AudioFile(io.BytesIO(audio_bytes))

    with audio_file as source:
        audio = recognizer.record(source)

    return recognizer.recognize_google(
        audio,
        language="fa-IR"
    )

async def make_voice(text, voice):
    communicator = edge_tts.Communicate(text, voice)
    audio_data = bytearray()

    async for chunk in communicator.stream():
        if chunk["type"] == "audio":
            audio_data.extend(chunk["data"])

    return bytes(audio_data)

def get_voice(text, voice):
    return asyncio.run(make_voice(text, voice))

ROLES = [
    (
        "🎯 استراتژیست",
        "fa-IR-FaridNeural",
        "موضوع را به هدف‌های کوچک و قابل اندازه‌گیری تقسیم می‌کنم. اولویت امروز باید روشن و واقع‌بینانه باشد."
    ),
    (
        "📊 متخصص ترید",
        "fa-IR-FaridNeural",
        "قبل از هر تصمیم مالی باید ریسک، سناریوی مخالف و حد ضرر مشخص باشد. هیچ سودی تضمین‌شده نیست."
    ),
    (
        "💬 همراه شخصی",
        "fa-IR-DilaraNeural",
        "احساسات و شرایطت هم مهم‌اند. برنامه‌ای انتخاب کنیم که فشار غیرضروری ایجاد نکند."
    ),
    (
        "🔎 پژوهشگر منتقد",
        "fa-IR-DilaraNeural",
        "باید فرض‌ها را بررسی کنیم، شواهد بخواهیم و دنبال راه‌های جایگزین بگردیم."
    ),
    (
        "🧭 رئیس شورا",
        "fa-IR-FaridNeural",
        "جمع‌بندی: هدف را دقیق کن، یک قدم کوچک برای امروز انتخاب کن و نتیجه را ثبت کن."
    )
]

init_db()

st.title("🤖 AI TEAM")
st.caption("تیم پنج‌نفره هوش مصنوعی")

st.info(
    "نسخه آزمایشی صوتی: امکان دریافت صدای فارسی و "
    "پخش پاسخ صوتی اعضا اضافه شده است."
)

tabs = st.tabs([
    "🏛️ اتاق شورا",
    "📈 اتاق ترید",
    "🧠 دفتر شخصی",
    "📋 برنامه‌ها"
])

with tabs[0]:
    st.subheader("🏛️ جلسه شورای هوش مصنوعی")

    topic = st.text_area(
        "موضوع جلسه را بنویس",
        placeholder="مثلاً چطور برنامه یادگیری برنامه‌نویسی‌ام را بهتر کنم؟"
    )

    st.markdown("### 🎙️ صحبت با میکروفون")

    audio = st.audio_input("برای صحبت کردن دکمه ضبط را بزن")

    if audio is not None:
        if st.button("🎧 تبدیل صدای من به متن"):
            try:
                recognized = speech_to_text(audio.getvalue())
                st.session_state["voice_text"] = recognized
                st.success("صدایت دریافت شد.")
                st.write(recognized)
            except Exception as e:
                st.error(
                    "تشخیص صدا انجام نشد. اتصال اینترنت و کیفیت ضبط را بررسی کن."
                )

    if "voice_text" in st.session_state:
        st.caption("متن تشخیص داده‌شده:")
        st.write(st.session_state["voice_text"])

    if st.button("استفاده از متن صوتی"):
        st.session_state["topic"] = st.session_state.get("voice_text", "")

    if "topic" in st.session_state:
        topic = st.text_area(
            "متن نهایی موضوع جلسه",
            value=st.session_state["topic"],
            key="final_topic"
        )

    if st.button("🚀 شروع جلسه شورا", type="primary"):
        if topic.strip():
            st.session_state["meeting_topic"] = topic
        else:
            st.warning("اول موضوع جلسه را بنویس یا صحبت کن.")

    if st.session_state.get("meeting_topic"):
        st.markdown("### 💬 نظر اعضای تیم")

        for name, voice, answer in ROLES:
            with st.expander(name, expanded=True):
                st.write(answer)

                if st.button(
                    "🔊 شنیدن صدای این عضو",
                    key="voice_" + name
                ):
                    try:
                        with st.spinner("در حال ساخت صدا..."):
                            audio_data = get_voice(answer, voice)

                        st.audio(audio_data, format="audio/mp3")
                    except Exception:
                        st.error(
                            "ساخت صدا ناموفق بود. اتصال اینترنت را بررسی کن."
                        )

        st.caption(
            "توجه: پاسخ‌های این نسخه هنوز نمونه هستند؛ "
            "اتصال مدل‌های هوش مصنوعی واقعی در مرحله بعد انجام می‌شود."
        )

with tabs[1]:
    st.subheader("📈 اتاق ترید")
    st.warning("این بخش آموزشی است و سیگنال خرید یا فروش ارائه نمی‌کند.")

    st.checkbox("روند کلی بازار را بررسی کردم")
    st.checkbox("سناریوی صعودی و نزولی را نوشتم")
    st.checkbox("حداکثر ریسک معامله را مشخص کردم")
    st.checkbox("برای معامله دلیل و برنامه خروج دارم")

    st.text_area(
        "یادداشت تحلیل بازار",
        placeholder="نماد، تایم‌فریم، سناریوها و ریسک‌ها..."
    )

with tabs[2]:
    st.subheader("🧠 دفتر شخصی")

    note = st.text_area("هر چیزی که دوست داری بنویس", height=150)

    if st.button("ذخیره یادداشت"):
        if note.strip():
            save_note(note.strip())
            st.success("یادداشت ذخیره شد.")

    for created, body in get_notes():
        with st.expander(f"یادداشت - {created}"):
            st.write(body)

with tabs[3]:
    st.subheader("📋 برنامه‌ها و پیگیری")

    task = st.text_input("کار جدید")

    if st.button("اضافه کردن کار"):
        if task.strip():
            add_task(task.strip())
            st.success("کار اضافه شد.")

    for task_id, title, done in get_tasks():
        checked = st.checkbox(
            title,
            value=bool(done),
            key=f"task_{task_id}"
        )

        if checked != bool(done):
            set_done(task_id, checked)

st.divider()
st.caption("AI TEAM • نسخه آزمایشی صوتی")
س
