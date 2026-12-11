import streamlit as st
import sqlite3
from datetime import datetime

st.set_page_config(page_title="AI TEAM", page_icon="🤖", layout="wide")

DB = "aiteam.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS notes
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, text TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS tasks
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT, done INTEGER DEFAULT 0)""")

def save_note(text):
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO notes(created_at,text) VALUES(?,?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M"), text))

def get_notes():
    with sqlite3.connect(DB) as con:
        return con.execute("SELECT created_at,text FROM notes ORDER BY id DESC").fetchall()

def add_task(task):
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO tasks(task) VALUES(?)", (task,))

def get_tasks():
    with sqlite3.connect(DB) as con:
        return con.execute("SELECT id,task,done FROM tasks ORDER BY id DESC").fetchall()

def set_done(task_id, done):
    with sqlite3.connect(DB) as con:
        con.execute("UPDATE tasks SET done=? WHERE id=?", (int(done), task_id))

init_db()

st.title("🤖 AI TEAM")
st.caption("تیم پنج‌نفره هوش مصنوعی برای فکر کردن، برنامه‌ریزی و یادگیری")
st.info("این نسخه اولیه نمایشی است. برای گفت‌وگوی واقعی با مدل‌های هوش مصنوعی باید بعداً کلید API امن اضافه شود.")

tabs = st.tabs(["🏛️ اتاق شورا", "📈 اتاق ترید", "🧠 دفتر شخصی", "📋 برنامه‌ها"])

with tabs[0]:
    st.subheader("جلسه شورای هوش مصنوعی")
    topic = st.text_area("موضوع جلسه را بنویس", placeholder="مثلاً چطور برنامه یادگیری برنامه‌نویسی‌ام را بهتر کنم؟")
    if st.button("شروع جلسه", type="primary"):
        if topic.strip():
            st.markdown("### نظر اعضای تیم")
            roles = [
                ("🎯 استراتژیست", "موضوع را به هدف‌های کوچک و قابل اندازه‌گیری تقسیم می‌کنم. اولویت امروز باید روشن و واقع‌بینانه باشد."),
                ("📊 متخصص ترید", "قبل از هر تصمیم مالی باید ریسک، سناریوی مخالف و حد ضرر مشخص باشد. هیچ سودی تضمین‌شده نیست."),
                ("💬 همراه شخصی", "احساسات و شرایطت هم مهم‌اند. برنامه‌ای انتخاب کنیم که فشار غیرضروری ایجاد نکند."),
                ("🔎 پژوهشگر منتقد", "باید فرض‌ها را بررسی کنیم، شواهد بخواهیم و دنبال راه‌های جایگزین بگردیم."),
                ("🧭 رئیس شورا", "جمع‌بندی: هدف را دقیق کن، یک قدم کوچک برای امروز انتخاب کن و نتیجه را ثبت کن.")
            ]
            for name, answer in roles:
                with st.expander(name, expanded=True):
                    st.write(answer)
            st.caption("یادآوری: پاسخ‌ها در این نسخه نمونه و از پیش تعریف‌شده‌اند، نه خروجی مدل زنده.")
        else:
            st.warning("اول موضوع جلسه را بنویس.")

with tabs[1]:
    st.subheader("اتاق ترید")
    st.warning("این بخش آموزشی است و سیگنال خرید یا فروش ارائه نمی‌کند.")
    st.write("چک‌لیست تحلیل:")
    st.checkbox("روند کلی بازار را بررسی کردم")
    st.checkbox("سناریوی صعودی و نزولی را نوشتم")
    st.checkbox("حداکثر ریسک معامله را مشخص کردم")
    st.checkbox("برای معامله دلیل و برنامه خروج دارم")
    st.text_area("یادداشت تحلیل بازار", placeholder="نماد، تایم‌فریم، سناریوها و ریسک‌ها...")

with tabs[2]:
    st.subheader("دفتر شخصی")
    note = st.text_area("هر چیزی که دوست داری بنویس", height=150)
    if st.button("ذخیره یادداشت"):
        if note.strip():
            save_note(note.strip())
            st.success("یادداشت ذخیره شد.")
    for created, body in get_notes():
        with st.expander(f"یادداشت - {created}"):
            st.write(body)

with tabs[3]:
    st.subheader("برنامه‌ها و پیگیری")
    task = st.text_input("کار جدید")
    if st.button("اضافه کردن کار"):
        if task.strip():
            add_task(task.strip())
            st.success("کار اضافه شد.")
    for task_id, title, done in get_tasks():
        checked = st.checkbox(title, value=bool(done), key=f"task_{task_id}")
        if checked != bool(done):
            set_done(task_id, checked)

st.divider()
st.caption("AI TEAM • نسخه اولیه | اطلاعات حساس یا کلیدهای API را در مخزن عمومی GitHub قرار نده.")
