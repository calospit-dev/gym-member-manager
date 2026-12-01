# 📖 GUIDA ALL'USO · GYM FIT DESK
### Versione 2.1.0 (Release Ufficiale Desktop) · Ideato e Realizzato da Calogero Pitrone

Questa guida illustra in modo chiaro ed esaustivo **tutte le funzionalità** di **GYM FIT DESK**, per consentire alla segreteria e alla direzione di Gym Manager di utilizzare il programma con la massima semplicità, velocità e sicurezza.

---

## 🚀 1. Come Avviare il Programma
All'interno della cartella principale `Gym Manager`, fai doppio click su:
👉 **`AVVIA ENJOY.bat`**

- Il programma si apre **istantaneamente a schermo intero** in modalità desktop autonoma.
- **Accesso Diretto Immediato:** Si entra subito nel cruscotto operativo della segreteria.
- **Riduci a icona (`🗕`):** Puoi ridurre la finestra nella barra delle applicazioni in qualsiasi momento con il tasto in alto a destra.
- **Schermo Intero (`⛶` o tasto `F11`):** Alterna la modalità schermo intero.
- **Chiusura Sicura (`✕`):** Chiude la sessione e arresta il motore locale in modo pulito.

---

## 📊 2. Registro Soci a Tutta Larghezza (Zero Scroll Orizzontale)
Tutte e 10 le colonne sono calibrate in percentuale per adattarsi al 100% dello schermo:
- 👤 **Socio:** Cognome e Nome completo.
- 💶 **Quota:** Importo abbonamento in Euro (€).
- 🏋️ **Attività:** Sala Pesi, Corsi e indicatore riservato Flag P.
- 📅 **Abbonamento:** Scadenza con semaforo intelligente (Verde, Giallo, Rosso) o Carnet con tastino `-1`.
- 🩺 **Certificato Medico:** Stato validità visita medica sportiva.
- 🪪 **Tessera AICS:** Stato tesseramento annuale.
- 👕 **T-Shirt (A 1 Click!):** Clicca direttamente sul badge `👕 Da dare` per segnarla subito come consegnata con la data di oggi (`👕 SI gg/mm/aaaa`).
- 📞 **Telefono:** Recapito telefonico.
- 📝 **Note:** Accordi e insoluti (i soci "DA PAGARE" sono evidenziati in rosso).
- ⚡ **Azioni Rapide:** 
  - `⚡ Rinnova`: Apre il nuovo menù rapido con i piani del listino o la data personalizzata.
  - `✏️ Modifica`: Apre la scheda anagrafica completa.
  - `🗑️ Elimina`: Cancellazione sicura con richiesta di conferma.

---

## ⚡ 3. Nuovo Rinnovo Rapido con Listino & Recuperi
Cliccando su **`⚡ Rinnova`** accanto al socio si apre una finestra dedicata con due modalità:
1. **Piani dal Listino:** Clicca su `1 Mese`, `2 Mesi`, `3 Mesi`, `6 Mesi`, `1 Anno` o `12 Ingressi`: il sistema calcola la data esatta a partire dalla scadenza corrente (o da oggi se già scaduto), imposta l'importo della quota, toglie in automatico la voce "DA PAGARE" dalle note e sincronizza subito su Excel.
2. **Data Personalizzata (Recuperi Giorni):** Puoi inserire liberamente una data e una nota (es. *"Recupero 15gg ferie/malattia"*). L'operazione viene registrata con data, operatore e dettaglio nel registro Audit Log.

---

## 🎟️ 4. Gestione Carnet Ingressi a Scalare
- I soci con abbonamento a ingressi (es. `12 INGRESSI`) hanno un badge dedicato: `🎟️ 8 Ingressi`.
- **Tasto `-1` rapido:** Cliccando su `-1` sulla riga della tabella viene scalato un ingresso in tempo reale, salvando l'aggiornamento su Excel.
- **Check-In all'Ingresso:** Quando il socio fa il check-in, compare il grande pulsante `🎟️ SCALA 1 INGRESSO`. Quando gli ingressi arrivano a 0, il badge diventa rosso cubitale: *"CARNET ESAURITO: Proporre rinnovo!"*.

---

## ⚙️ 5. Impostazioni, Listini e Chiusura Straordinaria Ferie
Nella barra laterale clicca su **`⚙️ Impostazioni`**:
1. **📋 Listini Prezzi & Durate:** Modifica gli importi in Euro di Sala Pesi e Corsi (1, 2, 3, 6 mesi, Annuale, Carnet). I prezzi impostati si aggiornano all'istante nei menù di rinnovo.
2. **🏋️ Corsi & Istruttori:** Aggiungi nuove discipline alla palestra e associa gli istruttori di riferimento.
3. **🏖️ Proroga Ferie di Massa (Assistente Chiusura Straordinaria):**
   - Quando la palestra chiude per ferie (es. 2 settimane ad Agosto), seleziona i giorni (es. `+14 giorni`) e il motivo.
   - Il programma calcola un'anteprima mostrando quanti soci attivi saranno prorogati.
   - Con un click su `Applica Proroga` estende in massa tutti gli abbonamenti validi, crea un backup speciale preventivo e aggiunge la nota anti-duplicazione per non applicarla due volte.
   - **Tasto Rollback ("Annulla Ultima Proroga"):** Se hai sbagliato a inserire i giorni, con un solo click annulli la proroga e ripristini le date precedenti!

---

## 📈 6. Modulo Statistiche & Trend (BI Palestra)
Nella barra laterale clicca su **`📈 Statistiche & Trend`**:
- Cruscotto con **Soci Attivi**, **Tasso di Retention (%)**, **Insoluti da saldare (€)**.
- Spaccato percentuale interattivo tra **Sala Pesi** e **Corsi**.
- Monitoraggio dettagliato delle visite mediche (Valide, In scadenza, Mancanti).

---

## 📤 7. Esportazione Liste Filtrate
Sopra la tabella soci, clicca sul pulsante **`📤 Esporta Elenco`**:
- Scarica all'istante un file **CSV compatibile con Microsoft Excel** contenente esattamente i soci che stai visualizzando a video (es. solo i soci insoluti *"DA PAGARE"*, o solo i *"Certificati Medici Scaduti"*, con Nomi, Telefoni e Quote).

---

## 🛡️ 8. Integrità Dati e Backup Automatico
- **Sincronizzazione su `REGISTRO SOCI.xlsx`:** Ogni nuovo socio, rinnovo o modifica aggiorna il foglio Excel ufficiale.
- **Backup Preventivo:** Prima di qualsiasi scrittura viene generata una copia di sicurezza datata nella cartella `Release/SW_v2.0.0_FitDesk/backup/`.
- **Protezione File Aperto:** Se il file Excel è aperto da un operatore, il programma avvisa senza crash o perdita di dati.

---

## ℹ️ 9. Crediti & Scheda Release
- Cliccando su **`ℹ️ Info & Release (v2.1.0)`** in fondo alla barra laterale si apre la scheda del software con i crediti di sviluppo:
  - **Ideatore e Responsabile di Progetto:** **Calogero Pitrone**
  - **Committente:** Palestra Gym Manager (Example City)
  - **Cronologia Versioni e Novità**
