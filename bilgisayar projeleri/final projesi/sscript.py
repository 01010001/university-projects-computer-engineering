"""
================================================================================
Resource Utilization Analysis - Alibaba Cluster Trace 2018
================================================================================
Final Project - [Ders Adı]
Author      : [Öğrenci Adı]
Date        : 2025

VERİ SETİ İNDİRME TALİMATLARI:
  1. https://github.com/alibaba/clusterdata/tree/master/cluster-trace-v2018
     adresine gidin.
  2. README'deki linklerden aşağıdaki dosyaları indirin:
       - machine_usage.csv
       - container_meta.csv
       - container_usage.csv
       - batch_task.csv
       - batch_instance.csv
  3. İndirilen dosyaları bu script ile aynı dizinde
     'data/' adlı bir klasöre koyun.
  4. python analysis.py komutu ile çalıştırın.

Üretilen figürler 'figures/' klasörüne kaydedilir.
LaTeX makalesindeki [RESULT] alanlarını terminaldeki çıktı
ile doldurun.
================================================================================
"""

import os
import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

warnings.filterwarnings("ignore")
matplotlib.rcParams.update({
    "font.size": 11,
    "font.family": "serif",
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "legend.fontsize": 10,
    "figure.dpi": 150,
})

DATA_DIR = "data"
FIG_DIR  = "figures"
os.makedirs(FIG_DIR, exist_ok=True)

# ─────────────────────────────────────────────────────────────
# YARDIMCI FONKSİYONLAR
# ─────────────────────────────────────────────────────────────

def check_data_files():
    """Gerekli dosyaların varlığını kontrol eder."""
    required = [
        "machine_usage.csv",
        "container_meta.csv",
        "container_usage.csv",
        "batch_task.csv",
        "batch_instance.csv",
    ]
    missing = [f for f in required if not os.path.exists(os.path.join(DATA_DIR, f))]
    if missing:
        print("\n[HATA] Aşağıdaki veri dosyaları bulunamadı:")
        for f in missing:
            print(f"  → data/{f}")
        print("\nLütfen veri setini indirin:")
        print("  https://github.com/alibaba/clusterdata/tree/master/cluster-trace-v2018")
        print("  ve dosyaları 'data/' klasörüne koyun.\n")
        sys.exit(1)
    print("[✓] Tüm veri dosyaları mevcut.\n")


def read_csv_chunked(filepath, col_names, numeric_cols,
                     chunksize=100_000, sample_frac=1.0,
                     range_filter=None):
    """
    Büyük CSV dosyalarını chunk'lar halinde okur,
    sayısal dönüşüm, temizlik ve örnekleme uygular.

    Parametreler
    ------------
    filepath     : str  – dosya yolu
    col_names    : list – sütun isimleri (başlıksız dosyalar için)
    numeric_cols : list – sayısal dönüşüm yapılacak sütunlar
    chunksize    : int  – tek seferde okunacak satır sayısı
    sample_frac  : float– her chunk'tan alınacak örnekleme oranı
    range_filter : dict – {sütun: (min, max)} aralık filtresi
    """
    chunks = []
    for chunk in pd.read_csv(filepath, header=None, names=col_names,
                              chunksize=chunksize, low_memory=False):
        for col in numeric_cols:
            chunk[col] = pd.to_numeric(chunk[col], errors="coerce")
        chunk = chunk.dropna(subset=numeric_cols)

        if range_filter:
            for col, (lo, hi) in range_filter.items():
                chunk = chunk[(chunk[col] >= lo) & (chunk[col] <= hi)]

        if sample_frac < 1.0:
            chunk = chunk.sample(frac=sample_frac, random_state=42)

        chunks.append(chunk)

    return pd.concat(chunks, ignore_index=True)


# ─────────────────────────────────────────────────────────────
# VERİ YÜKLEME
# ─────────────────────────────────────────────────────────────

