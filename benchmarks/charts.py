"""Gráficas del benchmark (PNG para el reporte y las slides).

Lee los CSV de results/ y genera results/charts/*.png.
Se puede correr solo:  python benchmarks/charts.py
"""

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Paleta (validada para daltonismo) — un color por "entidad", siempre el mismo
INDEX = "#257de0"      # nuestro índice   (azul)
BRUTE = "#f47230"      # fuerza bruta      (naranja)
BASE = "#00b894"       # baseline Python   (aqua)
EXTRA = "#6a4ce2"      # 4a serie          (violeta)
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.titlecolor": TEXT,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "figure.dpi": 150,
    "lines.linewidth": 2, "axes.axisbelow": True, "lines.markersize": 6,
})


def read(results, name):
    with open(os.path.join(results, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _label_end(ax, x, y, text, color, dy=0):
    ax.annotate(text, (x, y), xytext=(6, dy), textcoords="offset points",
                va="center", fontsize=8.5, color=TEXT)
    ax.plot([x], [y], "o", color=color, markeredgecolor="white", markeredgewidth=1.5)


def chart_queries(results, out):
    rows = read(results, "queries.csv")
    kinds = ["CP exacto", "Rango de CP", "Prefijo de colonia"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, kind in zip(axes, kinds):
        rs = [r for r in rows if r["consulta"] == kind]
        n = [int(r["n"]) for r in rs]
        b = [float(r["fuerza_bruta_us"]) for r in rs]
        i = [float(r["indice_us"]) for r in rs]
        idx_name = rs[0]["indice"]
        ax.plot(n, b, "-o", color=BRUTE, label="Fuerza bruta", markeredgecolor="white")
        ax.plot(n, i, "-o", color=INDEX, label="Índice propio", markeredgecolor="white")
        if rs[0]["python_baseline_us"]:
            p = [float(r["python_baseline_us"]) for r in rs]
            ax.plot(n, p, "--", color=BASE, linewidth=1.5, label="Python (baseline)")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(f"{kind} — {idx_name}", loc="left")
        ax.set_xlabel("n (registros)")
        x_last = float(rs[-1]["aceleracion_x"])
        ax.annotate(f"x{x_last:,.0f}", (n[-1], (b[-1] * i[-1]) ** 0.5), xytext=(-4, 0),
                    textcoords="offset points", ha="right", va="center",
                    fontsize=10, fontweight="bold", color=TEXT)
    axes[0].set_ylabel("µs por consulta (escala log)")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.02))
    fig.suptitle("")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(out, "1_consultas_bruta_vs_indice.png"))
    plt.close(fig)


