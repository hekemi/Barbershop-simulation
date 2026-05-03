import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


# Универсальный график y(x) с усреднением по x
def plot_line(df, x, y, title, out_path):
    grouped = df.groupby(x, as_index=False)[y].mean()
    grouped = grouped.sort_values(x)

    plt.figure(figsize=(7, 4))
    plt.plot(grouped[x], grouped[y], marker="o")
    plt.grid(True, alpha=0.3)
    plt.title(title)
    plt.xlabel(x)
    plt.ylabel(y)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main():
    # Параметры CLI
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="results.csv")
    parser.add_argument("--outdir", default="plots")
    parser.add_argument("--fixed-k", type=int, default=3)
    parser.add_argument("--fixed-n", type=int, default=5)
    parser.add_argument("--fixed-p", type=float, default=0.3)
    args = parser.parse_args()

    # Загрузка результатов экспериментов
    df = pd.read_csv(args.csv)

    # Папка для картинок
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Q/L/loss_rate от K при фиксированных N и P
    df_kn = df[(df["N"] == args.fixed_n) & (df["P"] == args.fixed_p)]
    plot_line(df_kn, "K", "Q", f"Q vs K (N={args.fixed_n}, P={args.fixed_p})", outdir / "Q_vs_K.png")
    plot_line(df_kn, "K", "L", f"L vs K (N={args.fixed_n}, P={args.fixed_p})", outdir / "L_vs_K.png")
    plot_line(df_kn, "K", "loss_rate", f"Loss rate vs K (N={args.fixed_n}, P={args.fixed_p})", outdir / "loss_vs_K.png")

    # Q/L/loss_rate от N при фиксированных K и P
    df_n = df[(df["K"] == args.fixed_k) & (df["P"] == args.fixed_p)]
    plot_line(df_n, "N", "Q", f"Q vs N (K={args.fixed_k}, P={args.fixed_p})", outdir / "Q_vs_N.png")
    plot_line(df_n, "N", "L", f"L vs N (K={args.fixed_k}, P={args.fixed_p})", outdir / "L_vs_N.png")
    plot_line(df_n, "N", "loss_rate", f"Loss rate vs N (K={args.fixed_k}, P={args.fixed_p})", outdir / "loss_vs_N.png")

    # Q/L/loss_rate от P при фиксированных K и N
    df_p = df[(df["K"] == args.fixed_k) & (df["N"] == args.fixed_n)]
    plot_line(df_p, "P", "Q", f"Q vs P (K={args.fixed_k}, N={args.fixed_n})", outdir / "Q_vs_P.png")
    plot_line(df_p, "P", "L", f"L vs P (K={args.fixed_k}, N={args.fixed_n})", outdir / "L_vs_P.png")
    plot_line(df_p, "P", "loss_rate", f"Loss rate vs P (K={args.fixed_k}, N={args.fixed_n})", outdir / "loss_vs_P.png")

    print(f"Plots saved to {outdir}")


if __name__ == "__main__":
    main()