def load_machine_usage(sample_frac=0.10):
    path = os.path.join(DATA_DIR, "machine_usage.csv")
    print(f"  Yükleniyor: {path}  (örnekleme: {int(sample_frac*100)}%)")
    cols = ["machine_id", "time_stamp", "cpu_util_percent",
            "mem_util_percent", "mem_gps", "mkpi",
            "net_in", "net_out", "disk_io_percent"]
    df = read_csv_chunked(path, cols,
                          numeric_cols=["cpu_util_percent", "mem_util_percent"],
                          sample_frac=sample_frac,
                          range_filter={"cpu_util_percent": (0, 100),
                                        "mem_util_percent": (0, 100)})
    print(f"    → {len(df):,} kayıt, {df['machine_id'].nunique():,} makine")
    return df


def load_container_meta():
    path = os.path.join(DATA_DIR, "container_meta.csv")
    print(f"  Yükleniyor: {path}")
    cols = ["container_id", "machine_id", "time_stamp",
            "app_du", "status", "cpu_request", "cpu_limit", "mem_size"]
    df = read_csv_chunked(path, cols,
                          numeric_cols=["cpu_request", "cpu_limit"])
    df = df[df["cpu_limit"] > 0]
    print(f"    → {len(df):,} kayıt")
    return df


def load_container_usage(sample_frac=0.10):
    path = os.path.join(DATA_DIR, "container_usage.csv")
    print(f"  Yükleniyor: {path}  (örnekleme: {int(sample_frac*100)}%)")
    cols = ["container_id", "machine_id", "time_stamp",
            "cpu_util_percent", "mem_util_percent",
            "cpi", "mem_gps", "mpki", "net_in", "net_out", "disk_io_percent"]
    df = read_csv_chunked(path, cols,
                          numeric_cols=["cpu_util_percent", "mem_util_percent"],
                          sample_frac=sample_frac,
                          range_filter={"cpu_util_percent": (0, 100),
                                        "mem_util_percent": (0, 100)})
    print(f"    → {len(df):,} kayıt")
    return df


def load_batch_instance(sample_frac=0.20):
    path = os.path.join(DATA_DIR, "batch_instance.csv")
    print(f"  Yükleniyor: {path}  (örnekleme: {int(sample_frac*100)}%)")
    cols = ["instance_name", "task_name", "job_name", "machine_id",
            "status", "start_time", "end_time", "seq_no",
            "total_seq_no", "cpu_avg", "cpu_max", "mem_avg", "mem_max"]
    df = read_csv_chunked(path, cols,
                          numeric_cols=["cpu_avg", "mem_avg"],
                          sample_frac=sample_frac)
    df = df[df["cpu_avg"] > 0]
    print(f"    → {len(df):,} kayıt")
    return df


# ─────────────────────────────────────────────────────────────
# DENEY 1 – Makine Düzeyinde Kullanım
# ─────────────────────────────────────────────────────────────

def experiment1_machine_utilization(machine_df):
    print("\n" + "─"*55)
    print("DENEY 1: Makine Düzeyinde CPU ve Bellek Kullanımı")
    print("─"*55)

    cpu = machine_df["cpu_util_percent"]
    mem = machine_df["mem_util_percent"]

    stats = {}
    for name, series in [("CPU", cpu), ("Memory", mem)]:
        s = {
            "mean":   series.mean(),
            "median": series.median(),
            "std":    series.std(),
            "p10":    series.quantile(0.10),
            "p90":    series.quantile(0.90),
            "p99":    series.quantile(0.99),
        }
        stats[name] = s
        print(f"\n  {name} Utilization Statistics:")
        for k, v in s.items():
            print(f"    {k:8s} = {v:.2f}%")

    # ── Grafik ──────────────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    for ax, (name, series), color in zip(
        axes,
        [("CPU", cpu), ("Memory", mem)],
        ["steelblue", "darkorange"]
    ):
        sorted_vals = np.sort(series)
        cdf = np.arange(1, len(sorted_vals) + 1) / len(sorted_vals)

        ax.plot(sorted_vals, cdf, color=color, linewidth=2)
        ax.axvline(series.mean(), color="crimson", linestyle="--", linewidth=1.8,
                   label=f"Mean = {series.mean():.1f}%")
        ax.axvline(series.median(), color="green", linestyle=":", linewidth=1.8,
                   label=f"Median = {series.median():.1f}%")
        ax.set_xlabel(f"{name} Utilization (%)")
        ax.set_ylabel("Cumulative Probability")
        ax.set_title(f"CDF of Machine-Level {name} Utilization")
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 1)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "machine_utilization_cdf.pdf")
    plt.savefig(out, bbox_inches="tight")
    plt.savefig(out.replace(".pdf", ".png"), bbox_inches="tight", dpi=150)
    plt.close()
    print(f"\n  [✓] Kaydedildi: {out}")

    return stats