def chart_speedup(results, out):
    rows = read(results, "queries.csv")
    full = max(int(r["n"]) for r in rows)
    rs = [r for r in rows if int(r["n"]) == full]
    names = [f'{r["consulta"]}\n({r["indice"]})' for r in rs]
    vals = [float(r["aceleracion_x"]) for r in rs]
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    bars = ax.barh(names, vals, color=INDEX, height=0.55)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2, f"  x{v:,.0f}",
                va="center", fontsize=10, fontweight="bold", color=TEXT)
    ax.set_xscale("log")
    ax.invert_yaxis()
    ax.set_title(f"¿Cuántas veces más rápido que fuerza bruta? (n = {full:,})", loc="left")
    ax.set_xlabel("aceleración (escala log)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(1, max(vals) * 8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "2_aceleracion.png"))
    plt.close(fig)


def chart_sorting(results, out):
    """Misma gráfica que en clase (log-log, una línea por algoritmo), pero los
    puntos ESTIMADOS se dibujan punteados y huecos para no confundirlos."""
    rows = read(results, "sorting.csv")
    colores = {   # paleta fija: el color sigue al algoritmo, no a su posición
        "Bubble sort": "#f47230", "Selection sort": "#f2a600", "Insertion sort": "#ee7fac",
        "Merge sort": INDEX, "Heap sort": EXTRA, "sorted() Python (baseline)": BASE,
    }
    plt.figure(figsize=(8, 5))
    for nombre, color in colores.items():
        rs = [r for r in rows if r["algoritmo"] == nombre]
        if not rs:
            continue
        med = [(int(r["n"]), float(r["segundos"])) for r in rs if r["estimado"] == "no"]
        est = [(int(r["n"]), float(r["segundos"])) for r in rs if r["estimado"] == "sí"]
        base = "baseline" in nombre
        plt.plot([n for n, _ in med], [t for _, t in med], "--" if base else "-o", color=color,
                 label=nombre, markeredgecolor="white", linewidth=1.5 if base else 2)
        if est:
            xs = [med[-1][0]] + [n for n, _ in est]
            ys = [med[-1][1]] + [t for _, t in est]
            plt.plot(xs, ys, ":", color=color, linewidth=1.5)
            plt.plot(xs[1:], ys[1:], "o", markerfacecolor="white", markeredgecolor=color)
    plt.plot([], [], ":o", color=TEXT2, markerfacecolor="white", label="estimado (O(n²))")
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Tamaño de la lista (n registros)")
    plt.ylabel("Tiempo promedio (segundos, escala log)")
    plt.title("Ordenar por (municipio, colonia) vs. tamaño", loc="left")
    plt.legend(loc="upper left", fontsize=8.5)
    plt.grid(True, which="major")
    plt.tight_layout()
    plt.savefig(os.path.join(out, "3_ordenamiento.png"), dpi=150, bbox_inches="tight")
    plt.close()


def chart_trees(results, out):
    rows = [r for r in read(results, "bst_vs_avl.csv") if r["orden_entrada"] == "ordenado"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, field, title, ylabel in ((axes[0], "altura", "Altura del árbol (datos ordenados)", "niveles"),
                                     (axes[1], "construir_ms", "Tiempo de construcción (datos ordenados)", "ms")):
        for tree, color in (("BST", BRUTE), ("AVL", INDEX)):
            rs = [r for r in rows if r["arbol"] == tree]
            n = [int(r["n"]) for r in rs]
            v = [float(r[field]) for r in rs]
            ax.plot(n, v, "-o", color=color, label=tree, markeredgecolor="white")
            _label_end(ax, n[-1], v[-1], f"{tree}: {v[-1]:,.0f}", color)
        ax.set_title(title, loc="left")
        ax.set_xlabel("n (llaves)")
        ax.set_ylabel(ylabel)
        ax.margins(x=0.2)
    axes[0].legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "4_bst_vs_avl.png"))
    plt.close(fig)


def chart_lru(results, out):
    rows = read(results, "lru.csv")
    caps = [r["capacidad"] for r in rows]
    hit = [float(r["hit_rate_pct"]) for r in rows]
    us = [float(r["us_por_consulta"]) for r in rows]
    labels = ["sin caché" if c == "0" else c for c in caps]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    b = axes[0].bar(labels, hit, color=INDEX, width=0.6)
    for bar, v in zip(b, hit):
        axes[0].text(bar.get_x() + bar.get_width() / 2, v, f"{v:.0f}%", ha="center", va="bottom",
                     fontsize=9, color=TEXT)
    axes[0].set_title("Tasa de aciertos de la caché LRU", loc="left")
    axes[0].set_xlabel("capacidad (consultas guardadas)")
    axes[0].set_ylabel("% aciertos")
    axes[0].set_ylim(0, 100)
    b = axes[1].bar(labels, us, color=INDEX, width=0.6)
    for bar, v in zip(b, us):
        axes[1].text(bar.get_x() + bar.get_width() / 2, v, f"{v:,.0f}", ha="center", va="bottom",
                     fontsize=9, color=TEXT)
    axes[1].set_title("Tiempo promedio por consulta", loc="left")
    axes[1].set_xlabel("capacidad (consultas guardadas)")
    axes[1].set_ylabel("µs")
    for ax in axes:
        ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "5_cache_lru.png"))
    plt.close(fig)


def chart_memory(results, out):
    rows = read(results, "memory.csv")
    full = max(int(r["n"]) for r in rows)
    rs = [r for r in rows if int(r["n"]) == full]
    names = [r["indice"] for r in rs]
    mb = [float(r["MB"]) for r in rs]
    fig, ax = plt.subplots(figsize=(6.5, 3))
    bars = ax.barh(names, mb, color=INDEX, height=0.55)
    for bar, v in zip(bars, mb):
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2, f"  {v:,.1f} MB",
                va="center", fontsize=9.5, color=TEXT)
    ax.invert_yaxis()
    ax.set_title(f"Memoria de cada índice (n = {full:,})", loc="left")
    ax.set_xlabel("MB")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(mb) * 1.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "6_memoria.png"))
    plt.close(fig)


def make_all(results):
    out = os.path.join(results, "charts")
    os.makedirs(out, exist_ok=True)
    for fn in (chart_queries, chart_speedup, chart_sorting, chart_trees, chart_lru, chart_memory):
        fn(results, out)
    print(f"  -> gráficas en {out}")


if __name__ == "__main__":
    make_all(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results"))
