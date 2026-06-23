import sys
import streamlit.web.cli as stcli

if __name__ == "__main__":
    # Эмулируем запуск команды 'streamlit run utils/dashboard.py' через CLI
    sys.argv = ["streamlit", "run", "utils/dashboard.py"]
    sys.exit(stcli.main())