# ─────────────────────────────────────────────────────────────
# DENEY 2 – Aşırı Kaynak Tahsisi (Over-Provisioning)
# ─────────────────────────────────────────────────────────────

def experiment2_overprovisioning(container_meta_df, container_usage_df):
    print("\n" + "─"*55)
    print("DENEY 2: Aşırı Kaynak Tahsisi Analizi")
    print("─"*55)

    # Container başına ortalama CPU kullanımı
    avg_usage = (
        container_usage_df
        .groupby("container_id")["cpu_util_percent"]
        .mean()
        .reset_index()
        .rename(columns={"cpu_util_percent": "avg_cpu"})
    )

    merged = pd.merge(
        container_meta_df[["container_id", "cpu_limit"]].drop_duplicates("container_id"),
        avg_usage,
        on="container_id",
        how="inner"
    )
    merged = merged[merged["cpu_limit"] > 0]
    # Oran: gerçek kullanım / tahsis edilen limit
    merged["ratio"] = merged["avg_cpu"] / merged["cpu_limit"]
    # Aykırı değerleri çıkar (>5 oranı fiziksel olarak imkânsız)
    ratio = merged["ratio"].clip(0, 5)

    below_50 = (ratio < 0.5).mean() * 100
    below_25 = (ratio < 0.25).mean() * 100

    print(f"\n  Sonuçlar:")
    print(f"    CPU limitinin < 50%'sini kullanan container: {below_50:.1f}%")
    print(f"    CPU limitinin < 25%'ini kullanan container: {below_25:.1f}%")
    print(f"    Ortalama kullanım/limit oranı           : {ratio.mean():.3f}")
    print(f"    Medyan  kullanım/limit oranı            : {ratio.median():.3f}")

    # ── Grafik ──────────────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Histogram
    axes[0].hist(ratio, bins=60, color="steelblue",
                 edgecolor="white", linewidth=0.4, density=True)
    axes[0].axvline(1.0, color="crimson", linestyle="--", linewidth=2,
                    label="Usage = Limit (ratio = 1.0)")
    axes[0].axvline(ratio.median(), color="green", linestyle=":", linewidth=2,
                    label=f"Median = {ratio.median():.2f}")
    axes[0].set_xlabel("Actual CPU Usage / CPU Limit")
    axes[0].set_ylabel("Density")
    axes[0].set_title("Distribution of CPU Usage-to-Limit Ratio")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    axes[0].set_xlim(0, 3.5)

    # CDF
    sorted_ratio = np.sort(ratio)
    cdf = np.arange(1, len(sorted_ratio) + 1) / len(sorted_ratio)
    axes[1].plot(sorted_ratio, cdf, color="darkorange", linewidth=2)
    axes[1].axvline(1.0, color="crimson", linestyle="--", linewidth=2,
                    label="Ratio = 1.0")
    axes[1].fill_betweenx([0, 1], 0, 0.5, alpha=0.12, color="crimson",
                           label=f"{below_50:.0f}% use < 50% of limit")
    axes[1].set_xlabel("Actual CPU Usage / CPU Limit")
    axes[1].set_ylabel("Cumulative Probability")
    axes[1].set_title("CDF of CPU Usage-to-Limit Ratio")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    axes[1].set_xlim(0, 3.5)
    axes[1].set_ylim(0, 1)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "overprovisioning.pdf")
    plt.savefig(out, bbox_inches="tight")
    plt.savefig(out.replace(".pdf", ".png"), bbox_inches="tight", dpi=150)
    plt.close()
    print(f"  [✓] Kaydedildi: {out}")

    return {"below_50": below_50, "below_25": below_25,
            "mean_ratio": ratio.mean(), "median_ratio": ratio.median()}


