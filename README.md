1\. Testira se fazi kontroler za upravljanje brzinom ventilatora na osnovu trenutne temperature, trenutne vlažnosti vazduha i željene temperature. Kontroler je razvijen preko greške, promene greške i vlažnosti vazduha. Pri tome je: greška = željena temperatura - trenutna temperatura. Promena greške ... Program je razvijen u Pythonu i koristi skfuzzy toolbox kao alat za primenu fazi logike.



2\. Redosled pokretanja testiranje performansi: *generate\_data.py -> test\_performance.py -> plot\_performance.py*

&#x20;  *test\_logic* testira logiku kontrolera i pokreće se nezavisno.



3\. Test funkcije rade sledeće:

\- *generate\_data.py* generiše testne fajlove (cs, json, txt i xlsx) i smešta ih u folder *"data"*

\- *test\_performance.py* generiše ***izvestaj\_performansi.xlsx*** u tabelarnom obliku i smešta ga u folder *"reports"*

&#x20;    takođe generiše grafike funkcija pripadnosti: *greska\_membership.png*

&#x20;                                                *vlaznost\_vazduha\_membership.png*

&#x20;                                                *brzina\_ventilatora\_membership.png*

&#x20;    i smešta ih u folder *"reports"*

\- plot\_performance.py generiše ***kompletan\_izvestaj.png*** u grafičkom obliku i smešta ga u folder *"reports"*

&#x20; *test\_logic* testira logiku kontrolera.



