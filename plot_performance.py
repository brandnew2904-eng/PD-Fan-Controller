import gc
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def generisi_kompletan_izvestaj():
    trenutni_direktorijum = os.path.dirname(os.path.abspath(__file__))
    reports_dir = os.path.join(trenutni_direktorijum, "reports")
    excel_putanja = os.path.join(reports_dir, "izvestaj_performansi.xlsx")
    slika_putanja = os.path.join(reports_dir, "kompletan_izvestaj.png")

    if not os.path.exists(excel_putanja):
        print(f"Greška: Fajl '{excel_putanja}' ne postoji!")
        return

    df = pd.read_excel(excel_putanja)
    df = df[df["Rezultat_Brzina_Ventilatora"] != "GRESKA"].copy()

    numericke_kolone = [
        "Trenutna_Temperatura",
        "Zeljena_Temperatura",
        "Greska_Temperature",
        "Vlaznost_Vazduha",
        "Rezultat_Brzina_Ventilatora",
        "Vreme_Izvrsenja_Sekunde",
        "Maksimalna_Memorija_KB",
    ]
    ima_promenu = "Promena_Greske" in df.columns
    if ima_promenu:
        numericke_kolone.append("Promena_Greske")

    for kol in numericke_kolone:
        df[kol] = pd.to_numeric(df[kol], errors="coerce")

    df.dropna(subset=numericke_kolone, inplace=True)

    # Proseci se računaju nad SVIM podacima (10.000 fajlova)
    redosled_formata = ["CSV", "JSON", "TXT", "EXCEL"]
    dostupni_formati = [
        f for f in redosled_formata if f in df["Format"].unique()
    ]
    vreme_po_formatu = (
        df.groupby("Format")["Vreme_Izvrsenja_Sekunde"].mean() * 1000
    ).reindex(dostupni_formati)
    mem_po_formatu = (
        df.groupby("Format")["Maksimalna_Memorija_KB"]
        .mean()
        .reindex(dostupni_formati)
    )

    # Za scatter grafike uzimamo uzorak od 2500 tačaka radi uštede RAM-a
    df_plot = df.sample(n=min(2500, len(df)), random_state=42).copy()
    if ima_promenu:
        df_plot["Promena_Greske_Clip"] = np.clip(
            df_plot["Promena_Greske"], -5.0, 5.0
        )

    # Oslobađamo veliki DataFrame iz memorije pre crtanja
    del df
    gc.collect()

    fig = plt.figure(figsize=(14, 14))
    gs = gridspec.GridSpec(
        3, 2, height_ratios=[0.9, 1.2, 1.2], hspace=0.38, wspace=0.25
    )

    # 1. RED 1 LEVO: Prosečna brzina učitavanja i obrade
    ax1 = fig.add_subplot(gs[0, 0])
    boje_vreme = ["#4CAF50", "#1E88E5", "#FF9800", "#1B8A3D"][
        : len(dostupni_formati)
    ]

    bars1 = ax1.bar(
        vreme_po_formatu.index,
        vreme_po_formatu.values,
        color=boje_vreme,
        edgecolor="black",
        width=0.38,
    )
    ax1.set_title(
        "1. Prosečna brzina učitavanja i obrade", fontweight="bold", fontsize=11
    )
    ax1.set_ylabel("Vreme (ms)")
    ax1.set_ylim(0, vreme_po_formatu.max() * 1.15)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    for bar in bars1:
        visina = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            visina + (vreme_po_formatu.max() * 0.02),
            f"{visina:.3f} ms",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    # 2. RED 1 DESNO: Prosečno zauzeće RAM memorije
    ax2 = fig.add_subplot(gs[0, 1])
    boje_mem = ["#E91E63", "#9C27B0", "#00BCD4", "#00796B"][
        : len(dostupni_formati)
    ]

    bars2 = ax2.bar(
        mem_po_formatu.index,
        mem_po_formatu.values,
        color=boje_mem,
        edgecolor="black",
        width=0.38,
    )
    ax2.set_title(
        "2. Prosečno zauzeće RAM memorije", fontweight="bold", fontsize=11
    )
    ax2.set_ylabel("Memorija (KB)")
    ax2.set_ylim(0, mem_po_formatu.max() * 1.15)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    for bar in bars2:
        visina = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            visina + (mem_po_formatu.max() * 0.02),
            f"{visina:.2f} KB",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    # 3. RED 2 LEVO: 4D Analiza Odluka
    ax3 = fig.add_subplot(gs[1, 0], projection="3d")
    sc3 = ax3.scatter(
        df_plot["Trenutna_Temperatura"],
        df_plot["Zeljena_Temperatura"],
        df_plot["Vlaznost_Vazduha"],
        c=df_plot["Rezultat_Brzina_Ventilatora"],
        cmap="coolwarm",
        s=25,
        alpha=0.85,
    )
    ax3.set_title(
        "3. 4D Analiza: Uticaj Temperatura i Vlažnosti",
        fontweight="bold",
        fontsize=11,
        pad=10,
    )
    ax3.set_xlabel("Trenutna Temp. (°C)", labelpad=6)
    ax3.set_ylabel("Željena Temp. (°C)", labelpad=6)
    ax3.set_zlabel("Vlažnost (%)", labelpad=6)
    cbar3 = fig.colorbar(sc3, ax=ax3, shrink=0.65, pad=0.1)
    cbar3.set_label("Brzina Ventilatora (%)")

    # 4. RED 2 DESNO: Greška Temperature vs. Vlažnost
    ax4 = fig.add_subplot(gs[1, 1])
    sc4 = ax4.scatter(
        df_plot["Greska_Temperature"],
        df_plot["Vlaznost_Vazduha"],
        c=df_plot["Rezultat_Brzina_Ventilatora"],
        cmap="coolwarm",
        s=28,
        alpha=0.85,
    )
    ax4.axvline(
        x=0,
        color="black",
        linestyle="--",
        linewidth=1.2,
        alpha=0.7,
        label="Nulta greška (0°C)",
    )
    ax4.set_title(
        "4. Analiza Odluka: Greška Temperature vs. Vlažnost",
        fontweight="bold",
        fontsize=11,
        pad=10,
    )
    ax4.set_xlabel("Greška Temperature: Željena - Trenutna (°C)")
    ax4.set_ylabel("Vlažnost Vazduha (%)")
    ax4.legend(loc="upper right")
    ax4.grid(True, linestyle="--", alpha=0.4)
    cbar4 = fig.colorbar(sc4, ax=ax4, shrink=0.85)
    cbar4.set_label("Brzina Ventilatora (%)")

    # 5 & 6. RED 3: Analiza promene greške
    if ima_promenu:
        ax5 = fig.add_subplot(gs[2, 0], projection="3d")
        sc5 = ax5.scatter(
            df_plot["Greska_Temperature"],
            df_plot["Promena_Greske_Clip"],
            df_plot["Rezultat_Brzina_Ventilatora"],
            c=df_plot["Vlaznost_Vazduha"],
            cmap="viridis",
            s=25,
            alpha=0.85,
        )
        ax5.set_title(
            "5. Površina Upravljanja: Greška i Promena Greške",
            fontweight="bold",
            fontsize=11,
            pad=10,
        )
        ax5.set_xlabel("Greška (°C)", labelpad=6)
        ax5.set_ylabel("Promena Greške (°C)", labelpad=6)
        ax5.set_zlabel("Brzina (%)", labelpad=6)
        cbar5 = fig.colorbar(sc5, ax=ax5, shrink=0.65, pad=0.1)
        cbar5.set_label("Vlažnost Vazduha (%)")

        ax6 = fig.add_subplot(gs[2, 1])
        raste_temp = df_plot[df_plot["Promena_Greske"] < -0.5]
        stabilno = df_plot[
            (df_plot["Promena_Greske"] >= -0.5)
            & (df_plot["Promena_Greske"] <= 0.5)
        ]
        opada_temp = df_plot[df_plot["Promena_Greske"] > 0.5]

        ax6.scatter(
            opada_temp["Greska_Temperature"],
            opada_temp["Rezultat_Brzina_Ventilatora"],
            color="#1E88E5",
            label="Temp. opada (Promena > +0.5)",
            alpha=0.55,
            s=22,
        )
        ax6.scatter(
            stabilno["Greska_Temperature"],
            stabilno["Rezultat_Brzina_Ventilatora"],
            color="#4CAF50",
            label="Stabilno (-0.5 do +0.5)",
            alpha=0.65,
            s=22,
        )
        ax6.scatter(
            raste_temp["Greska_Temperature"],
            raste_temp["Rezultat_Brzina_Ventilatora"],
            color="#E53935",
            label="Temp. raste (Promena < -0.5)",
            alpha=0.65,
            s=22,
        )

        ax6.axvline(
            x=0, color="black", linestyle="--", linewidth=1.2, alpha=0.7
        )
        ax6.set_title(
            "6. Efekat Promene Greške na Brzinu Ventilatora",
            fontweight="bold",
            fontsize=11,
            pad=10,
        )
        ax6.set_xlabel("Greška Temperature (°C)")
        ax6.set_ylabel("Rezultat: Brzina Ventilatora (%)")
        ax6.legend(loc="upper right", fontsize=9)
        ax6.grid(True, linestyle="--", alpha=0.4)

    # Smanjen DPI na 120 da _RendererAgg ne bi izbacio MemoryError
    plt.savefig(slika_putanja, dpi=120, bbox_inches="tight")
    plt.close(fig)

    print(f"Izveštaj uspešno sačuvan u: {slika_putanja}")


if __name__ == "__main__":
    generisi_kompletan_izvestaj()


