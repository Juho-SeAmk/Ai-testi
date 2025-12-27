Opettajan pikaohje — Band Name Generator

Tarkoitus
--------
Lyhyt ohje, jolla opettaja voi nopeasti käynnistää ja testata sovelluksen paikallisesti ilman Google AI -avainta (käytössä on fallback-generaattori).

Vaihe 1: Lataa ja siirry projektiin
----------------------------------
1. Klonaa repo ja siirry kansioon:
   ```bash
   git clone https://github.com/Juho-SeAmk/Ai-testi.git
   cd band-name-generator
   ```

Vaihe 2: Asenna ja aktivoi virtuaaliympäristö (Windows PowerShell)
----------------------------------------------------------------
1. Luo virtuaaliympäristö (jos ei ole):
   ```powershell
   python -m venv .venv
   ```
2. Aktivoi ympäristö:
   ```powershell
   . .\.venv\Scripts\Activate.ps1
   ```
3. Asenna riippuvuudet:
   ```powershell
   pip install -r requirements.txt
   ```

Vaihe 3: Aja testit (varmista että kaikki testit läpäisevät)
----------------------------------------------------------
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Vaihe 4: Käynnistä sovellus (ilman API-avainta, fallback käytössä)
-----------------------------------------------------------------
```powershell
$env:FLASK_APP = 'app.py'
$env:FLASK_ENV = 'development'
$env:GOOGLE_AI_API_KEY = ''   # jätä tyhjäksi käyttääksesi fallbackia
.\.venv\Scripts\python.exe -m flask run --host=127.0.0.1 --port=5000
```
Avaa selaimessa: http://127.0.0.1:5000/

Vaihe 5: Testaa nopeasti (API-esimerkki)
---------------------------------------
```powershell
curl -X POST http://127.0.0.1:5000/generate -H "Content-Type: application/json" -d '{"theme":"space","genre":"synthwave","count":5}'
```

API-avaimen testaaminen (valinnainen)
-------------------------------------
Jos haluat testata oikealla Google AI -avaimella, luo uusi rajoitettu avain Google Cloud Consolessa ja aseta se vain paikallisesti:
```powershell
$env:GOOGLE_AI_API_KEY = 'YOUR_KEY'
```

Käytännön huomautukset
----------------------
- `report.pdf` löytyy repon juuresta — käytä sitä suoraan kurssin palautukseen.
- Jos olet epävarma avaimen käsittelystä, **revoikaa** aiemmin jaetut avaimet Google Cloud Consolessa.

Nopea tarkistuslista opettajalle
--------------------------------
- [ ] Testit läpäisevät (`pytest`) 
- [ ] Sovellus käynnistyy ja UI aukeaa (http://127.0.0.1:5000/)
- [ ] Generointi toimii fallbackilla (ilman avainta)
- [ ] Raportti (`report.pdf`) on saatavilla

Lisäresurssit
------------
Tarvittaessa voimme myös valmistella Docker-/Cloud Run -ohjeet tai GitHub Actions -workflowin, joka automatisoi buildin ja deployn.