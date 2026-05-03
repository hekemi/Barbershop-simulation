from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st


st.set_page_config(page_title="Barbershop Lab UI", layout="wide")
st.title("Парикмахерская: просмотр результатов экспериментов")

# Пути по умолчанию
default_csv = Path("out/results.csv")
default_plots = Path("out/plots")

# Сайдбар: файлы
st.sidebar.header("Источник данных")
csv_path = Path(st.sidebar.text_input("CSV файл", str(default_csv)))
plots_dir = Path(st.sidebar.text_input("Папка с PNG", str(default_plots)))

if not csv_path.exists():
    st.error(f"Файл не найден: {csv_path}")
    st.info("Сначала запусти: python3 run_lab.py")
    st.stop()

df = pd.read_csv(csv_path)

st.subheader("Быстрый график из CSV")

col1, col2, col3 = st.columns(3)
with col1:
    x_axis = st.selectbox("Ось X", ["K", "N", "P"])
with col2:
    metric = st.selectbox("Метрика", ["Q", "Qloss", "rho", "L", "loss_rate"])
with col3:
    agg = st.selectbox("Агрегация", ["mean", "median"])

# Фильтры по оставшимся параметрам
fcol1, fcol2 = st.columns(2)
if x_axis == "K":
    with fcol1:
        n_val = st.selectbox("Фиксировать N", sorted(df["N"].unique()))
    with fcol2:
        p_val = st.selectbox("Фиксировать P", sorted(df["P"].unique()))
    sub = df[(df["N"] == n_val) & (df["P"] == p_val)]

elif x_axis == "N":
    with fcol1:
        k_val = st.selectbox("Фиксировать K", sorted(df["K"].unique()))
    with fcol2:
        p_val = st.selectbox("Фиксировать P", sorted(df["P"].unique()))
    sub = df[(df["K"] == k_val) & (df["P"] == p_val)]

else:  # x_axis == "P"
    with fcol1:
        k_val = st.selectbox("Фиксировать K", sorted(df["K"].unique()))
    with fcol2:
        n_val = st.selectbox("Фиксировать N", sorted(df["N"].unique()))
    sub = df[(df["K"] == k_val) & (df["N"] == n_val)]

# Группировка и построение
grouped = sub.groupby(x_axis, as_index=False)[metric].agg(agg).sort_values(x_axis) # type: ignore

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(grouped[x_axis], grouped[metric], marker="o")
ax.set_title(f"{metric} vs {x_axis}")
ax.set_xlabel(x_axis)
ax.set_ylabel(metric)
ax.grid(True, alpha=0.3)
st.pyplot(fig)

# Таблица
st.subheader("Таблица (фильтрованные данные)")
st.dataframe(sub.sort_values([x_axis]).reset_index(drop=True), use_container_width=True)

# Скачивание таблицы
st.download_button(
    label="Скачать фильтр как CSV",
    data=sub.to_csv(index=False).encode("utf-8"),
    file_name="filtered_results.csv",
    mime="text/csv",
)

st.divider()
st.subheader("Просмотр готовых PNG графиков")

if plots_dir.exists():
    png_files = sorted(plots_dir.glob("*.png"))
    if png_files:
        selected = st.selectbox("Выбери график", [p.name for p in png_files])
        st.image(str(plots_dir / selected), caption=selected, use_container_width=True)
    else:
        st.info(f"В папке {plots_dir} нет PNG.")
else:
    st.info(f"Папка не найдена: {plots_dir}")