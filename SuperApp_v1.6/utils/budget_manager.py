import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# Файлы для локального хранения данных (Задание 2)
TX_FILE = "utils_budget_transactions.csv"
GOALS_FILE = "utils_budget_goals.csv"

def init_storage():
    """Создает CSV файлы для хранения, если их еще нет"""
    if not os.path.exists(TX_FILE):
        pd.DataFrame(columns=["Дата", "Тип", "Категория", "Сумма"]).to_csv(TX_FILE, index=False)
    if not os.path.exists(GOALS_FILE):
        pd.DataFrame(columns=["Цель", "Нужно", "Накоплено"]).to_csv(GOALS_FILE, index=False)

def load_data(file_path):
    return pd.read_csv(file_path)

def save_data(df, file_path):
    df.to_csv(file_path, index=False)

def render_budget_manager():
    st.header("💰 Капитал-Трекер — Управление бюджетом и целями")
    init_storage()
    
    # Загружаем текущие данные
    df_tx = load_data(TX_FILE)
    df_goals = load_data(GOALS_FILE)
    
    # --- РАСЧЕТ ТЕКУЩЕГО БАЛАНСА (Задание 2) ---
    total_income = df_tx[df_tx["Тип"] == "Доход"]["Сумма"].sum()
    total_expense = df_tx[df_tx["Тип"] == "Расход"]["Сумма"].sum()
    current_balance = total_income - total_expense
    
    # Отображение баланса на видном месте
    st.metric(label="📊 Текущий баланс", value=f"{round(current_balance, 2)} ₽")
    
    # Блок ввода данных
    tab1, tab2, tab3 = st.tabs(["💵 Добавить транзакцию", "🎯 Цели накопления", "📈 Аналитика расходов"])
    
    with tab1:
        st.subheader("Добавление доходов и расходов")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            tx_type = st.selectbox("Тип операции:", ["Доход", "Расход"])
        with col2:
            # Динамические категории + возможность ввода своей (Задание 2)
            if tx_type == "Доход":
                categories = ["Стипендия", "Подработка", "Перевод", "Другое"]
            else:
                categories = ["Продукты", "Транспорт", "Кафе", "Жилье", "Развлечения"]
                
            # Поле для ввода кастомной категории
            custom_cat = st.text_input("Своя категория (оставьте пустым, если выбрали из списка):")
            category = custom_cat.strip() if custom_cat.strip() else st.selectbox("Категория:", categories)
        with col3:
            amount = st.number_input("Сумма (₽):", min_value=0.0, step=100.0)
            
        if st.button("Сохранить транзакцию"):
            if amount > 0:
                new_tx = pd.DataFrame([{
                    "Дата": datetime.today().strftime("%Y-%m-%d %H:%M"),
                    "Тип": tx_type,
                    "Категория": category,
                    "Сумма": amount
                }])
                df_tx = pd.concat([df_tx, new_tx], ignore_index=True)
                save_data(df_tx, TX_FILE)
                st.success("Транзакция успешно сохранена локально!")
                st.experimental_rerun()
            else:
                st.error("Сумма должна быть больше нуля.")
                
        # Список последних 10 транзакций (Задание 2)
        st.subheader("📋 Последние 10 транзакций")
        if not df_tx.empty:
            # Сортируем от новых к старым и берем 10 штук
            st.dataframe(df_tx.iloc[::-1].head(10), use_container_width=True)
        else:
            st.caption("Транзакций пока нет.")

    with tab2:
        st.subheader("🎯 Цели накоплений на крупные покупки")
        
        # Форма добавления цели
        with st.form("goal_form"):
            goal_name = st.text_input("Название цели (например, Ноутбук):")
            goal_target = st.number_input("Необходимая сумма (₽):", min_value=0.0, step=1000.0)
            goal_saved = st.number_input("Уже накоплено (₽):", min_value=0.0, step=1000.0)
            if st.form_submit_button("Создать цель"):
                if goal_name.strip() and goal_target > 0:
                    new_goal = pd.DataFrame([{"Цель": goal_name, "Нужно": goal_target, "Накоплено": goal_saved}])
                    df_goals = pd.concat([df_goals, new_goal], ignore_index=True)
                    save_data(df_goals, GOALS_FILE)
                    st.success("Цель создана!")
                    st.experimental_rerun()
                    
        # Отображение прогресса по целям
        if not df_goals.empty:
            for idx, row in df_goals.iterrows():
                progress = min(1.0, row["Накоплено"] / row["Нужно"])
                st.write(f"**{row['Цель']}**: {row['Накоплено']} ₽ из {row['Нужно']} ₽")
                st.progress(progress)
                
                # Кнопка для пополнения цели
                add_fund = st.number_input(f"Пополнить '{row['Цель']}' на (₽):", min_value=0.0, key=f"fund_{idx}")
                if st.button(f"Внести для {row['Цель']}", key=f"btn_{idx}"):
                    df_goals.loc[idx, "Накоплено"] += add_fund
                    save_data(df_goals, GOALS_FILE)
                    st.experimental_rerun()
                st.markdown("---")

    with tab3:
        st.subheader("📊 Аналитика структуры расходов")
        df_expenses = df_tx[df_tx["Тип"] == "Расход"]
        
        if not df_expenses.empty:
            # Группируем расходы по категориям
            df_pie = df_expenses.groupby("Категория")["Сумма"].sum().reset_index()
            
            # Визуализация круговой диаграммой (Задание 3)
            fig = px.pie(
                df_pie, 
                values="Сумма", 
                names="Категория", 
                title="Круговая диаграмма расходов по категориям за все время",
                hole=0.3
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Добавьте расходы во вкладке транзакций, чтобы построить диаграмму.")
