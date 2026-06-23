import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
from datetime import datetime, time

SCHEDULE_FILE = "utils_schedule_data.json"
DAYS_OF_WEEK = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]

class Lesson:
    # ИСПРАВЛЕНИЕ: изменили type__ на type, и добавили **kwargs для защиты от любых нестыковок
    def __init__(self, id, name, day, start_time, end_time, type, room, status="Ожидается", **kwargs):
        self.id = id
        self.name = name
        self.day = day
        self.start_time = start_time
        self.end_time = end_time
        self.type = type              # Лекция / Практика / Лабораторная
        self.room = room
        self.status = status

    def to_dict(self):
        return self.__dict__


class Storage:
    @staticmethod
    def load():
        if os.path.exists(SCHEDULE_FILE):
            with open(SCHEDULE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    @staticmethod
    def save(data):
        with open(SCHEDULE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

class ScheduleEngine:
    def __init__(self):
        self.lessons_raw = Storage.load()
        self.lessons = [Lesson(**item) for item in self.lessons_raw]

    def add_lesson(self, name, day, start, end, type__, room):
        # Валидация корректности времени (Задание 2)
        t_start = datetime.strptime(start, "%H:%M").time()
        t_end = datetime.strptime(end, "%H:%M").time()
        if t_start >= t_end:
            return False, "Время начала не может быть позже или равно времени конца."

        # Валидация на пересечение пар (Задание 2)
        for les in self.lessons:
            if les.day == day:
                ls = datetime.strptime(les.start_time, "%H:%M").time()
                le = datetime.strptime(les.end_time, "%H:%M").time()
                if not (t_end <= ls or t_start >= le):
                    return False, f"Пересечение с парой '{les.name}' ({les.start_time}-{les.end_time})!"

        new_id = str(len(self.lessons) + 1)
        new_les = Lesson(new_id, name, day, start, end, type__, room)
        self.lessons.append(new_les)
        self.sync()
        return True, "Занятие успешно добавлено!"

    def delete_lesson(self, id__):
        self.lessons = [l for l in self.lessons if l.id != id__]
        self.sync()

    def update_status(self, id__, status):
        for l in self.lessons:
            if l.id == id__:
                l.status = status
                break
        self.sync()

    def sync(self):
        Storage.save([l.to_dict() for l in self.lessons])

def get_seconds_to_next_pair(engine):
    """Вычисляет оставшееся время до следующей ближайшей пары сегодня"""
    now = datetime.now()
    current_day_idx = now.weekday()
    current_day_name = DAYS_OF_WEEK[current_day_idx]
    current_time = now.time()

    today_lessons = [l for l in engine.lessons if l.day == current_day_name and l.status != "Отменено"]
    
    upcoming = []
    for l in today_lessons:
        lst = datetime.strptime(l.start_time, "%H:%M").time()
        if lst > current_time:
            upcoming.append((lst, l.name))

    if upcoming:
        upcoming.sort()
        next_time, next_name = upcoming[0]
        next_dt = datetime.combine(now.date(), next_time)
        delta = next_dt - now
        return int(delta.total_seconds()), next_name
    return None, None

def render_schedule_manager():
    engine = ScheduleEngine()
    
    # Автообновление UI каждые 10 секунд для таймера (Аналог QTimer, Задание 3)
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=10000, key="schedule_timer")

    st.header("📅 Менеджер расписания занятий")
    
    # Таймер обратного отсчета (Задание 3)
    seconds_left, next_pair_name = get_seconds_to_next_pair(engine)
    if seconds_left and next_pair_name:
        mins, secs = divmod(seconds_left, 60)
        hours, mins = divmod(mins, 60)
        st.warning(f"⏳ До следующей пары **«{next_pair_name}»** осталось: **{hours:02d}:{mins:02d}:{secs:02d}**")
    else:
        st.info("🏖️ На сегодня больше пар не запланировано.")

    tab_view, tab_add, tab_charts = st.tabs(["📋 Расписание на неделю", "➕ Добавить пару", "📊 Учебная нагрузка"])

    with tab_view:
        st.subheader("Сетка занятий")
        for day in DAYS_OF_WEEK:
            day_lessons = [l for l in engine.lessons if l.day == day]
            if day_lessons:
                with st.expander(f"📅 {day} ({len(day_lessons)} пар(ы))", expanded=True):
                    # Сортируем пары по времени начала
                    day_lessons.sort(key=lambda x: x.start_time)
                    for l in day_lessons:
                        c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
                        c1.markdown(f"**{l.start_time} - {l.end_time}** | {l.name} ({l.type})")
                        c2.caption(f"🚪 Ауд. {l.room} | Статус: **{l.status}**")
                        
                        # Изменение статуса занятий (Задание 2)
                        new_stat = c3.selectbox("Статус:", ["Ожидается", "Идет", "Завершено", "Отменено"], key=f"st_{l.id}", index=["Ожидается", "Идет", "Завершено", "Отменено"].index(l.status))
                        if new_stat != l.status:
                            engine.update_status(l.id, new_stat)
                            st.experimental_rerun()
                            
                        if c4.button("🗑️ Удалить", key=f"del_{l.id}"):
                            engine.delete_lesson(l.id)
                            st.experimental_rerun()

    with tab_add:
        st.subheader("Форма добавления новой пары")
        with st.form("add_lesson_form"):
            name = st.text_input("Название предмета:")
            day = st.selectbox("День недели:", DAYS_OF_WEEK)
            
            col_t1, col_t2 = st.columns(2)
            start_t = col_t1.text_input("Начало (например, 09:00):", value="09:00")
            end_t = col_t2.text_input("Конец (например, 10:30):", value="10:30")
            
            type_l = st.selectbox("Тип занятия:", ["Лекция", "Практика", "Лабораторная"])
            room = st.text_input("Аудитория:")
            
            if st.form_submit_button("Внести в расписание"):
                if name.strip() and room.strip():
                    success, msg = engine.add_lesson(name, day, start_t, end_t, type_l, room)
                    if success:
                        st.success(msg)
                        st.experimental_rerun()
                    else:
                        st.error(msg)
                else:
                    st.error("Заполните все текстовые поля формы!")

    with tab_charts:
        st.subheader("Графическое отображение учебной нагрузки (Задание 4)")
        if engine.lessons:
            df = pd.DataFrame([l.to_dict() for l in engine.lessons])
            
            # Считаем нагрузку в штуках занятий по дням недели
            df_counts = df.groupby("day").size().reindex(DAYS_OF_WEEK).fillna(0).reset_index()
            df_counts.columns = ["День недели", "Количество пар"]
            
            fig = px.bar(df_counts, x="День недели", y="Количество пар", color="День недели", title="Количество учебных пар по дням недели")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Добавьте занятия в расписание, чтобы увидеть график распределения нагрузки.")