# ─────────────────────────────────────────────────────────────
# DENEY 3 – Online Servisler vs Batch İşler
# ─────────────────────────────────────────────────────────────

def experiment3_workload_comparison(container_usage_df, batch_instance_df):
    print("\n" + "─"*55)
    print("DENEY 3: Online Servisler vs Batch İş Yükü Karşılaştırması")
    print("─"*55)

    online_cpu = container_usage_df["cpu_util_percent"].dropna()

    # Batch: cpu_avg değerlerini 0–100 aralığına normalize et
    batch_cpu = batch_instance_df["cpu_avg"].dropna()
    batch_cpu = batch_cpu[batch_cpu > 0]
    if batch_cpu.max() > 100:
        batch_cpu = (batch_cpu / batch_cpu.max()) * 100

    print(f"\n  Online Services  – Mean: {online_cpu.mean():.2f}%,  "
          f"Std: {online_cpu.std():.2f}%")
    print(f"  Batch Jobs       – Mean: {batch_cpu.mean():.2f}%,  "
          f"Std: {batch_cpu.std():.2f}%")

    # Örnekle (violin plot için)
    sample_size = min(5_000, len(online_cpu), len(batch_cpu))
    o_sample = online_cpu.sample(sample_size, random_state=42).values
    b_sample = batch_cpu.sample(sample_size, random_state=42).values

    # ── Grafik ──────────────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Violin Plot
    vp = axes[0].violinplot([o_sample, b_sample],
                             positions=[1, 2], showmedians=True, showextrema=True)
    for pc, color in zip(vp["bodies"], ["steelblue", "darkorange"]):
        pc.set_facecolor(color)
        pc.set_alpha(0.75)

    axes[0].set_xticks([1, 2])
    axes[0].set_xticklabels(["Online Services", "Batch Jobs"])
    axes[0].set_ylabel("CPU Utilization (%)")
    axes[0].set_title("CPU Utilization: Online Services vs. Batch Jobs")
    axes[0].grid(True, alpha=0.3, axis="y")
    legend_els = [Patch(facecolor="steelblue",   alpha=0.75, label="Online Services"),
                  Patch(facecolor="darkorange", alpha=0.75, label="Batch Jobs")]
    axes[0].legend(handles=legend_els)

    # CDF Karşılaştırması
    for data, label, color in [
        (online_cpu, "Online Services", "steelblue"),
        (batch_cpu,  "Batch Jobs",      "darkorange"),
    ]:
        sd = np.sort(data)
        axes[1].plot(sd, np.arange(1, len(sd)+1)/len(sd),
                     label=label, color=color, linewidth=2)

    axes[1].set_xlabel("CPU Utilization (%)")
    axes[1].set_ylabel("Cumulative Probability")
    axes[1].set_title("CDF Comparison: Online Services vs. Batch Jobs")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    axes[1].set_xlim(0, 100)
    axes[1].set_ylim(0, 1)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "workload_comparison.pdf")
    plt.savefig(out, bbox_inches="tight")
    plt.savefig(out.replace(".pdf", ".png"), bbox_inches="tight", dpi=150)
    plt.close()
    print(f"  [✓] Kaydedildi: {out}")

    return {
        "online_mean": online_cpu.mean(), "online_std": online_cpu.std(),
        "batch_mean":  batch_cpu.mean(),  "batch_std":  batch_cpu.std(),
    }


