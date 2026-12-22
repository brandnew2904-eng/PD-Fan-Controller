1\. Testira se fazi kontroler za upravljanje brzinom ventilatora na osnovu temperaturne greške, promene greške i vlažnosti vazduha. Program je razvijen u Pythonu i koristi skfuzzy toolbox kao alat za primenu fazi logike.

2\. Redosled pokretanja testiranje performansi: *generate\_data.py -> test\_performance.py -> plot\_performance.py*

&#x20;  *test\_logic* testira logiku kontrolera i pokreće se nezavisno.

3\. Test funkcije rade sledeće:

\- *generate\_data.py* generiše testne fajlove (cs, json, txt i xlsx) i smešta ih u folder *"data"*

\- *test\_performance.py* generiše ***izvestaj\_performansi.xlsx*** u tabelarnom obliku i smešta ga u folder *"reports"*

\- plot\_performance.py generiše ***kompletan\_izvestaj.png*** u grafičkom obliku i smešta ga u folder *"reports"*

&#x20; *test\_logic* testira logiku kontrolera.



