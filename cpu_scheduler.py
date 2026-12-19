"""
UYB207 - Isletim Sistemleri
CPU Zamanlama Algoritmalari Simulasyonu
Algoritmalar: FCFS, SJF (non-preemptive), Round Robin
Calistirma: python cpu_scheduler.py
"""
from collections import deque
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

PROCESSES = [
    {"pid": "P1", "arrival": 0, "burst": 5},
    {"pid": "P2", "arrival": 1, "burst": 3},
    {"pid": "P3", "arrival": 2, "burst": 8},
    {"pid": "P4", "arrival": 3, "burst": 2},
]
QUANTUM = 2

def metrics(processes, completion):
    rows = []
    for p in processes:
        turnaround = completion[p["pid"]] - p["arrival"]
        waiting = turnaround - p["burst"]
        rows.append({
            "pid": p["pid"], "waiting": waiting,
            "turnaround": turnaround, "completion": completion[p["pid"]]
        })
    return rows

def fcfs(processes):
    time, timeline, completion = 0, [], {}
    for p in sorted(processes, key=lambda x: (x["arrival"], x["pid"])):
        if time < p["arrival"]:
            timeline.append(("Idle", time, p["arrival"]))
            time = p["arrival"]
        start = time
        time += p["burst"]
        timeline.append((p["pid"], start, time))
        completion[p["pid"]] = time
    return timeline, metrics(processes, completion)

def sjf(processes):
    time, remaining = 0, processes[:]
    timeline, completion = [], {}
    while remaining:
        ready = [p for p in remaining if p["arrival"] <= time]
        if not ready:
            next_arrival = min(p["arrival"] for p in remaining)
            timeline.append(("Idle", time, next_arrival))
            time = next_arrival
            continue
        p = min(ready, key=lambda x: (x["burst"], x["arrival"], x["pid"]))
        start = time
        time += p["burst"]
        timeline.append((p["pid"], start, time))
        completion[p["pid"]] = time
        remaining.remove(p)
    return timeline, metrics(processes, completion)

def round_robin(processes, quantum=QUANTUM):
    ordered = sorted(processes, key=lambda x: (x["arrival"], x["pid"]))
    remaining = {p["pid"]: p["burst"] for p in ordered}
    completion, timeline = {}, []
    ready, time, i = deque(), 0, 0

    while i < len(ordered) or ready:
        if not ready and i < len(ordered) and time < ordered[i]["arrival"]:
            timeline.append(("Idle", time, ordered[i]["arrival"]))
            time = ordered[i]["arrival"]
        while i < len(ordered) and ordered[i]["arrival"] <= time:
            ready.append(ordered[i])
            i += 1
        if not ready:
            continue
        p = ready.popleft()
        run = min(quantum, remaining[p["pid"]])
        start = time
        time += run
        remaining[p["pid"]] -= run
        timeline.append((p["pid"], start, time))
        while i < len(ordered) and ordered[i]["arrival"] <= time:
            ready.append(ordered[i])
            i += 1
        if remaining[p["pid"]] > 0:
            ready.append(p)
        else:
            completion[p["pid"]] = time
    return timeline, metrics(processes, completion)

def draw_gantt(results, filename="gantt_chart.png"):
    fig, axes = plt.subplots(3, 1, figsize=(11, 5.7), constrained_layout=True)
    palette = {"P1": "#4e79a7", "P2": "#f28e2b", "P3": "#59a14f",
               "P4": "#e15759", "Idle": "#bab0ab"}
    for ax, (name, (timeline, rows)) in zip(axes, results.items()):
        for pid, start, end in timeline:
            ax.barh(0, end-start, left=start, height=0.55,
                    color=palette[pid], edgecolor="white")
            ax.text((start+end)/2, 0, pid, ha="center", va="center",
                    color="white" if pid != "Idle" else "black",
                    fontsize=8, fontweight="bold")
            ax.text(start, -0.43, str(start), ha="center", va="top", fontsize=7)
        if timeline:
            ax.text(timeline[-1][2], -0.43, str(timeline[-1][2]),
                    ha="center", va="top", fontsize=7)
        ax.set_title(name, loc="left", fontsize=10, fontweight="bold")
        ax.set_xlim(0, max(x[2] for x in timeline) + 1)
        ax.set_ylim(-0.65, 0.55)
        ax.set_yticks([])
        ax.set_xlabel("Zaman birimi", fontsize=8)
        ax.grid(axis="x", alpha=0.2)
        ax.spines[["left", "right", "top"]].set_visible(False)
    handles = [Patch(color=palette[k], label=k) for k in palette]
    fig.legend(handles=handles, loc="upper center", ncol=5,
               bbox_to_anchor=(0.5, 1.04), frameon=False)
    fig.suptitle("CPU Zamanlama Algoritmalari - Gantt Semalari", y=1.10,
                 fontsize=13, fontweight="bold")
    fig.savefig(filename, dpi=180, bbox_inches="tight")
    plt.close(fig)

def main():
    results = {
        "FCFS": fcfs(PROCESSES),
        "SJF (Kesmesiz)": sjf(PROCESSES),
        f"Round Robin (q={QUANTUM})": round_robin(PROCESSES),
    }
    print("CPU ZAMANLAMA SIMULASYONU")
    print("Surecler:", ", ".join(
        f'{p["pid"]}(gelis={p["arrival"]}, islem={p["burst"]})'
        for p in PROCESSES))
    for name, (timeline, rows) in results.items():
        print(f"\n{name}")
        print("Calisma sirasi:", " | ".join(
            f"{pid}[{start}-{end}]" for pid, start, end in timeline))
        print("PID  Bekleme  Donus  Tamamlanma")
        for r in rows:
            print(f'{r["pid"]:>3}  {r["waiting"]:>7}  '
                  f'{r["turnaround"]:>5}  {r["completion"]:>10}')
        print("Ortalama bekleme:", round(
            sum(r["waiting"] for r in rows)/len(rows), 2))
        print("Ortalama donus:", round(
            sum(r["turnaround"] for r in rows)/len(rows), 2))
    draw_gantt(results)
    print("\nGantt semasi gantt_chart.png dosyasina kaydedildi.")

if __name__ == "__main__":
    main()
