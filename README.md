# Моделирование парикмахерской (Barbershop-simulation)

Коротко: репозиторий содержит скрипты для имитационного моделирования СМО с ограниченной очередью, сбором статистики, построением графиков и простым UI на Streamlit.

## Содержание
- `barbershop_sim.py` — модель и функция `simulate_avg`.
- `run_lab.py` — полный прогон всех экспериментов (K=1..5, N=0..10, P={0.1..0.5}), сохранение `out/results.csv`, построение графиков в `out/plots/` и отчёта `out/saturation_report.txt`.
- `plot_results.py` — вспомогательные функции для построения графиков.
- `ui.py` — Streamlit-интерфейс для просмотра таблицы и графиков.
- `requirements.txt` — зависимости (pandas, matplotlib, streamlit и т.д.).

## Установка
```bash
cd /home/hekemi/malsh/Barbershop-simulation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Быстрый запуск экспериментов
Запуск полного набора экспериментов и построение графиков:
```bash
python3 run_lab.py
```
По умолчанию: T=480, service_time=15, runs=30. Результаты будут в `out/`:
- `out/results.csv` — таблица усреднённых результатов,
- `out/plots/` — PNG графики,
- `out/saturation_report.txt` — краткая оценка насыщения системы.

Можно изменить параметры:
```bash
python3 run_lab.py --runs 30 --t 480 --service-time 15 --outdir out
```

## Просмотр данных через Web‑UI
Запустить Streamlit UI для интерактивного просмотра и скачивания отфильтрованных данных:
```bash
streamlit run ui.py
```
Откроется локальная страница, где можно выбирать оси, метрики, фильтровать и просматривать PNG из `out/plots/`.

## Альтернативы
Если нужен только генератор CSV (без полного набора графиков), можно использовать:
```bash
python3 barbershop_sim.py --runs 30 --t 480 --service-time 15 --output results.csv
python3 plot_results.py --csv results.csv --outdir plots
```

## Формат выходных данных
CSV содержит столбцы:
K, N, P, runs, T, t, Q, Qloss, rho, L, loss_rate

Интерпретация:
- Q — среднее число обслуженных клиентов;
- Qloss — среднее число потерянных клиентов;
- rho — средняя загрузка мастеров (доля времени);
- L — средняя длина очереди;
- loss_rate — Qloss / (Q + Qloss).

## Что дальше
- Можно менять критерии насыщения в `run_lab.py`.
- Для отчёта/выписки графиков используйте PNG из `out/plots/` и таблицу `out/results.csv`.

Конец.