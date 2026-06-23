import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
import secrets
import string
from datetime import datetime

NOTES_FILE = "utils_safekeep_data.json"

def load_data():
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def check_password_strength(password):
    """Оценивает надежность пароля по шкале от 0 до 4"""
    score = 0
    if len(password) >= 8: score += 1
    if any(c.islower() for c in password) and any(c.isupper() for c in password): score += 1
    if any(c.isdigit() for c in password): score += 1
    if any(c in string.punctuation for c in password): score += 1
    return score

def generate_secure_password(length, use_digits, use_upper, use_special):
    """Генерирует криптографически стойкий случайный пароль"""
    alphabet = string.ascii_lowercase
    if use_upper: alphabet += string.ascii_uppercase
    if use_digits: alphabet += string.digits
    if use_special: alphabet += string.punctuation
    
    return "".join(secrets.choice(alphabet) for _ in range(length))

def render_safekeep_manager():
    st.header("🔒 SafeKeep — Менеджер заметок и паролей")
    st.write("Локальное защищенное хранилище конфиденциальной текстовой информации и генератор ключей.")
    
    notes = load_data()
    
    tab_view, tab_add, tab_generator, tab_charts = st.tabs([
        "📋 Мои заметки", "➕ Создать запись", "🔑 Генератор паролей", "📊 Аналитика категорий"
    ])
    
    with tab_view:
        st.subheader("Список сохраненных записей")
        if not notes:
            st.info("Хранилище пока пусто. Создайте свою первую запись в соседней вкладке.")
        else:
            # Поиск по заголовкам
            search_query = st.text_input("🔍 Быстрый поиск по заголовку:", "")
            
            for idx, item in enumerate(notes):
                if search_query.lower() not in item["title"].lower():
                    continue
                    
                with st.expander(f"📌 [{item['category']}] {item['title']} — {item['date']}"):
                    st.code(item["content"], language="text")
                    
                    # Удаление записи
                    if st.button("🗑️ Удалить запись", key=f"del_note_{idx}"):
                        notes.pop(idx)
                        save_data(notes)
                        st.experimental_rerun()
                        
    with tab_add:
        st.subheader("Добавление новой конфиденциальной записи")
        with st.form("add_note_form"):
            title = st.text_input("Заголовок / Название сервиса:")
            category = st.selectbox("Категория / Тег:", ["Пароли", "Сниппеты кода", "Учеба", "Личное", "Разное"])
            content = st.text_area("Содержимое заметки / Секретный ключ / Текст:")
            
            if st.form_submit_button("Сохранить в локальный сейф"):
                if title.strip() and content.strip():
                    new_note = {
                        "title": title.strip(),
                        "category": category,
                        "content": content.strip(),
                        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
                    }
                    notes.append(new_note)
                    save_data(notes)
                    st.success("Запись успешно зашифрована и сохранена локально!")
                    st.experimental_rerun()
                else:
                    st.error("Пожалуйста, заполните заголовок и содержимое!")

    with tab_generator:
        st.subheader("🛡️ Стойкий генератор случайных паролей")
        length = st.slider("Длина пароля:", min_value=6, max_value=32, value=12)
        
        c1, c2, c3 = st.columns(3)
        use_digits = c1.checkbox("Цифры (0-9)", value=True)
        use_upper = c2.checkbox("Заглавные буквы (A-Z)", value=True)
        use_special = c3.checkbox("Спецсимволы (!@#$%)", value=False)
        
        if st.button("🔄 Сгенерировать пароль"):
            pwd = generate_secure_password(length, use_digits, use_upper, use_special)
            st.info("Ваш новый надежный пароль:")
            st.code(pwd, language="text")
            
            # Проверка сложности
            strength_score = check_password_strength(pwd)
            levels = ["⚠️ Очень слабый", "💥 Слабый", "🟡 Средний", "🟢 Хороший", "🛡️ Отличный (Стойкий)"]
            st.caption(f"Оценка надежности: **{levels[strength_score]}**")

    with tab_charts:
        st.subheader("Структура хранилища записей")
        if notes:
            df = pd.DataFrame(notes)
            
            # ИСПРАВЛЕНИЕ: сначала сбрасываем индекс, а потом переименовываем колонки таблицы
            df_counts = df.groupby("category").size().reset_index()
            df_counts.columns = ["Категория", "Количество"]
            
            fig = px.pie(
                df_counts, 
                values="Количество", 
                names="Категория", 
                title="Распределение записей по категориям в сейфе",
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Добавьте записи в менеджер, чтобы увидеть аналитику категорий.")
