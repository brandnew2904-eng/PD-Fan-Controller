import csv
import os
import time
import tracemalloc
from fan_controller import moja_glavna_funkcija
import openpyxl


def pokreni_masovno_testiranje():
    trenutni_direktorijum = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(trenutni_direktorijum, "data")
    reports_dir = os.path.join(trenutni_direktorijum, "reports")
    izvestaj_putanja = os.path.join(reports_dir, "izvestaj_performansi.xlsx")

    if not os.path.exists(data_dir):
        print(f"Greška: Folder '{data_dir}' ne postoji!")
        return

    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)

    fajlovi = sorted(os.listdir(data_dir))

    if not fajlovi:
        print("Nema fajlova. Pokrenite prvo generate_data.py!")
        return

    print(f"Započeto testiranje nad {len(fajlovi)} fajlova...")

    uspesni_rezultati = []
    gresni_rezultati = []
    uspesno = 0
    greske = 0

    for fajl in fajlovi:
        putanja_do_fajla = os.path.join(data_dir, fajl)
        if not os.path.isfile(putanja_do_fajla):
            continue

        ekstenzija = fajl.split(".")[-1].upper()
        if ekstenzija not in ["CSV", "JSON", "TXT", "XLSX"]:
            continue

        if ekstenzija == "XLSX":
            ekstenzija = "EXCEL"

        tracemalloc.reset_peak()
        tracemalloc.start()
        start_time = time.perf_counter()

        putanja_za_analizu = putanja_do_fajla
        privremeni_fajl_kreiran = False

        try:
            if ekstenzija == "CSV":
                with open(putanja_do_fajla, "r", encoding="utf-8") as f_provera:
                    uzorak = f_provera.read(2048)
                    f_provera.seek(0)

                    try:
                        dijalekt = csv.Sniffer().sniff(uzorak, delimiters=[",", ";"])
                        trenutni_separator = dijalekt.delimiter
                    except Exception:
                        trenutni_separator = ","

                    ocenjivani_separator = ","
                    if trenutni_separator != ocenjivani_separator:
                        putanja_za_analizu = os.path.join(data_dir, f"temp_{fajl}")
                        privremeni_fajl_kreiran = True
                        with open(putanja_do_fajla, "r", encoding="utf-8") as f_izvor:
                            citac = csv.reader(f_izvor, delimiter=trenutni_separator)
                            with open(putanja_za_analizu, "w", encoding="utf-8", newline="") as f_odrediste:
                                pisac = csv.writer(f_odrediste, delimiter=ocenjivani_separator)
                                pisac.writerows(citac)

            for pokusaj in range(3):
              try:
                (
                    brzina,
                    t_trenutna,
                    t_zeljena,
                    t_vlaznost,
                    t_promena_greske,
                ) = moja_glavna_funkcija(putanja_za_analizu)
                break
              except OSError:
                if pokusaj == 2:
                  raise
                time.sleep(0.05)


            if privremeni_fajl_kreiran and os.path.exists(putanja_za_analizu):
                os.remove(putanja_za_analizu)

            end_time = time.perf_counter()
            _, maks_mem = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            trajanje = end_time - start_time
            maks_mem_kb = maks_mem / 1024

            try:
                numericka_brzina = float(brzina)
            except (ValueError, TypeError):
                numericka_brzina = 0.0

            num_trenutna = float(t_trenutna)
            num_zeljena = float(t_zeljena)
            num_vlaznost = float(t_vlaznost)
            num_promena_greske = round(float(t_promena_greske), 2)
            izracunata_greska = round(num_zeljena - num_trenutna, 2)

            uspesni_rezultati.append([
                fajl,
                ekstenzija,
                num_trenutna,
                num_zeljena,
                izracunata_greska,
                num_promena_greske,
                num_vlaznost,
                round(numericka_brzina, 2),
                round(trajanje, 6),
                round(maks_mem_kb, 2),
            ])
            uspesno += 1

        except Exception as e:
            if privremeni_fajl_kreiran and os.path.exists(putanja_za_analizu):
                os.remove(putanja_za_analizu)

            if tracemalloc.is_tracing():
                end_time = time.perf_counter()
                _, maks_mem = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                trajanje = end_time - start_time
                maks_mem_kb = maks_mem / 1024
            else:
                trajanje = 0.0
                maks_mem_kb = 0.0

            print(f"[!] Greška pri obradi fajla {fajl}: {e}")

            gresni_rezultati.append([
                fajl,
                ekstenzija,
                "N/A",
                "N/A",
                "N/A",
                "N/A",
                "N/A",
                "GRESKA",
                round(trajanje, 6),
                round(maks_mem_kb, 2),
            ])
            greske += 1

    uspesni_rezultati.sort(key=lambda x: x[0])

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Performanse"

    zaglavlje = [
        "Naziv_Fajla",
        "Format",
        "Trenutna_Temperatura",
        "Zeljena_Temperatura",
        "Greska_Temperature",
        "Promena_Greske",
        "Vlaznost_Vazduha",
        "Rezultat_Brzina_Ventilatora",
        "Vreme_Izvrsenja_Sekunde",
        "Maksimalna_Memorija_KB",
    ]

    ws.append(zaglavlje)

    for red in uspesni_rezultati:
        ws.append(red)

    for red in gresni_rezultati:
        ws.append(red)

    wb.save(izvestaj_putanja)

    print("_" * 60)
    print(f"Testiranje je uspešno završeno. Uspešno: {uspesno}, Greške: {greske}")
    print(f"Podaci su uspešno sortirani i sačuvani u: {izvestaj_putanja}")
    print("_" * 60)


if __name__ == "__main__":
    pokreni_masovno_testiranje()
