import warnings
warnings.filterwarnings(
    "ignore",
    message="Passing more than 2 positional arguments to np.maximum and np.minimum is deprecated",
    category=DeprecationWarning
)

import json
import os
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import openpyxl

# 1. DEFINIŠEMO PROMENLJIVE I OPSEGE
greska = ctrl.Antecedent(np.arange(-20, 21, 1), 'greska')
vlaznost_vazduha = ctrl.Antecedent(np.arange(0, 101, 1), 'vlaznost_vazduha')
brzina_ventilatora = ctrl.Consequent(
    np.arange(0, 101, 1), 'brzina_ventilatora', defuzzify_method='centroid'
)
promena_greske = ctrl.Antecedent(np.arange(-5, 6, 0.5), 'promena_greske')

# 2. FUNKCIJE PRIPADNOSTI ZA GREŠKU
greska['velika_negativna'] = fuzz.trimf(greska.universe, [-20, -20, -4])
greska['mala_negativna'] = fuzz.trimf(greska.universe, [-10, -4, 0])
greska['nula'] = fuzz.trimf(greska.universe, [-1.5, 0, 1.5])
greska['pozitivna'] = fuzz.trapmf(greska.universe, [0, 10, 20, 20])

# 3. FUNKCIJE PRIPADNOSTI ZA VLAŽNOST VAZDUHA
vlaznost_vazduha['niska'] = fuzz.trapmf(
    vlaznost_vazduha.universe, [0, 0, 25, 45]
)
vlaznost_vazduha['srednja'] = fuzz.trapmf(
    vlaznost_vazduha.universe, [30, 40, 60, 70]
)
vlaznost_vazduha['visoka'] = fuzz.trapmf(
    vlaznost_vazduha.universe, [55, 75, 100, 100]
)

# 4. FUNKCIJE PRIPADNOSTI ZA BRZINU VENTILATORA
brzina_ventilatora['ugasen'] = fuzz.trimf(
    brzina_ventilatora.universe, [0, 0, 45]
)
brzina_ventilatora['sporo'] = fuzz.trimf(
    brzina_ventilatora.universe, [20, 50, 80]
)
brzina_ventilatora['brzo'] = fuzz.trimf(
    brzina_ventilatora.universe, [55, 100, 100]
)

# 5. FUNKCIJE PRIPADNOSTI ZA PROMENU GREŠKE
promena_greske['raste_temp'] = fuzz.trapmf(
    promena_greske.universe, [-5, -5, -2, 0]
)
promena_greske['stabilno'] = fuzz.trimf(
    promena_greske.universe, [-1.5, 0, 1.5]
)
promena_greske['opada_temp'] = fuzz.trapmf(
    promena_greske.universe, [0, 2, 5, 5]
)

# 6. KREIRAMO PRAVILA I SISTEM
pravilo1 = ctrl.Rule(
    greska['velika_negativna']
    | (greska['mala_negativna'] & vlaznost_vazduha['visoka']),
    brzina_ventilatora['brzo'],
)

pravilo2 = ctrl.Rule(
    greska['mala_negativna']
    & (vlaznost_vazduha['srednja'] | vlaznost_vazduha['niska'])
    & promena_greske['raste_temp'],
    brzina_ventilatora['brzo'],
)

pravilo3 = ctrl.Rule(
    greska['mala_negativna']
    & (vlaznost_vazduha['srednja'] | vlaznost_vazduha['niska'])
    & (promena_greske['stabilno'] | promena_greske['opada_temp']),
    brzina_ventilatora['sporo'],
)

pravilo4 = ctrl.Rule(
    greska['nula']
    & (vlaznost_vazduha['visoka'] | promena_greske['raste_temp']),
    brzina_ventilatora['sporo'],
)

pravilo5 = ctrl.Rule(
    greska['nula']
    & (vlaznost_vazduha['srednja'] | vlaznost_vazduha['niska'])
    & (promena_greske['stabilno'] | promena_greske['opada_temp']),
    brzina_ventilatora['ugasen'],
)

pravilo6 = ctrl.Rule(greska['pozitivna'], brzina_ventilatora['ugasen'])

# 7. KREIRAMO SIMULACIJU
ventilator_sistem = ctrl.ControlSystem(
    [pravilo1, pravilo2, pravilo3, pravilo4, pravilo5, pravilo6]
)
simulacija = ctrl.ControlSystemSimulation(ventilator_sistem)

