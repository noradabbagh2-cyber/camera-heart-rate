"""Draw the two charts into charts/ and print the capacity-fade numbers."""
import sqlite3
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200,
})
BANDS = [  # label, SQL condition, color, label ink: cold is blue, mild is gray, warm is red
    ("Below 0 °C", "temp_c < 0", "#1757ac", "white"),
    ("0 to 10 °C", "temp_c >= 0 AND temp_c < 10", "#84b9f3", INK),
    ("10 to 20 °C", "temp_c >= 10 AND temp_c < 20", "#dcdcdc", INK),
    ("20 to 30 °C", "temp_c >= 20 AND temp_c < 30", "#f2a09b", INK),
    ("Above 30 °C", "temp_c >= 30", "#c23031", "white"),
]


def capacity_chart(conn):
    rows = conn.execute(
        "SELECT odometer_km, kwh FROM capacity WHERE car_id = 'TESLA1' ORDER BY read_date"
    ).fetchall()
    km, kwh = np.array(rows).T
    # Single readings jump around, so compare the median of the first and last 10.
    start, end = statistics.median(kwh[:10]), statistics.median(kwh[-10:])
    loss = 100 * (start - end) / start
    print(f"{len(rows)} readings over {km[-1] - km[0]:,.0f} km")
    print(f"Median of first 10: {start:.2f} kWh, last 10: {end:.2f} kWh, loss {loss:.1f}%")
    print(f"First reading {kwh[0]}, last reading {kwh[-1]}, "
          f"loss {100 * (kwh[0] - kwh[-1]) / kwh[0]:.1f}%")

    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.scatter(km, kwh, s=36, color="#257de0", edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_title(f"The Tesla's battery capacity fell about {loss:.1f}% over "
                 f"{km[-1] - km[0]:,.0f} km", loc="left", fontweight="bold")
    ax.set_xlabel("Odometer (km)")
    ax.set_ylabel("Capacity (kWh, axis starts at 46)")
    ax.set_ylim(46, 53)
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.tick_params(length=0)
    low = int(np.argmin(kwh))
    ax.annotate(f"Lowest reading: {kwh[low]:.1f} kWh", (km[low], kwh[low]),
                xytext=(-10, 0), textcoords="offset points", ha="right", va="center", color=MUTED)
    fig.savefig("charts/capacity_vs_odometer.png")


def temperature_chart(conn):
    columns = ", ".join(f"100.0 * SUM(CASE WHEN {c} THEN km ELSE 0 END) / SUM(km)" for _, c, _, _ in BANDS)
    rows = conn.execute(
        f"""SELECT model, COUNT(DISTINCT cars.car_id), SUM(km), {columns}
            FROM drives JOIN cars ON cars.car_id = drives.car_id
            WHERE temp_c IS NOT NULL GROUP BY model ORDER BY model"""
    ).fetchall()  # alphabetical, so the winter-only CUPRAs are drawn at the bottom
    fig, ax = plt.subplots(figsize=(8, 3.8))
    fig.subplots_adjust(left=0.19, right=0.96, top=0.82, bottom=0.15)
    names = []
    for y, (model, cars, km, *shares) in enumerate(rows):
        print(model, f"{km:,.0f} km", [round(s, 1) for s in shares])
        note = "\nNov to Apr only" if model == "CUPRA Born" else ""
        names.append(f"{model}\n{cars} car{'s' if cars > 1 else ''}, {km:,.0f} km{note}")
        left = 0
        for (label, _, color, ink), share in zip(BANDS, shares):
            ax.barh(y, share, left=left, height=0.5, color=color, edgecolor="white",
                    linewidth=1.5, label=label if y == 0 else None)
            if share >= 5:
                ax.text(left + share / 2, y, f"{share:.0f}%", ha="center", va="center", color=ink)
            left += share
    ax.set_yticks(range(len(rows)), names)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter("{x:.0f}%")
    ax.set_xlabel("Share of kilometers with a recorded temperature")
    ax.tick_params(length=0)
    ax.spines[["left", "bottom"]].set_visible(False)
    fig.suptitle("Share of driving in each temperature band", x=0.02, y=0.97, ha="left",
                 fontweight="bold", fontsize=12)
    fig.legend(loc="upper left", bbox_to_anchor=(0.01, 0.92), ncols=5, frameon=False, fontsize=9.5,
               handlelength=1, columnspacing=1.2)
    fig.savefig("charts/temperature_share.png")


if __name__ == "__main__":
    conn = sqlite3.connect("file:battery.db?mode=ro", uri=True)
    capacity_chart(conn)
    temperature_chart(conn)
