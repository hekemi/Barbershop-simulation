from collections import deque
import argparse
import csv
import random


def simulate_one(k: int, n: int, p: float, t: int, service_time: int, rng: random.Random):
    busy_until = [0] * k
    queue = deque()

    served = 0
    lost = 0
    queue_sum = 0
    busy_sum = 0

    def find_free_server(minute: int):
        for i, until in enumerate(busy_until):
            if until <= minute:
                return i
        return None

    def start_service(server_idx: int, minute: int):
        nonlocal served
        busy_until[server_idx] = minute + service_time
        served += 1

    for minute in range(t):
        while True:
            free_idx = find_free_server(minute)
            if free_idx is None or not queue:
                break
            queue.popleft()
            start_service(free_idx, minute)

        if rng.random() < p:
            free_idx = find_free_server(minute)
            if free_idx is not None:
                start_service(free_idx, minute)
            elif len(queue) < n:
                queue.append(minute)
            else:
                lost += 1

        busy_count = sum(1 for until in busy_until if until > minute)
        queue_sum += len(queue)
        busy_sum += busy_count

    rho = busy_sum / (k * t)
    l_avg = queue_sum / t

    return {
        "Q": float(served),
        "Qloss": float(lost),
        "rho": float(rho),
        "L": float(l_avg),
    }


def simulate_avg(k: int, n: int, p: float, t: int, service_time: int, runs: int):
    rng = random.Random()
    total = {"Q": 0.0, "Qloss": 0.0, "rho": 0.0, "L": 0.0}

    for _ in range(runs):
        m = simulate_one(k, n, p, t, service_time, rng)
        for key in total:
            total[key] += m[key]

    for key in total:
        total[key] /= runs

    return total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--t", type=int, default=480, help="Model time in minutes")
    parser.add_argument("--service-time", type=int, default=15, help="Service time in minutes")
    parser.add_argument("--runs", type=int, default=30, help="Number of runs per parameter set")
    parser.add_argument("--output", default="results.csv", help="Output CSV file")
    args = parser.parse_args()

    ps = [0.1, 0.2, 0.3, 0.4, 0.5]

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["K", "N", "P", "runs", "T", "t", "Q", "Qloss", "rho", "L", "loss_rate"],
        )
        writer.writeheader()

        for k in range(1, 6):
            for n in range(0, 11):
                for p in ps:
                    m = simulate_avg(k, n, p, args.t, args.service_time, args.runs)
                    loss_rate = m["Qloss"] / (m["Q"] + m["Qloss"]) if (m["Q"] + m["Qloss"]) > 0 else 0.0

                    writer.writerow({
                        "K": k,
                        "N": n,
                        "P": p,
                        "runs": args.runs,
                        "T": args.t,
                        "t": args.service_time,
                        "Q": round(m["Q"], 6),
                        "Qloss": round(m["Qloss"], 6),
                        "rho": round(m["rho"], 6),
                        "L": round(m["L"], 6),
                        "loss_rate": round(loss_rate, 6),
                    })

    print(f"Done. Results written to {args.output}")


if __name__ == "__main__":
    main()