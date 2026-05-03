# Моделирование работы парикмахерской на Python

## Установка
```bash
cd /home/hekemi/malsh/Barbershop-simulation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск моделирования
```bash
python3 barbershop_sim.py --runs 30 --t 480 --service-time 15 --output results.csv
```

## Построение графиков
```bash
python3 plot_results.py --csv results.csv --outdir plots
```

## Что считается
- `Q` — среднее число обслуженных клиентов
- `Qloss` — среднее число потерянных клиентов
- `rho` — средняя загрузка мастеров
- `L` — средняя длина очереди
- `loss_rate = Qloss / (Q + Qloss)`