# Pamti prethodnu grešku odvojeno za svaki format fajla (prazan rečnik na početku)
prethodna_greska_po_formatu = {}

def resetuj_stanje(ekst=None):
    if ekst:
        prethodna_greska_po_formatu.pop(ekst.lower(), None)
    else:
        prethodna_greska_po_formatu.clear()

def izracunaj_brzinu_ventilatora(
    t_trenutna, t_zeljena, t_vlaznost=44.0, t_promena_greske=0.0
):
    t_greska = np.clip(t_zeljena - t_trenutna, -20.0, 20.0)
    t_vlaznost_clip = np.clip(t_vlaznost, 0.0, 100.0)
    t_promena_clip = np.clip(t_promena_greske, -5.0, 5.0)

    simulacija.input['greska'] = t_greska
    simulacija.input['vlaznost_vazduha'] = t_vlaznost_clip
    simulacija.input['promena_greske'] = t_promena_clip

    try:
        simulacija.compute()
        brzina = float(simulacija.output['brzina_ventilatora'])

        if brzina <= 17.5:
            return 0.0

        return brzina
    except Exception:
        return 0.0

os.makedirs('reports', exist_ok=True)

def moja_glavna_funkcija(putanja_do_fajla):
    t_trenutna = 31.5
    t_zeljena = 20.0
    t_vlaznost = 75.0

    # Čitanje podataka iz fajla
    if putanja_do_fajla.endswith('.csv'):
        with open(putanja_do_fajla, 'r', encoding='utf-8') as f:
            linije = [linija.strip() for linija in f.readlines() if linija.strip()]

            if len(linije) > 1:
                podaci = linije[1].replace(';', ',').split(',')

                if len(podaci) >= 3:
                    t_trenutna = float(podaci[0])
                    t_zeljena = float(podaci[1])
                    t_vlaznost = float(podaci[2])
                elif len(podaci) == 2:
                    t_trenutna = float(podaci[0])
                    t_zeljena = float(podaci[1])
                else:
                    raise ValueError(
                        f'Fajl {putanja_do_fajla} ima neispravan format reda: {podaci}'
                    )
            else:
                raise ValueError(
                    f'Fajl {putanja_do_fajla} je prazan ili ima samo zaglavlje!'
                )

    elif putanja_do_fajla.endswith('.json'):
        with open(putanja_do_fajla, 'r', encoding='utf-8') as f:
            podaci = json.load(f)
            t_trenutna = float(podaci['trenutna'])
            t_zeljena = float(podaci['zeljena'])
            t_vlaznost = float(podaci.get('vlaznost', 44.0))

    elif putanja_do_fajla.endswith('.txt'):
        with open(putanja_do_fajla, 'r', encoding='utf-8') as f:
            sadrzaj = f.read().split()
            if len(sadrzaj) >= 3:
                t_trenutna = float(sadrzaj[0])
                t_zeljena = float(sadrzaj[1])
                t_vlaznost = float(sadrzaj[2])
            elif len(sadrzaj) == 2:
                t_trenutna = float(sadrzaj[0])
                t_zeljena = float(sadrzaj[1])

    elif putanja_do_fajla.endswith('.xlsx') or putanja_do_fajla.endswith('.xls'):
        wb = openpyxl.load_workbook(putanja_do_fajla, read_only=True)
        ws = wb.active
        redovi = list(ws.iter_rows(values_only=True))
        wb.close()
        if len(redovi) > 1:
            t_trenutna = float(redovi[1][0])
            t_zeljena = float(redovi[1][1])
            t_vlaznost = float(redovi[1][2])

    # Računanje greške i njene promene po formatu
    ekst = putanja_do_fajla.split('.')[-1].lower()
    if ekst == 'xls':
        ekst = 'xlsx'

    t_greska = t_zeljena - t_trenutna

    if ekst not in prethodna_greska_po_formatu:
        t_promena_greske = 0.0
    else:
        sirova_promena = t_greska - prethodna_greska_po_formatu[ekst]
        t_promena_greske = round(float(np.clip(sirova_promena, -5.0, 5.5)), 2)

    prethodna_greska_po_formatu[ekst] = t_greska

    brzina = izracunaj_brzinu_ventilatora(
        t_trenutna, t_zeljena, t_vlaznost, t_promena_greske
    )
    return brzina, t_trenutna, t_zeljena, t_vlaznost, t_promena_greske









  