import streamlit as st
from currency_tracker import render_currency_tracker
from budget_manager import render_budget_manager
from habit_tracker import render_habit_tracker
from schedule_manager import render_schedule_manager
# КРИТИЧЕСКИЙ ИМПОРТ: Подключаем вашу новую 5-ю утилиту
from safekeep_manager import render_safekeep_manager  

def main():
    st.set_page_config(page_title="SuperApp Комбайн", layout="wide")
    st.sidebar.title("🚀 SuperApp Навигация")
    
    # Карта полностью готовых 5 независимых утилит
    apps = {
        "1. Мониторинг валют ЦБ": render_currency_tracker,
        "2. Капитал-Трекер (Бюджет)": render_budget_manager,
        "3. Трекер привычек": render_habit_tracker,
        "4. Расписание занятий": render_schedule_manager,
        "5. SafeKeep (Сейф паролей)": render_safekeep_manager  # Заменили заглушку на реальную функцию
    }
    
    selection = st.sidebar.radio("Выберите утилиту:", list(apps.keys()))
    apps[selection]()

if __name__ == "__main__":
    main()
