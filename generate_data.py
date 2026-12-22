import os
import json
import csv
import random
import openpyxl
from fan_controller import izracunaj_brzinu_ventilatora

def generisi_test_podatke(broj_fajlova_po_tipu=2500):
    trenutni_direktorijum = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(trenutni_direktorijum, "data")
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        
    print(f"Generišem fajlove u: {data_dir}")
    
    # Početne vrednosti pre ulaska u vremensku seriju
    trenutna_temp = round(random.uniform(22.0, 32.0), 1)
    zeljena_temp = round(random.uniform(19.0, 25.0), 1)
    vlaznost_vazduha = round(random.uniform(35.0, 75.0), 1)
    t_spoljasnja = random.uniform(28.0, 36.0)
    
    # Tvoj kontroler računa grešku kao: zeljena - trenutna
    prethodna_greska = zeljena_temp - trenutna_temp

    faktor_zagrevanja = 0.015
    maks_hladjenje = 0.35

    for i in range(1, broj_fajlova_po_tipu + 1):
        # Na svakih 200 fajlova započinjemo novi scenario
        if i > 1 and i % 200 == 1:
            trenutna_temp = round(random.uniform(16.0, 34.0), 1)
            zeljena_temp = round(random.uniform(19.0, 25.0), 1)
            vlaznost_vazduha = round(random.uniform(30.0, 80.0), 1)
            t_spoljasnja = random.uniform(26.0, 38.0)
            prethodna_greska = zeljena_temp - trenutna_temp
        elif i > 1:
            # 1. Poziv tvog pravog fazi regulatora iz prethodnog koraka
            greska = zeljena_temp - trenutna_temp
            promena_greske = greska - prethodna_greska
            brzina_vent = izracunaj_brzinu_ventilatora(
                trenutna_temp, zeljena_temp, vlaznost_vazduha, promena_greske
            )
            prethodna_greska = greska

            # 2. Trend zagrevanja i efekat hlađenja za trenutni korak
            zagrevanje = (t_spoljasnja - trenutna_temp) * faktor_zagrevanja
            hladjenje = (brzina_vent / 100.0) * maks_hladjenje
            sum_temp = random.gauss(0.0, 0.1)

            nova_temp = trenutna_temp + zagrevanje - hladjenje + sum_temp
            trenutna_temp = round(max(15.0, min(35.0, nova_temp)), 1)

            # 3. Promena vlažnosti
            promena_vlaz = -0.08 * (brzina_vent / 100.0) + random.gauss(0.0, 0.4)
            vlaznost_vazduha = round(max(0.0, min(100.0, vlaznost_vazduha + promena_vlaz)), 1)

            # 4. Povremena promena željene temperature (2% šanse po koraku)
            if random.random() < 0.02:
                zeljena_temp = round(random.uniform(18.0, 26.0), 1)

        # --- TVOJ ORIGINALNI UPIS U FAJLOVE ---
        csv_ime = f"fajl_{i}.csv"
        with open(os.path.join(data_dir, csv_ime), "w", newline="", encoding="utf-8") as f:
            pisac = csv.writer(f, delimiter=';')
            pisac.writerow(["trenutna", "zeljena", "vlaznost"])
            pisac.writerow([trenutna_temp, zeljena_temp, vlaznost_vazduha])
            
        json_ime = f"fajl_{i}.json"
        with open(os.path.join(data_dir, json_ime), "w", encoding="utf-8") as f:
            json.dump({"trenutna": trenutna_temp, "zeljena": zeljena_temp, "vlaznost": vlaznost_vazduha}, f, indent=4)
            
        txt_ime = f"fajl_{i}.txt"
        with open(os.path.join(data_dir, txt_ime), "w", encoding="utf-8") as f:
            f.write(f"{trenutna_temp} {zeljena_temp} {vlaznost_vazduha}")
            
        xlsx_ime = f"fajl_{i}.xlsx"
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Podaci"
        ws.append(["trenutna", "zeljena", "vlaznost"])
        ws.append([trenutna_temp, zeljena_temp, vlaznost_vazduha])
        wb.save(os.path.join(data_dir, xlsx_ime))
            
    print(f"Uspešno generisano {broj_fajlova_po_tipu * 4} test fajlova!")

if __name__ == "__main__":
    generisi_test_podatke(broj_fajlova_po_tipu=2500)



