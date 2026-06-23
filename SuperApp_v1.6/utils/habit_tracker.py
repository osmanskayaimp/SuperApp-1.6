import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, date

HABITS_FILE = "utils_habits_data.json"

def load_habits():
    if os.path.exists(HABITS_FILE):
        with open(HABITS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_habits(data):
    with open(HABITS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def calculate_streaks(history):
    """Вычисляет текущую и лучшую серии (дни подряд без пропусков)"""
    if not history:
        return 0, 0
        
    # Превращаем строки в даты и берем только выполненные ('done')
    done_dates = sorted([datetime.strptime(d, "%Y-%m-%d").date() for d, status in history.items() if status == "done"])
    if not done_dates:
        return 0, 0
        
    # Считаем лучшую серию
    max_streak = 0
    current_streak = 0
    prev_date = None
    
    for d in done_dates:
        if prev_date is None:
            current_streak = 1
        elif (d - prev_date).days == 1:
            current_streak += 1
        elif (d - prev_date).days > 1:
            if current_streak > max_streak:
                max_streak = current_streak
            current_streak = 1
        prev_date = d
    if current_streak > max_streak:
        max_streak = current_streak
        
    # Считаем текущую серию (актуальна, если отметка была сегодня или вчера)
    today = date.today()
    curr_streak = 0
    check_date = today
    
    if str(check_date) not in history or history[str(check_date)] != "done":
        check_date -= pd.Timedelta(days=1)
        
    while str(check_date) in history and history[str(check_date)] == "done":
        curr_streak += 1
        check_date -= pd.Timedelta(days=1)
        
    return curr_streak, max_streak

def render_habit_tracker():
    st.header("🎯 Трекер привычек")
    st.write("Формируйте полезные привычки и отслеживайте свои серии без пропусков.")
    
    habits = load_habits()
    today_str = str(date.today())
    
    # Левая колонка: Управление привычками, правая: Отметки и аналитика
    col_manage, col_track = st.columns([1.2, 1.8])
    
    with col_manage:
        st.subheader("🛠️ Управление")
        
        # Создание привычки
        new_habit = st.text_input("Новая привычка:", placeholder="Например: Чтение 30 мин")
        if st.button("➕ Создать"):
            if new_habit.strip() and new_habit not in habits:
                habits[new_habit] = {"created_at": today_str, "history": {}}
                save_habits(habits)
                st.success("Привычка добавлена!")
                st.experimental_rerun()
                
        if habits:
            st.markdown("---")
            edit_habit = st.selectbox("Редактировать / Удалить:", list(habits.keys()))
            
            # Редактирование
            new_name = st.text_input("Новое название:", value=edit_habit)
            if st.button("✏️ Сохранить название"):
                if new_name.strip() and new_name != edit_habit:
                    habits[new_name] = habits.pop(edit_habit)
                    save_habits(habits)
                    st.success("Название обновлено!")
                    st.experimental_rerun()
                    
            # Удаление
            if st.button("🗑️ Удалить привычку", type="primary"):
                del habits[edit_habit]
                save_habits(habits)
                st.warning("Привычка удалена.")
                st.experimental_rerun()
                
        st.markdown("---")
        st.subheader("📂 Экспорт и импорт")
        # Экспорт
        json_str = json.dumps(habits, ensure_ascii=False, indent=4)
        st.download_button("📥 Экспортировать в JSON", data=json_str, file_name="habits_backup.json", mime="application/json")
        
        # Импорт
        uploaded_file = st.file_uploader("Импортировать резервную копию:", type="json")
        if uploaded_file is not None:
            if st.button("📤 Применить импорт"):
                try:
                    imported_data = json.load(uploaded_file)
                    save_habits(imported_data)
                    st.success("Данные успешно импортированы!")
                    st.experimental_rerun()
                except Exception as e:
                    st.error(f"Ошибка чтения файла: {e}")

    with col_track:
        st.subheader("🗓️ Ежедневные отметки на сегодня")
        if not habits:
            st.info("Создайте свою первую привычку слева, чтобы начать трекинг.")
            return
            
        for name, info in habits.items():
            history = info["history"]
            curr_streak, max_streak = calculate_streaks(history)
            
            st.markdown(f"### **{name}**")
            st.caption(f"🔥 Текущая серия: **{curr_streak} дн.** | 🏆 Лучшая серия: **{max_streak} дн.**")
            
            # Проверка отметки на сегодня
            if today_str in history:
                status = "выполнено ✅" if history[today_str] == "done" else "пропущено ❌"
                st.info(f"Сегодня уже отмечено как: **{status}**")
            else:
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("Выполнено", key=f"done_{name}"):
                        history[today_str] = "done"
                        save_habits(habits)
                        st.experimental_rerun()
                with c2:
                    if st.button("Пропустить", key=f"skip_{name}"):
                        history[today_str] = "skipped"
                        save_habits(habits)
                        st.experimental_rerun()
                        
            # Визуализация истории (Задание 1)
            if history:
                with st.expander("Посмотреть историю выполнения"):
                    df_hist = pd.DataFrame(list(history.items()), columns=["Дата", "Статус"])
                    df_hist["Статус"] = df_hist["Статус"].map({"done": "✅ Выполнено", "skipped": "❌ Пропущено"})
                    st.dataframe(df_hist.sort_values(by="Дата", ascending=False), use_container_width=True)
            st.markdown("---")