# ─────────────────────────────────────────────────────────────
# DENEY 4 – Container Yoğunluğu
# ─────────────────────────────────────────────────────────────

def experiment4_container_density(container_meta_df, machine_df):
    print("\n" + "─"*55)
    print("DENEY 4: Container Yoğunluğu ve Kaynak Verimliliği")
    print("─"*55)

    # En son zaman damgasındaki aktif container'lar
    if "time_stamp" in container_meta_df.columns:
        latest = container_meta_df["time_stamp"].max()
        active = container_meta_df[container_meta_df["time_stamp"] == latest]
    else:
        active = container_meta_df

    density = (
        active
        .groupby("machine_id")["container_id"]
        .nunique()
        .reset_index()
        .rename(columns={"container_id": "container_count"})
    )

    print(f"\n  Container yoğunluğu istatistikleri:")
    print(f"    Ortalama : {density['container_count'].mean():.1f}")
    print(f"    Medyan   : {density['container_count'].median():.0f}")
    print(f"    Maksimum : {density['container_count'].max():.0f}")
    print(f"    Std      : {density['container_count'].std():.1f}")

    # Makine kullanımı ile birleştir
    machine_avg = (
        machine_df
        .groupby("machine_id")
        .agg(cpu_mean=("cpu_util_percent", "mean"),
             mem_mean=("mem_util_percent", "mean"))
        .reset_index()
    )
    merged = pd.merge(density, machine_avg, on="machine_id", how="inner")

    corr = merged["container_count"].corr(merged["cpu_mean"])
    print(f"\n  Pearson r (container sayısı vs CPU kullanımı): {corr:.3f}")

    # ── Grafik ──────────────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Histogram
    axes[0].hist(density["container_count"], bins=30,
                 color="steelblue", edgecolor="white", linewidth=0.5)
    axes[0].axvline(density["container_count"].mean(), color="crimson",
                    linestyle="--", linewidth=2,
                    label=f"Mean = {density['container_count'].mean():.1f}")
    axes[0].axvline(density["container_count"].median(), color="green",
                    linestyle=":", linewidth=2,
                    label=f"Median = {density['container_count'].median():.0f}")
    axes[0].set_xlabel("Number of Containers per Machine")
    axes[0].set_ylabel("Number of Machines")
    axes[0].set_title("Distribution of Container Density per Machine")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Scatter + trend
    axes[1].scatter(merged["container_count"], merged["cpu_mean"],
                    alpha=0.4, s=12, color="steelblue")
    z = np.polyfit(merged["container_count"], merged["cpu_mean"], 1)
    x_line = np.linspace(merged["container_count"].min(),
                         merged["container_count"].max(), 200)
    axes[1].plot(x_line, np.polyval(z, x_line), "r--",
                 linewidth=2, label=f"Trend (r = {corr:.2f})")
    axes[1].set_xlabel("Container Count per Machine")
    axes[1].set_ylabel("Mean Machine CPU Utilization (%)")
    axes[1].set_title("Container Density vs. Machine CPU Utilization")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "container_density.pdf")
    plt.savefig(out, bbox_inches="tight")
    plt.savefig(out.replace(".pdf", ".png"), bbox_inches="tight", dpi=150)
    plt.close()
    print(f"  [✓] Kaydedildi: {out}")

    return {
        "mean_density":   density["container_count"].mean(),
        "median_density": density["container_count"].median(),
        "max_density":    density["container_count"].max(),
        "corr_cpu":       corr,
    }


# ─────────────────────────────────────────────────────────────
# ÖZET RAPOR
# ─────────────────────────────────────────────────────────────

