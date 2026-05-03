from pathlib import Path
import argparse
import statistics

import pandas as pd

from barbershop_sim import simulate_avg
from plot_results import plot_line


PS = [0.1, 0.2, 0.3, 0.4, 0.5]


def rel_gain(prev_val, next_val):
    base = max(abs(prev_val), 1e-9)
    return (next_val - prev_val) / base


def detect_saturation(xs, ys, threshold=0.05, consecutive=2):
    """
    Сатурация считается достигнутой, если прирост метрики
    меньше threshold на consecutive шагах подряд.
    """
    streak = 0
    for i in range(len(ys) - 1):
        gain = rel_gain(ys[i], ys[i + 1])
        if gain < threshold:
            streak += 1
            if streak >= consecutive:
                return xs[i - consecutive + 2]
        else:
            streak = 0
    return None


def summarize(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return "не достигнуто в диапазоне"
    return f"min={min(vals)}, median={statistics.median(vals)}, max={max(vals)}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--t", type=int, default=480)
    parser.add_argument("--service-time", type=int, default=15)
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--outdir", default="out")
    args = parser.parse_args()

    outdir = Path(args.outdir)
    plots_dir = outdir / "plots"
    outdir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for k in range(1, 6):
        for n in range(0, 11):
            for p in PS:
                # Используем уже готовую логику моделирования
                # разные последовательности задаются через seed
                m = simulate_avg(k, n, p, args.t, args.service_time, args.runs)
                rows.append({
                    "K": k,
                    "N": n,
                    "P": p,
                    "runs": args.runs,
                    "T": args.t,
                    "t": args.service_time,
                    "Q": m["Q"],
                    "Qloss": m["Qloss"],
                    "rho": m["rho"],
                    "L": m["L"],
                    "loss_rate": m["Qloss"] / (m["Q"] + m["Qloss"]) if (m["Q"] + m["Qloss"]) > 0 else 0.0,
                })

    df = pd.DataFrame(rows)
    csv_path = outdir / "results.csv"
    df.to_csv(csv_path, index=False)

    # Графики Q, L, loss_rate
    for n in [0, 5, 10]:
        for p in [0.1, 0.3, 0.5]:
            sub = df[(df["N"] == n) & (df["P"] == p)]
            plot_line(sub, "K", "Q", f"Q vs K (N={n}, P={p})", plots_dir / f"Q_vs_K_N{n}_P{p}.png")
            plot_line(sub, "K", "L", f"L vs K (N={n}, P={p})", plots_dir / f"L_vs_K_N{n}_P{p}.png")
            plot_line(sub, "K", "loss_rate", f"Loss rate vs K (N={n}, P={p})", plots_dir / f"loss_vs_K_N{n}_P{p}.png")

    for k in [1, 3, 5]:
        for p in [0.1, 0.3, 0.5]:
            sub = df[(df["K"] == k) & (df["P"] == p)]
            plot_line(sub, "N", "Q", f"Q vs N (K={k}, P={p})", plots_dir / f"Q_vs_N_K{k}_P{p}.png")
            plot_line(sub, "N", "L", f"L vs N (K={k}, P={p})", plots_dir / f"L_vs_N_K{k}_P{p}.png")
            plot_line(sub, "N", "loss_rate", f"Loss rate vs N (K={k}, P={p})", plots_dir / f"loss_vs_N_K{k}_P{p}.png")

    for k in [1, 3, 5]:
        for n in [0, 5, 10]:
            sub = df[(df["K"] == k) & (df["N"] == n)]
            plot_line(sub, "P", "Q", f"Q vs P (K={k}, N={n})", plots_dir / f"Q_vs_P_K{k}_N{n}.png")
            plot_line(sub, "P", "L", f"L vs P (K={k}, N={n})", plots_dir / f"L_vs_P_K{k}_N{n}.png")
            plot_line(sub, "P", "loss_rate", f"Loss rate vs P (K={k}, N={n})", plots_dir / f"loss_vs_P_K{k}_N{n}.png")

    # Оценка насыщения
    report = []
    report.append("Оценка насыщения системы")
    report.append("Критерий: насыщение, если прирост Q < 5% на 2 шагах подряд.")
    report.append("")

    report.append("Сатурация по числу мастеров K при фиксированных N и P:")
    for p in PS:
        points = []
        for n in range(0, 11):
            sub = df[(df["N"] == n) & (df["P"] == p)].sort_values("K")
            sat_k = detect_saturation(sub["K"].tolist(), sub["Q"].tolist())
            points.append(sat_k)
        report.append(f"  P={p}: {summarize(points)}")

    report.append("")
    report.append("Сатурация по очереди N при фиксированных K и P:")
    for p in PS:
        points = []
        for k in range(1, 6):
            sub = df[(df["K"] == k) & (df["P"] == p)].sort_values("N")
            sat_n = detect_saturation(sub["N"].tolist(), sub["Q"].tolist())
            points.append(sat_n)
        report.append(f"  P={p}: {summarize(points)}")

    report.append("")
    report.append("Файлы:")
    report.append(f"  results: {csv_path}")
    report.append(f"  plots:   {plots_dir}")

    report_text = "\n".join(report)
    report_path = outdir / "saturation_report.txt"
    report_path.write_text(report_text, encoding="utf-8")

    print(report_text)
    print("\nГотово.")


if __name__ == "__main__":
    main()