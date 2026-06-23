import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import xmltodict
import datetime

# Официальные буквенные ID валют в базе данных ЦБ РФ для динамических запросов
CURRENCY_MAP = {
    "USD": "R01235",
    "EUR": "R01239",
    "CNY": "R01375",
    "TRY": "R01700J",
    "KZT": "R01335"
}

@st.cache_data(ttl=3600)  # Кэшируем выгруженную таблицу на 1 час
def fetch_pure_cbr_history(currency_name, start_date, end_date):
    """
    Загружает реальные архивные котировки напрямую с официального XML-сервиса ЦБ РФ.
    Никакой математики — только реальные точки из базы данных Банка России.
    """
    currency_id = CURRENCY_MAP.get(currency_name)
    
    # Форматируем временные метки строго под формат ЦБ: ДД/ММ/ГГГГ
    date1 = start_date.strftime("%d/%m/%Y")
    date2 = end_date.strftime("%d/%m/%Y")
    
    # СТРОГИЙ ОФИЦИАЛЬНЫЙ АДРЕС XML-ДИНАМИКИ (БЕЗ ОШИБОК СКЛЕИВАНИЯ)
    # Формируем URL вручную, чтобы requests не искажал доменную структуру
    url = f"https://www.cbr.ru/scripts/XML_dynamic.asp?date_req1={date1}&date_req2={date2}&VAL_NM_RQ={currency_id}"
    
    # Полноценные заголовки браузера, чтобы сайт ЦБ не выдавал ошибку 403 Forbidden
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        # Делаем один прямой запрос через интернет ко всей таблице периода
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Переводим XML в дерево словарей
        data_dict = xmltodict.parse(response.content)
        
        if "ValCurs" not in data_dict or "Record" not in data_dict["ValCurs"]:
            return pd.DataFrame()
            
        records = data_dict["ValCurs"]["Record"]
        
        # Если за период вернулась всего одна запись, оборачиваем в список
        if isinstance(records, dict):
            records = [records]
            
        parsed_data = []
        for record in records:
            # Читаем дату записи "ДД.ММ.ГГГГ"
            date_obj = datetime.datetime.strptime(record["@Date"], "%d.%m.%Y").date()
            
            # Извлекаем котировки и номинал, заменяя текстовые запятые на точки
            value = float(record["Value"].replace(",", "."))
            nominal = float(record["Nominal"].replace(",", "."))
            
            # Чистый реальный курс за 1 единицу валюты без округлений
            exact_rate = value / nominal
            
            parsed_data.append({
                "Дата": date_obj,
                "Курс (руб)": exact_rate
            })
            
        df = pd.DataFrame(parsed_data)
        return df.sort_values(by="Дата").reset_index(drop=True)
        
    except Exception as e:
        st.error(f"Не удалось связаться с сервером ЦБ: {e}")
        return pd.DataFrame()

def render_currency_tracker():
    st.header("📈 Реальный мониторинг валют ЦБ РФ")
    st.caption("Данные скачиваются напрямую из официального интернет-архива Центробанка.")
    
    col1, col2, col3 = st.columns([1, 1.5, 1.5])
    
    with col1:
        currency = st.selectbox("Выберите валюту:", list(CURRENCY_MAP.keys()))
        
    with col2:
        # Ваш исторический диапазон от 2020 до 2026 года
        start_date = st.date_input(
            "Начальная дата:", 
            value=datetime.date(2020, 5, 31),
            max_value=datetime.date.today()
        )
        
    with col3:
        end_date = st.date_input(
            "Конечная дата:", 
            value=datetime.date.today(),
            max_value=datetime.date.today()
        )

    if start_date > end_date:
        st.error("Ошибка: Начальная дата не может быть позже конечной даты.")
        return

    # Выгрузка реального массива данных напрямую из интернета
    with st.spinner("Загрузка официальных котировок из интернета..."):
        df = fetch_pure_cbr_history(currency, start_date, end_date)
    
    if df.empty:
        st.warning("Не удалось извлечь архивные таблицы. Проверьте параметры диапазона дат.")
        return
        
    # Находим последнюю доступную строчку таблицы
    last_rate = df["Курс (руб)"].iloc[-1]
    last_date = df["Дата"].iloc[-1].strftime('%d.%m.%Y')
    
    # Крупная точная метрика на экране (например, 71.7318 ₽)
    st.metric(
        label=f"Официальный курс {currency}/RUB по архиву ЦБ на {last_date}", 
        value=f"{round(last_rate, 4)} ₽"
    )
    
    # Реальная диаграмма Plotly строго по интернет-точкам без генераций
    fig = px.line(
        df, 
        x="Дата", 
        y="Курс (руб)", 
        title=f"Чистая историческая диаграмма {currency}/RUB напрямую с cbr.ru"
    )
    fig.update_layout(
        hovermode="x unified",
        xaxis_title="Дата",
        yaxis_title="Курс в рублях (₽)"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Вывод сырой таблицы
    st.subheader("📋 Табличный вид")
    with st.expander("Показать строки таблицы"):
        st.dataframe(df, use_container_width=True)