def print_summary(res1, res2, res3, res4):
    sep = "═" * 60
    print(f"\n{sep}")
    print("  ÖZET — LaTeX makalenizdeki [X], [Y] ... alanlarını")
    print("         aşağıdaki değerlerle doldurun.")
    print(sep)

    cpu = res1["CPU"]
    mem = res1["Memory"]

    print("\n  ┌─ Deney 1: Makine Kullanımı ─────────────────────────")
    print(f"  │  CPU  Mean={cpu['mean']:.2f}%  Median={cpu['median']:.2f}%  "
          f"Std={cpu['std']:.2f}%")
    print(f"  │       P10={cpu['p10']:.2f}%  P90={cpu['p90']:.2f}%  P99={cpu['p99']:.2f}%")
    print(f"  │  MEM  Mean={mem['mean']:.2f}%  Median={mem['median']:.2f}%  "
          f"Std={mem['std']:.2f}%")
    print(f"  │       P10={mem['p10']:.2f}%  P90={mem['p90']:.2f}%  P99={mem['p99']:.2f}%")

    print("\n  ┌─ Deney 2: Aşırı Tahsis ─────────────────────────────")
    print(f"  │  < 50% limitini kullanan: {res2['below_50']:.1f}%  → [Z]")
    print(f"  │  < 25% limitini kullanan: {res2['below_25']:.1f}%  → [W]")
    print(f"  │  Medyan oran            : {res2['median_ratio']:.3f} → [r_med]")

    print("\n  ┌─ Deney 3: İş Yükü Karşılaştırması ─────────────────")
    print(f"  │  Online  Mean={res3['online_mean']:.2f}%  Std={res3['online_std']:.2f}%"
          f"  → [X_online], [s_online]")
    print(f"  │  Batch   Mean={res3['batch_mean']:.2f}%   Std={res3['batch_std']:.2f}%"
          f"  → [X_batch],  [s_batch]")

    print("\n  ┌─ Deney 4: Container Yoğunluğu ──────────────────────")
    print(f"  │  Mean  : {res4['mean_density']:.1f}  → [N_mean]")
    print(f"  │  Median: {res4['median_density']:.0f}  → [N_med]")
    print(f"  │  Max   : {res4['max_density']:.0f}  → [N_max]")
    print(f"  │  r(CPU): {res4['corr_cpu']:.3f} → [r_corr]")

    print(f"\n{sep}")
    print("  Figürler 'figures/' klasörüne kaydedildi (PDF + PNG).")
    print(f"{sep}\n")


# ─────────────────────────────────────────────────────────────
# ANA PROGRAM
# ─────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Resource Utilization Analysis")
    print("  Alibaba Cluster Trace 2018")
    print("=" * 60)

    # 0 – Dosya kontrolü
    check_data_files()

    # 1 – Veri yükleme
    print("[1/5] Veriler yükleniyor...")
    machine_df       = load_machine_usage(sample_frac=0.10)
    container_meta   = load_container_meta()
    container_usage  = load_container_usage(sample_frac=0.10)
    batch_inst       = load_batch_instance(sample_frac=0.20)

    # 2 – Deney 1
    print("\n[2/5] Deney 1 çalıştırılıyor...")
    res1 = experiment1_machine_utilization(machine_df)

    # 3 – Deney 2
    print("\n[3/5] Deney 2 çalıştırılıyor...")
    res2 = experiment2_overprovisioning(container_meta, container_usage)

    # 4 – Deney 3
    print("\n[4/5] Deney 3 çalıştırılıyor...")
    res3 = experiment3_workload_comparison(container_usage, batch_inst)

    # 5 – Deney 4
    print("\n[5/5] Deney 4 çalıştırılıyor...")
    res4 = experiment4_container_density(container_meta, machine_df)

    # Özet
    print_summary(res1, res2, res3, res4)


if __name__ == "__main__":
    main()