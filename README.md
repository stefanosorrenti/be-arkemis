# be-arkemis

## MVP FLUSSO BASIC — aggiornato il 2 dicembre 2026

Obiettivo della demo: ragazzo → appuntamento con ragazzi associati → prima registrazione esito/presenze e sessione automatica → inserimento, consultazione ed eliminazione delle attività svolte → consultazione delle attività con i ragazzi associati; storico filtrato del ragazzo rinviato.

Inclusi: gestione ragazzi già completata; agenda con creazione, elenco, dettaglio e annullamento; prima registrazione delle presenze con esito completed/no_show e creazione automatica della sessione se esiste almeno un presente; creazione, elenco completo paginato senza filtri ed eliminazione delle attività svolte. I filtri student_id e session_id e lo storico filtrato del ragazzo sono rinviati. L'annullamento resta distinto dall'archiviazione del ragazzo. Nessun CRUD autonomo delle sessioni. Ulteriore semplificazione approvata: outcome accetta solo la prima registrazione da scheduled; anche le ripetizioni identiche sono rifiutate. Si controlla prima la versione: se superata, 409 stale_version; con versione corrente e stato diverso da scheduled, 409 invalid_appointment_state. Ogni registrazione riuscita restituisce 201, senza risposta alternativa 200. La ripetizione dell'annullamento resta consentita con versione corrente. Per correggere una prenotazione scheduled si può annullarla e ricrearla; per correggere un'attività si può eliminarla e reinserirla.

Materie e tipologie di attività sono cataloghi precompilati nel database, da consultare e selezionare. Le loro scritture sono escluse dalla demo: le POST e la PATCH materie già implementate restano disponibili, senza rimozione o disabilitazione; non si completa la gestione dei cataloghi. Le prove Postman della PATCH materie restano non confermate e non bloccano questo MVP. ActivityType è una voce di catalogo; Activity è un'attività svolta, per cui restano incluse creazione, lettura ed eliminazione, mentre la modifica è rinviata.

Rinviati: modifica degli appuntamenti scheduled, correzioni delle presenze già registrate (incluse transizioni completed/no_show e rimozione della sessione vuota tramite outcome), modifica delle attività, completamento delle scritture dei cataloghi, DELETE appuntamenti e rettifica storica di data/orario/educatore, PDF, ampliamenti account/auth e funzionalità P1. Restano disponibili elenco/creazione educatori e account demo. La progettazione delle funzioni rinviate è conservata, ma non costituisce un obbligo della demo.

Restano obbligatori permessi, revoca auth, versioni, transazioni, limiti, conflitti di orario, coerenza dei partecipanti/presenti, tracciabilità e primo utilizzo dei cataloghi. Si conservano tabelle, modelli, dati, dipendenze e codice esistenti; nessun reset del database o riesecuzione di init.sql. Usare dati fittizi senza legare il codice a ID o nomi demo.

La riduzione approvata il 2 dicembre prevale sui perimetri precedenti e sulle etichette P0 delle funzioni ora rinviate. Activity è un'attività svolta: nel BASIC si implementano creazione, lettura ed eliminazione, non il CRUD completo. Priorità: dettaglio e annullamento appuntamenti → prima registrazione presenze/sessione → attività → verifica integrata. Metodo invariato: codice semplice, proposta e approvazione file per file, piccoli passi con spiegazione.

Backend per uno studio pedagogico. Stato aggiornato in [docs/05-stato-lavori.md](docs/05-stato-lavori.md); specifiche autorevoli in docs/01–04. Presentazione.md è un riepilogo personale.

## Priorità della demo BASIC

| Ordine | Lavoro | Stato |
|---|---|---|
| Base pronta | Auth, account demo, gestione ragazzi, liste materie/tipologie | Implementato; riutilizzare |
| 1 | Agenda: creazione, elenco/dettaglio e annullamento | POST e lista confermate; dettaglio verificato HTTP e accettato senza ripetizione Postman; annullamento verificato HTTP, Postman non eseguito |
| 2 | Prima registrazione presenze/esito e sessione automatica | Implementata e verificata HTTP; Postman non eseguito; ripetizioni e correzioni escluse |
| 3 | Attività svolte: creazione, consultazione ed eliminazione | Da implementare; modifica rinviata |
| 4 | Prove Postman integrate e verifica dei vincoli/concorrenza pertinenti | Da completare |

Le sezioni di prova delle scritture dei cataloghi sotto sono conservate come riferimento fuori demo. La PATCH materie ha verifiche HTTP riuscite, ma nessuna conferma Postman: non blocca l'agenda. Nessun reset dei dati demo e nessuna rimozione di funzionalità già presenti.

## Cosa è disponibile

App FastAPI con configurazione da variabili d'ambiente, CORS, engine e Session SQLAlchemy sincroni. Il 28 novembre 2026 è stata semplificata la base: engine diretto, get_db() con Session e main.py senza lifespan. Il 30 novembre è stata applicata la configurazione approvata con semplici variabili di modulo, origini esplicite nell'ambiente e COOKIE_SECURE per il futuro refresh in cookie HttpOnly. Le 12 tabelle SQL inizializzate nel passo 2 hanno ora modelli e relazioni Python. Swagger e OpenAPI espongono autenticazione, account essenziali, ragazzi e cataloghi (GET/POST e PATCH materie). Sono implementate anche creazione, elenco, dettaglio e annullamento appuntamenti, prima registrazione esito/presenze con sessione automatica e POST /api/v1/sessions/{session_id}/activities. La creazione attività è collegata e verificata via HTTP reale con PostgreSQL: 55 richieste, due creazioni con commit, controlli di validazione/permessi/versioni/cataloghi/presenze e pulizia finale verificata sulle 12 tabelle. Verifica integrata finale e concorrenza reale successivamente completate nei casi documentati in docs/05-stato-lavori.md. GET /api/v1/activities implementata senza filtri, con sola paginazione: servizio verificato in sola lettura su PostgreSQL e rotta verificata via HTTP reale in 53 richieste, con entrambi i ruoli, validazione, autenticazione e pulizia finale verificata sulle 12 tabelle. DELETE /api/v1/activities/{activity_id} implementata e verificata via HTTP reale in 51 richieste: due eliminazioni con commit, controlli delle versioni/permessi/header, conservazione della sessione e pulizia finale verificata sulle 12 tabelle. BASIC verificato anche nel flusso integrato finale e in 10 scenari di concorrenza reale: 117 richieste HTTP nella esecuzione conclusiva, attese dei blocchi osservate su PostgreSQL, nessun errore 500 o deadlock, 12 tabelle invariate dopo pulizia. Non è una prova esaustiva di concorrenza o di carico; dettagli e limiti in docs/05-stato-lavori.md. Punto di ripresa e limiti delle verifiche: docs/05-stato-lavori.md. Il proprietario non ripete in Postman i controlli HTTP già eseguiti dall'assistente.

- `app/main.py`: costruisce l'app, come il punto di avvio di Express.
- `app/core/config.py`: legge e controlla le impostazioni, come la configurazione centralizzata di Laravel, caricando prima il file .env della radice con python-dotenv.
- `__init__.py`: identifica le cartelle come pacchetti Python importabili.
- `.venv`: ambiente Linux che isola le librerie del progetto.
- `requirements.txt`: versioni effettivamente installate, incluse le dipendenze indirette; non si modifica per aggiornare librerie senza discuterlo.

Le librerie dei passi successivi sono installate come parte dello stack approvato; le relative funzionalità non sono implementate.

## Ambiente WSL

Baseline approvata il 27 novembre 2026: **Python 3.12 e PostgreSQL 16**. Rilevati Python 3.12.3 e PostgreSQL 16.15 in Ubuntu 24.04, cluster 16/main sulla porta 5432. Il server esistente non è stato reinstallato e la sua configurazione è invariata. Nel passo 2 è stato aggiunto il database locale del progetto.

Eseguire questi comandi nel terminale **Ubuntu/WSL**, non in PowerShell:

```bash
cd /home/stefa/dev/be-arkemis
# Solo alla prima preparazione, se .venv non esiste:
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

La .venv è già stata creata in questo workspace. `python -m pip` usa il pip dello stesso interprete attivo. Non usare sudo pip, Python Windows o installazioni globali. Per uscire dalla virtualenv: `deactivate`.

## Configurazione locale

L'app carica automaticamente il file `.env` nella radice del progetto. Le variabili già esportate nella shell hanno precedenza sul file. In alternativa al `.env`, restano validi gli export sotto riportati, da eseguire nella shell da cui parte FastAPI. Non vengono creati automaticamente database, utenti, tabelle o cartelle PDF. Il `.env` è escluso da Git; non condividere i suoi segreti. Riavviare il server dopo modifiche alla configurazione.

Dopo aver attivato la .venv, configurare il database esistente con il ruolo be_arkemis_app. Il comando seguente chiede la password in modo nascosto e costruisce DATABASE_URL codificando i caratteri riservati. La password resta nell'ambiente della shell, senza scriverla in un file o nel comando salvato nella cronologia.

```bash
export DATABASE_URL="$(python -c 'from getpass import getpass; from sqlalchemy import URL; print(URL.create("postgresql+psycopg", username="be_arkemis_app", password=getpass("Password PostgreSQL: "), host="127.0.0.1", port=5432, database="be_arkemis").render_as_string(hide_password=False))')"
export JWT_ACCESS_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export JWT_REFRESH_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export ALLOWED_ORIGINS='http://127.0.0.1:8000,http://localhost:8000'
export COOKIE_SECURE=false
export STORAGE_ROOT="$PWD/storage"
```

Non stampare DATABASE_URL e non incollarla in chat o nel repository. La password PostgreSQL è distinta dalle password degli account demo riportate sotto. Il proprietario ha confermato il collegamento TCP tramite SQLAlchemy il 27 novembre 2026. I comandi delle chiavi generano due segreti casuali distinti senza stamparli nel terminale. Rimangono nell'ambiente della shell; una nuova shell richiede nuova configurazione. Con l'autenticazione implementata, rigenerare le chiavi invaliderà i token precedenti.

| Variabile d'ambiente | Lettura / controllo |
|---|---|
| DATABASE_URL | Obbligatoria; controllo del prefisso postgresql+psycopg://; interpretazione restante affidata a SQLAlchemy/psycopg |
| JWT_ACCESS_SECRET, JWT_REFRESH_SECRET | Obbligatorie, distinte, almeno 32 byte ciascuna; generarne sempre 32 casuali |
| ALLOWED_ORIGINS | Obbligatoria; valori separati da virgole, con rimozione degli spazi attorno a ciascuna origine |
| COOKIE_SECURE | Facoltativa, true per default; accetta true/false anche in maiuscolo |
| STORAGE_ROOT | Obbligatoria; percorso Linux assoluto e privato, non creato né pubblicato dall'app |

Costanti in app/core/config.py: JWT_ISSUER="be-arkemis", ACCESS_TOKEN_TTL_MINUTES=60, REFRESH_TOKEN_TTL_DAYS=7, MAX_PDF_BYTES=10000000 e LOG_LEVEL="INFO". Le variabili d'ambiente con questi nomi non vengono più lette. Anche APP_ENV è rimosso.

Le impostazioni sono lette quando Python importa il modulo; dopo una modifica all'ambiente occorre riavviare il processo. Nei moduli si usa `from app.core import config` e, per esempio, `config.DATABASE_URL`: non esistono più Settings, load_settings() o impostazioni salvate in app.state.

Inserire origini esatte, senza slash finale, percorsi o wildcard: con cookie/credenziali non usare *. Il file si limita a leggere e dividere la lista, senza validare il formato delle singole origini. In produzione usare origini HTTPS e COOKIE_SECURE=true; false è destinato al solo sviluppo HTTP locale. Queste sono istruzioni di configurazione, non condizioni controllate tramite APP_ENV. Restano i controlli essenziali sui valori obbligatori, segreti, prefisso DB, booleano del cookie e percorso assoluto. Non sono verificati disponibilità del database o permessi di storage. Non stampare le variabili contenenti segreti o l'intero contenuto del modulo config.

CORS usa credenziali e origini esplicite, ammette gli header di versione previsti ed espone quelli di risposta. Non sostituisce autenticazione o autorizzazione. Nel traguardo auth essenziale si usa Bearer senza cookie; i controlli Origin/Referer sono rinviati insieme al refresh in cookie. JWT_REFRESH_SECRET e COOKIE_SECURE restano nella configurazione esistente: gli export sopra non cambiano. Riferimento: [documentazione FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/).

## Avvio e verifica manuale

Dopo attivazione della virtualenv e configurazione delle variabili, nella stessa shell WSL e dalla cartella del progetto, avviare in sviluppo:

```bash
fastapi dev app/main.py
```

Il comando usa 127.0.0.1:8000 e riavvia automaticamente il server quando salvi il codice. Per avviare senza riavvio automatico:

```bash
fastapi run app/main.py --host 127.0.0.1 --port 8000
```

`fastapi-cli` riconosce l'oggetto `app` in `app/main.py` e avvia Uvicorn. Il percorso parte dalla radice del progetto; non spostare main.py. In `run` specifichiamo 127.0.0.1 per mantenere l'ascolto locale. Le variabili richieste devono essere presenti nel .env o esportate come nella sezione precedente. Ctrl+C arresta il server.

La CLI e le sue dipendenze sono incluse e bloccate in requirements.txt: per installarle in una nuova virtualenv basta `python -m pip install -r requirements.txt`. Le dipendenze standard di Uvicorn includono anche python-dotenv, ora usato direttamente da config.py per caricare .env. Non sono installati strumenti FastAPI Cloud.

Un filtro in main.py scarta gli access log di Uvicorn, evitando la registrazione di URL/query anche quando la CLI riconfigura il logging. Restano i messaggi di avvio, arresto ed errore. Rimane disponibile anche l'avvio diretto:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --no-access-log --log-level info
```

Riferimento: [CLI FastAPI](https://fastapi.tiangolo.com/fastapi-cli/).

1. Aprire [Swagger](http://127.0.0.1:8000/docs): titolo Arkemis API, tre operazioni nel gruppo auth.
2. Aprire [OpenAPI JSON](http://127.0.0.1:8000/openapi.json): risposta 200, tre percorsi `/api/v1/auth/login`, `/api/v1/auth/me` e `/api/v1/auth/logout`.
3. Aprire [ReDoc](http://127.0.0.1:8000/redoc), disponibile tramite FastAPI.
4. `GET /` e `GET /api/v1/students` restituiscono 404: non sono state aggiunte rotte provvisorie.
5. Per un controllo negativo, in assenza di JWT_ACCESS_SECRET anche nel .env, fermare il server e lanciare `env -u JWT_ACCESS_SECRET fastapi run app/main.py --host 127.0.0.1 --port 8000`: avvio rifiutato con il nome della variabile mancante. La variabile della shell originale resta intatta.

Swagger/ReDoc usano risorse web CDN predefinite di FastAPI: il rendering richiede accesso a Internet; OpenAPI JSON è servito localmente. Le verifiche realmente eseguite e i limiti sono in docs/05-stato-lavori.md. Le prove delle future API saranno manuali con Postman.

## Passo 2: database iniziale e dati dimostrativi

**Già eseguito in questo workspace:** database `be_arkemis`, proprietario amministrativo `stefa`, 12 tabelle e `btree_gist` 1.7. Il ruolo PostgreSQL `be_arkemis_app` ha accesso ai dati, senza privilegi amministrativi o di creazione delle tabelle. Non è uno degli utenti educatore/pedagogista: quelli sono righe nella tabella `users`.

`sql/init.sql` contiene, in ordine, controllo del database vuoto, estensione, tabelle/vincoli, indici e un blocco separato di INSERT dimostrativi. Schema e dati vengono salvati insieme con un solo COMMIT. È simile a migration iniziali più seeder di Laravel, ma viene eseguito esplicitamente come SQL: non ci sono migrazioni o avvio automatico.

Il file rifiuta database di sistema e database con relazioni già presenti. **Non rieseguirlo sul database già inizializzato:** non è un aggiornamento o un reset. Nessun DROP è previsto. Per ottenere soltanto lo schema in una nuova installazione, omettere il blocco contrassegnato OPTIONAL FICTIONAL DEMO DATA, conservando COMMIT.

### Procedura per una nuova installazione vuota

Questi comandi documentano la procedura già svolta; non occorre ripeterli qui. Dal terminale WSL, nella cartella del progetto, con il ruolo amministrativo locale già configurato:

```bash
# La creazione del database è separata dalla transazione di init.sql.
createdb --template=template0 be_arkemis
psql -X -v ON_ERROR_STOP=1 -d be_arkemis -f sql/init.sql
```

Se il nome del database è già presente, fermarsi e ispezionarlo; non cancellarlo o sovrascriverlo. Non eseguire frammenti casuali del file. Nell'estensione VS Code selezionare esplicitamente `be_arkemis` sulla connessione PostgreSQL esistente; la creazione è stata verificata via psql, non tramite l'interfaccia VS Code.

Il ruolo applicativo e i permessi sono operazioni di setup separate dallo schema:

```bash
psql -X -v ON_ERROR_STOP=1 -d be_arkemis <<'SQL'
BEGIN;
CREATE ROLE be_arkemis_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
REVOKE ALL ON DATABASE be_arkemis FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT CONNECT ON DATABASE be_arkemis TO be_arkemis_app;
GRANT USAGE ON SCHEMA public TO be_arkemis_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO be_arkemis_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO be_arkemis_app;
COMMIT;
SQL
```

Il ruolo era stato creato senza password. **Il proprietario ha confermato di averla impostata il 27 novembre 2026**; il valore non è stato condiviso con l'assistente né salvato da quest'ultimo nel repository. La procedura seguente resta come riferimento per una nuova installazione, non va ripetuta per proseguire:

```bash
psql -X -d be_arkemis
```

Poi, dentro psql:

```text
\password be_arkemis_app
\q
```

Il prompt chiede la password senza inserirla nel comando. Successivamente DATABASE_URL userà `postgresql+psycopg://be_arkemis_app:<PASSWORD_CODIFICATA_URL>@127.0.0.1:5432/be_arkemis`. Non usare la password degli account demo come credenziale PostgreSQL. Login TCP con password e lettura ORM dei 4 utenti confermati dal proprietario nel passo 3. Le ulteriori prove ORM dell'assistente hanno usato una connessione amministrativa locale con SET LOCAL ROLE be_arkemis_app, esclusivamente per le verifiche: l'app deve usare DATABASE_URL del ruolo applicativo.

### Dati fittizi e account demo

Le seguenti password sono **pubbliche e soltanto dimostrative**. Nel SQL e nella colonna password_hash sono presenti hash Argon2 generati con pwdlib. Non sono credenziali di PostgreSQL, né chiavi JWT. Le API di login non esistono ancora.

| Email demo | Password demo | Ruolo/stato |
|---|---|---|
| pedagogist@example.com | Demo-Pedagogist-2026 | pedagogist attivo |
| anna@example.com | Demo-Anna-2026 | educator attivo |
| luca@example.com | Demo-Luca-2026 | educator attivo |
| inactive@example.com | Demo-Inactive-2026 | educator disattivato |

Tutti i nomi e i dati sono inventati. Il popolamento comprende 4 utenti, 4 ragazzi (uno archiviato), 4 materie, 4 tipologie, 7 appuntamenti, 11 partecipazioni, 3 sessioni, 3 attività e 4 attribuzioni attività-ragazzo. Documenti, associazioni documenti e sessioni tecniche di autenticazione sono vuoti: nessun riferimento a PDF inesistenti.

Gli appuntamenti coprono tutti gli stati: gruppo svolto con attività condivise e individuali; incontro svolto con sessione vuota e assenza parziale; tutti assenti; due incontri programmati consecutivi; annullamento sovrapposto consentito; storico con educatore/cataloghi inattivi e ragazza archiviata. Le date sono relative al giorno di inizializzazione in Europe/Rome: il futuro demo era il 28 novembre 2026 all'esecuzione attuale. Il trascorrere del tempo non riscrive dati o stati.

Gli ID provengono da INSERT ... RETURNING e non sono fissati nel codice; non occorre riallineare le sequenze. Per modificare le password dei demo in una nuova inizializzazione, generare nuovi hash tramite pwdlib nella .venv e aggiornare gli INSERT coerentemente; non inserire password in chiaro nella colonna hash.

### Consultazione e verifiche manuali

```bash
psql -X -d be_arkemis
```

Dentro psql:

```sql
\dt public.*
\d appointments
\d activity_students
SELECT email, role, is_active, version FROM users ORDER BY email;
SELECT status, count(*) FROM appointments GROUP BY status ORDER BY status;
SELECT id, starts_at AT TIME ZONE 'Europe/Rome' AS start_rome,
       ends_at - starts_at AS duration, status FROM appointments ORDER BY starts_at;
SELECT name, is_active, first_used_at, version FROM subjects ORDER BY name;
```

Per riprovare un vincolo su un record demo, usare BEGIN, un SAVEPOINT e ROLLBACK; dopo un errore tornare al savepoint. Non salvare prove di modifica sullo storico. Le prove già effettuate e i limiti sono in docs/05-stato-lavori.md.

Il database protegge già FK, unicità, durata, lunghezza descrizione e sovrapposizioni dell'educatore. Presenze coerenti, cardinalità 1–20, conflitti dei ragazzi, permessi degli operatori e aggiornamento versioni richiedono ancora i servizi applicativi: il controllo dei dati demo non equivale alla loro implementazione.

Riferimenti tecnici: [vincoli PostgreSQL 16](https://www.postgresql.org/docs/16/ddl-constraints.html), [btree_gist](https://www.postgresql.org/docs/16/btree-gist.html).
## Passo 3: collegamento e modelli SQLAlchemy

- `app/db/base.py`: Base comune per descrivere le tabelle, senza crearle.
- `app/db/session.py`: prepara direttamente un engine condiviso e definisce `get_db()`, che apre una Session per la richiesta e la chiude usando `with Session(...)` e `yield`.
- `app/models/`: 12 classi nei domini previsti, comprese le tre tabelle ponte e AuthSession. `StudySession` rappresenta l'incontro pedagogico, distinta dalla Session tecnica dell'ORM.
- `app/main.py`: configura i modelli e costruisce FastAPI/CORS con istruzioni in sequenza. Importa direttamente il modulo config, senza oggetti Settings o risorse in app.state; l'engine resta in db/session.py, usato direttamente da get_db. Nessuna factory, funzione lifespan o gestione asincrona di avvio/arresto.

Un modello è paragonabile a un modello Eloquent per il mapping della tabella. SQLAlchemy usa però una Session esplicita per coordinare letture e modifiche. L'engine gestisce il pool; non apre una connessione fino alla prima query. **Il solo avvio di Swagger non dimostra che la password PostgreSQL sia corretta.**

Dopo la configurazione di tutte le variabili della sezione precedente, verificare la connessione senza aggiungere endpoint. Anche l'import di app.db.session importa config e richiede quindi la configurazione completa:

```bash
python - <<'PY'
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from app.db.session import engine
from app.models import Appointment, User

try:
    with Session(engine) as session:
        print("Role:", session.scalar(text("SELECT current_user")))
        print("Users:", session.scalar(select(func.count()).select_from(User)))
        print("Appointments:", session.scalar(select(func.count()).select_from(Appointment)))
finally:
    engine.dispose()
PY
```

Con i demo attuali: ruolo be_arkemis_app, 4 utenti, 7 appuntamenti. In assenza di DATABASE_URL il comando si ferma prima della connessione.

`get_db()` è già disponibile per le future rotte tramite `Depends(get_db)`: apre direttamente `Session(engine, autoflush=False, expire_on_commit=False)` e la chiude anche in caso di errore. Non è ancora collegata ad alcuna rotta di dominio. Il servizio aprirà `with session.begin():` prima delle query del caso d'uso: uscita riuscita significa commit; un'eccezione significa rollback. La semplice chiusura della Session **non salva** modifiche. `autoflush=False` richiede `session.flush()` esplicito quando servono gli ID generati o il controllo anticipato dei vincoli. Le risposte andranno materializzate con Session aperta e inviate solo dopo commit riuscito.

L'engine dura quanto il processo Uvicorn: non viene più eseguito dispose all'arresto della sola app. Terminare il processo chiude le connessioni; chi usa l'engine in un comando manuale può liberarlo esplicitamente con `engine.dispose()`, come nell'esempio. La chiusura delle singole Session resta gestita da `with`.

Le connessioni usano READ COMMITTED, fuso UTC, controllo delle connessioni riutilizzate e timeout di collegamento di 5 secondi. SQL e parametri non sono registrati dall'engine. Nessun `create_all`, modifica SQL o libreria aggiunta. Versioni, autori e date di aggiornamento saranno gestiti esplicitamente nei servizi; il mapping non implementa quei controlli.

Per ActivityStudent, assegnare `activity` e `student_id`: la relazione con Activity copia anche session_id. `participation` è una relazione di sola lettura che usa entrambe le colonne della FK composta. Le cancellazioni ORM rispettano RESTRICT sullo storico; soltanto le associazioni di attività/documenti hanno la cancellazione in cascata prevista.

## Autenticazione essenziale: blocchi 1–4 implementati

Sono disponibili schemi, dipendenze, servizi e rotte login/profilo/logout. Il router auth è in app/api/v1/routers/auth.py; app/api/v1/router.py aggiunge il prefisso /api/v1 e viene collegato in main.py. I servizi gestiscono transazioni e commit; i router convertono PermissionError in HTTPException 401 con WWW-Authenticate: Bearer. La Session breve di autenticazione resta separata da get_db.

Access JWT e sessione durano al massimo 60 minuti; dopo la scadenza occorre rifare il login. Login restituisce Cache-Control: no-store e nessun cookie. Logout revoca solo la sessione corrente e restituisce 204 senza body dopo commit. Sono state verificate richieste HTTP reali su un server temporaneo con PostgreSQL; la prova nell'interfaccia Postman resta da eseguire. Esiti e limiti in docs/05-stato-lavori.md.

### Verifica manuale Postman

Avviare il server con le variabili della propria shell e usare come base `http://127.0.0.1:8000`.

1. `POST /api/v1/auth/login`, Authorization: No Auth, Body: raw / JSON:

   ```json
   {"email": "anna@example.com", "password": "Demo-Anna-2026"}
   ```

   Atteso: 200 con access_token, token_type bearer ed expires_in; header Cache-Control: no-store, nessun Set-Cookie.
2. Copiare access_token nella scheda Authorization → Bearer Token di `GET /api/v1/auth/me`. Atteso: 200 con i nove campi pubblici del profilo, senza password_hash o token_version.
3. `POST /api/v1/auth/logout`, stesso Bearer e nessun body. Atteso: 204 con body vuoto. Ripetere profilo e logout con quel token: 401 con WWW-Authenticate: Bearer.
4. Ripetere login/profilo/logout con pedagogist@example.com e Demo-Pedagogist-2026. Entrambi i ruoli accedono a queste rotte.
5. Provare una password errata di almeno 12 caratteri e l'account inattivo: 401 generico. Email non valida, password troppo corta o un campo JSON aggiuntivo: 422 con il solo messaggio generico. Profilo senza Bearer o con token malformato: 401. Dopo la scadenza di un token, il profilo deve restituire 401.
6. Fare due login dello stesso utente e conservare separatamente i token: dopo il logout del primo, il secondo deve ancora consentire il profilo. Eseguire infine il logout del secondo.

Le prove Postman creano vere righe auth_sessions; il logout le revoca, non le elimina. Le sole rotte auth ammettono entrambi i ruoli; GET /users, ora disponibile, permette di verificare il 403 per l'educatore.

Refresh rotante, cookie/Origin, cambio password personale e formato uniforme degli errori restano rinviati. AppError e gli schemi di errore comuni rimangono inutilizzati; Page è usato dalle liste. Il cambio password va ripreso prima dell'uso reale. Le ulteriori implementazioni del passo 5 richiedono approvazione.

### Liste utenti ed educatori — verifica Postman

Sono disponibili GET /api/v1/users (solo pedagogista) e GET /api/v1/educators (entrambi i ruoli). Risposta: items, total filtrato prima della paginazione, limit e offset. Ordine: cognome, nome, ID. Prove HTTP reali completate dall'assistente e prove nell'interfaccia Postman confermate dal proprietario. La scadenza naturale del token dopo 60 minuti resta da verificare, senza bloccare i successivi interventi approvati.

1. Con il Bearer di un pedagogista, richiedere entrambe le liste: 200. La lista utenti include entrambi i ruoli; quella educatori contiene soltanto id, first_name, last_name e is_active degli educatori.
2. Con il Bearer di un educatore: /educators dà 200, /users dà 403.
3. Provare ?is_active=true e ?is_active=false; senza filtro sono inclusi attivi e inattivi. Provare ?limit=1&offset=0 e poi offset=1: cambia la pagina, total conta tutti i risultati filtrati. Con offset=1000 e i dati demo, items è vuoto e total resta invariato.
4. Provare ?limit=0, ?limit=101, ?offset=-1, ?is_active=invalid e ?q=Anna con il pedagogista: 422 generico. Anche role e altri parametri non previsti vengono rifiutati.
5. Senza Bearer o con token malformato: 401. Al termine effettuare il logout delle sessioni usate.

### Cataloghi materie e tipologie — verifica Postman

Disponibili GET /api/v1/subjects e GET /api/v1/activity-types, per educatori e pedagogisti autenticati. Prove HTTP dell'assistente riuscite; il proprietario ha confermato tutti i sette gruppi di prove Postman sotto riportati su entrambe le rotte. Riavviare il server se necessario e controllare che /docs mostri entrambe le GET sotto catalogs. Disponibili anche le POST di entrambi i cataloghi, riservate agli educatori. Disponibile anche PATCH /subjects/{subject_id}; PATCH delle tipologie e DELETE ancora da implementare.

Usare base_url=http://127.0.0.1:8000/api/v1. Fare login con gli account demo attivi già usati e impostare Authorization → Bearer Token. Tutte le GET sono senza body e senza X-Expected-Version. Ripetere i gruppi seguenti su subjects e activity-types.

1. **Lista predefinita:** GET {{base_url}}/subjects (poi activity-types). Atteso 200, items/total/limit/offset, limit=20 e offset=0, sole voci attive, ordine name/id. Ogni voce contiene id, name, is_active, first_used_at, can_delete, created_at, updated_at, version.
2. **Stati:** ?state=active, ?state=inactive e ?state=all. Atteso 200; i totali active + inactive coincidono con all. Le voci inattive non compaiono nella lista predefinita. Con i dati demo invariati Geografia e Ripasso sono inattive; non presumere ID fissi.
3. **Paginazione:** ?state=all&limit=1&offset=0 e poi offset=1. Una voce per pagina se disponibile, ID diversi, stesso total. Con offset maggiore del totale: items vuoto e total conservato. Provare anche ?state=inactive&limit=1&offset=0.
4. **Eliminabilità:** sulle liste state=all, first_used_at valorizzato implica can_delete=false. Una voce mai usata e senza riferimenti ha can_delete=true, anche se inattiva. Per le materie contano attività e documenti; per le tipologie soltanto attività. can_delete è indicativo: nessuna DELETE è ancora esposta.
5. **Pedagogista:** ripetere entrambe le GET con il suo token, anche con state=all; atteso 200 con gli stessi dati dell'educatore a parità di filtri e stato del database.
6. **Parametri invalidi:** provare separatamente ?limit=0, ?limit=101, ?limit=abc, ?offset=-1, ?state=archived, ?q=test e ?is_active=true con token valido. Atteso 422 con {"detail":"I dati inviati non sono validi."}. q non è ancora supportato; il filtro previsto è state.
7. **Autenticazione:** entrambe le GET senza Authorization (No Auth) e con Bearer errato danno 401 e header WWW-Authenticate: Bearer. Effettuare POST {{base_url}}/auth/logout con ogni token valido usato: atteso 204; riutilizzare quel token sulle due GET dà 401. Le sessioni Postman restano nel database revocate.

### Creazione tipologie — verifica Postman

POST /api/v1/activity-types disponibile; prove HTTP dell'assistente riuscite e tutti i sette gruppi Postman sotto riportati confermati dal proprietario. Base URL: http://127.0.0.1:8000/api/v1. Riavviare il server se necessario. Usare Bearer Token dell'educatore, Body → raw → JSON; nessun X-Expected-Version richiesto.

1. **Creazione:** POST {{base_url}}/activity-types con {"name":"  Tipologia prova Postman  "}. Atteso 201, nome senza spazi esterni, ID generato, is_active=true, first_used_at=null, can_delete=true, timestamp, version=1 e header X-Resource-Version: 1. Scegliere un nome nuovo se già usato.
2. **Persistenza:** GET {{base_url}}/activity-types?state=all, paginando se necessario. La voce con lo stesso ID compare una sola volta; anche il pedagogista può leggerla.
3. **Duplicati:** reinviare il nome, poi tutto maiuscolo e con spazi esterni: 409 con detail "Esiste già una tipologia di attività con questo nome.". Anche i nomi di tipologie inattive sono riservati: se Ripasso è ancora inattivo nei dati demo, inviare {"name":"Ripasso"} dà 409. Nessuna voce aggiuntiva creata.
4. **Indipendenza dei cataloghi:** usare il nome di una materia esistente che non sia già una tipologia. La POST tipologie deve dare 201; materia e tipologia sono voci indipendenti. Questa prova crea una seconda tipologia persistente.
5. **Permessi:** con token pedagogista e body valido contenente un nome nuovo, POST dà 403; la voce non viene creata.
6. **Body invalidi:** provare separatamente {}, {"name":""}, {"name":"   "}, {"name":null}, {"name":12}, nome lungo 101 caratteri, oppure nome valido con is_active o version aggiuntivi. Atteso 422 con {"detail":"I dati inviati non sono validi."}.
7. **Autenticazione:** POST con body valido senza Bearer o con token errato dà 401 e WWW-Authenticate: Bearer. Logout delle sessioni usate: 204; reinvio con token revocato: 401. Le tipologie create restano salvate; la DELETE non è ancora implementata.

### Modifica materie — verifica Postman

Disponibile PATCH /api/v1/subjects/{subject_id}: rinomina, disattivazione e riattivazione, solo educatori. Verifica HTTP dell'assistente riuscita; prove Postman da confermare. Creare una nuova materia di prova con POST /subjects; conservare ID, version e updated_at. Base URL http://127.0.0.1:8000/api/v1, Bearer dell'educatore, Body raw JSON, header X-Expected-Version con la versione corrente. Usare un nome nuovo per evitare conflitti con prove precedenti. I dati modificati in Postman restano salvati.

1. **Rinomina e rilettura:** PATCH {{base_url}}/subjects/{{subject_id}} con {"name":"  Materia PATCH rinominata  "}. Atteso 200, nome ripulito, versione incrementata di uno e header X-Resource-Version uguale; is_active e first_used_at conservati. Rileggere la voce con GET /subjects?state=all, paginando se necessario.
2. **Richiesta senza cambiamenti:** ripetere lo stesso nome con la versione corrente. Atteso 200, version e updated_at invariati. Inviare poi lo stesso body con la versione precedente: 409, dati invariati.
3. **Disattivazione e riattivazione:** con versione corrente inviare {"is_active":false}: 200 e versione +1, assente dalla lista active e presente in inactive. Ripetere false con la nuova versione: nessun incremento. Inviare poi {"name":"Materia PATCH riattivata","is_active":true}: 200 e un solo incremento per entrambe le modifiche. La materia torna in active. Su voce nuova senza riferimenti can_delete resta true anche quando inattiva.
4. **Nome duplicato e rollback:** scegliere il nome di un'altra materia e inviare quel nome insieme a is_active=false sulla materia attiva di prova. Atteso 409; rileggere: nome, stato, versione e updated_at invariati. Provare anche il nome in maiuscolo e quello di una materia inattiva, se disponibile. Non disattivare voci reali soltanto per preparare la prova.
5. **Permessi e ID:** token pedagogista, body/header validi: 403. ID positivo inesistente: 404. ID abc, 0, -1 o 9223372036854775808: 422. Questi limiti ID seguono il contratto generale dei cataloghi.
6. **Header:** con token educatore e body valido, omettere X-Expected-Version o usare 0, -1, abc, 1.5: 422. Anche due header X-Expected-Version sono invalidi. Usare la versione corrente per le prove successive; gli spazi esterni possono essere normalizzati dal trasporto HTTP.
7. **Body:** con header corrente, provare {}, {"name":null}, {"is_active":null}, {"name":" "}, nome oltre 100 caratteri, {"is_active":"false"}, {"is_active":0}, {"version":1} e {"first_used_at":null}: 422 con {"detail":"I dati inviati non sono validi."}. Rileggere e controllare che i dati siano invariati.
8. **Autenticazione:** body/header validi senza Bearer o con token errato: 401 con WWW-Authenticate: Bearer. Logout: 204; PATCH con token revocato: 401. Al termine revocare anche la sessione del pedagogista usata nella prova.

### Creazione appuntamenti — verifica Postman

Disponibile POST /api/v1/appointments, collegata al router principale. Prove HTTP dell'assistente riuscite e controlli Postman confermati dal proprietario. Concorrenza ancora non verificata. Base URL: http://127.0.0.1:8000/api/v1. Riavviare il server se necessario e verificare POST /api/v1/appointments in /docs. Bearer dell'educatore, Body raw JSON, nessun X-Expected-Version. Le scritture dei cataloghi restano fuori demo.

Preparare variabili numeriche educator_id e other_educator_id per due educatori attivi da GET /educators?is_active=true; student_id, second_student_id e third_student_id per tre ragazzi distinti attivi da GET /students, paginando se necessario. Non presumere ID demo fissi. Scegliere un intervallo libero; l'esempio usa una data passata, ammessa dal contratto. Le creazioni riuscite restano salvate; GET, PATCH e annullamento appuntamenti non sono ancora disponibili.

```json
{
  "educator_id": {{educator_id}},
  "starts_at": "2026-11-30T14:00:00+01:00",
  "duration_minutes": 45,
  "student_ids": [{{student_id}}, {{second_student_id}}]
}
```

1. **Creazione:** POST {{base_url}}/appointments con il body sopra. Atteso 201, ID generato, status=scheduled, version=1 e header X-Resource-Version: 1. Inizio 13:00Z, fine 13:45Z; due partecipanti ordinati per ID con attendance=null; session_id, cancelled_at, outcome_updated_by e outcome_updated_at null. educator corrisponde all'incaricato; updated_by all'utente autenticato. Conservare risposta e ID. Se l'intervallo è già occupato, sceglierne un altro e adattare le prove successive.
2. **Conflitti:** reinvio identico: 409. Stesso educatore/intervallo ma soltanto third_student_id: 409 per educatore. Educatore other_educator_id diverso, stesso intervallo e i ragazzi originali: 409 per ragazzo. Le richieste rifiutate non creano nuovi appuntamenti; le GET appuntamenti non sono ancora disponibili per rileggere i dati.
3. **Consecutivi e risorse distinte:** stessi educatore/ragazzi, inizio 14:45+01:00 e durata 17: 201, fine 15:02+01:00 (14:02Z). Altra richiesta alle 14:00+01:00 con other_educator_id e soltanto third_student_id: 201, se queste risorse sono libere. Queste prove creano altri due appuntamenti. Per ripeterle scegliere intervalli liberi.
4. **Riferimenti:** su un intervallo libero, educator_id positivo inesistente oppure uno student_id positivo inesistente: 404. Usare ad esempio 9223372036854775807, verificando che sia assente nei dati locali. Educatore inattivo da GET /educators?is_active=false oppure ragazzo archiviato da GET /students?state=archived: 409. Un ID pedagogista in educator_id dà 409; ricavarlo dal suo GET /auth/me. Non archiviare/disattivare risorse soltanto per preparare la prova.
5. **Permessi:** con token pedagogista e body valido: 403. Ripristinare il token educatore per le prove successive.
6. **Body invalidi:** provare separatamente {}, student_ids vuoto, duplicati o 21 elementi, un ID booleano/stringa/zero, educator_id oltre BIGINT, duration_minutes 14/481/"45"/true, starts_at senza fuso/numerico/null, o campi aggiuntivi status/ends_at/version. Atteso 422 con {"detail":"I dati inviati non sono validi."}. Anche un campo obbligatorio omesso dà 422.
7. **Autenticazione:** body valido senza Authorization o con Bearer errato: 401 con WWW-Authenticate: Bearer. POST /auth/logout con il token educatore: 204; riutilizzarlo nella POST appuntamenti: 401. Logout anche della sessione pedagogista: 204. Le sessioni vengono revocate, non eliminate.

Queste prove non verificano ancora la concorrenza. Le prove degli appuntamenti annullati saranno eseguibili via API quando verrà implementato l'annullamento; il servizio è già stato verificato direttamente su questo caso.

### Elenco appuntamenti — verifica Postman

GET /api/v1/appointments disponibile per entrambi i ruoli, con soli limit e offset. Prove HTTP dell'assistente riuscite e controlli Postman confermati dal proprietario; concorrenza ancora non verificata. Base URL http://127.0.0.1:8000/api/v1, Bearer valido, nessun body o header di versione. Riavviare il server se necessario. Disponibili anche dettaglio singolo e annullamento; modifica rinviata.

1. **Lista predefinita:** GET {{base_url}}/appointments con token educatore: 200, items/total/limit/offset, limit=20 e offset=0. Al massimo 20 elementi; total conta tutti gli appuntamenti. Ordinamento starts_at e id crescente. Ogni elemento conserva i campi della POST, con partecipanti ordinati per student_id; niente updated_by_user o outcome_updated_by_user nel JSON.
2. **Paginazione:** GET /appointments?limit=1&offset=0 e poi offset=1. Se ci sono almeno due appuntamenti, un elemento per pagina con ID diversi e stesso total, in assenza di scritture fra le richieste. Provare limit=100. Con offset maggiore di total: 200, items=[] e total conservato, non 404.
3. **Stati e campi:** scorrere tutte le pagine e verificare che compaiano anche gli annullati, se presenti. Nei scheduled: attendance e session_id null; nei completed: session_id valorizzato e presenze registrate; nei no_show: assenze e session_id null. Controllare nomi dei ragazzi, educator, updated_by, outcome_updated_by/outcome_updated_at e version. Gli autori possono essere diversi dall'educatore incaricato. Le date sono UTC con Z; i campi nullable devono essere presenti anche quando null.
4. **Pedagogista:** ripetere la lista con il suo token: 200 e stessi dati dell'educatore a parità di limit/offset e stato del database.
5. **Parametri invalidi:** provare singolarmente limit=0, limit=101, limit=abc, offset=-1, offset=abc. Provare inoltre student_id=1, from=2026-12-01T00:00:00Z, to=2026-12-02T00:00:00Z, educator_id=1, status=scheduled e sort=id. Atteso 422 con {"detail":"I dati inviati non sono validi."}. I filtri sono rinviati, non ignorati.
6. **Rilettura della creazione:** confrontare una risposta POST conservata con lo stesso ID nella GET, paginando fino a trovarlo. Se nel frattempo non sono cambiati dati o nomi delle persone, l'oggetto deve coincidere. È possibile usare un appuntamento già creato, senza nuove scritture. Una nuova POST su intervallo libero deve continuare a dare 201 e X-Resource-Version: 1; la nuova risorsa resta salvata.
7. **Autenticazione:** GET senza Bearer o con token errato: 401 con WWW-Authenticate: Bearer. Logout: 204; riutilizzo del token sulla GET: 401. Ripetere per entrambi i ruoli. Queste prove non verificano la concorrenza.

### Dettaglio appuntamento — verifica Postman

GET /api/v1/appointments/{appointment_id} disponibile per entrambi i ruoli. Verifica HTTP dell'assistente riuscita e accettata dal proprietario come sufficiente; Postman non eseguito per scelta concordata. I controlli seguenti restano facoltativi. Usare base_url=http://127.0.0.1:8000/api/v1, Bearer valido, nessun body o X-Expected-Version. Riavviare il server se necessario. Scegliere gli ID dalla lista esistente, senza presumere ID demo fissi.

1. **Dettaglio e confronto:** GET {{base_url}}/appointments/{{appointment_id}} dà 200 e un singolo oggetto, senza items/total. Confrontarlo con lo stesso elemento della lista: a dati invariati deve coincidere, inclusi partecipanti ordinati, autori, timestamp, campi null e version.
2. **Stati:** ripetere su scheduled, completed, no_show e cancelled presenti nella lista. Anche un appuntamento annullato resta consultabile; presenze e session_id devono coincidere con la lista.
3. **Pedagogista:** ripetere con il suo token; atteso 200 e stessi dati dell'educatore, a stato del database invariato.
4. **Assente e ID invalidi:** un ID positivo entro BIGINT verificato assente dà 404 con {"detail":"Appuntamento non trovato."}. Provare separatamente 0, -1, abc, 1.5 e 9223372036854775808: atteso 422 con {"detail":"I dati inviati non sono validi."}.
5. **Autenticazione:** senza Bearer o con token errato, atteso 401 con WWW-Authenticate: Bearer. Effettuare logout con ciascun token usato: 204; riutilizzarlo sul dettaglio dà 401. Le sessioni Postman restano nel database revocate. Non è una prova di concorrenza.

### Annullamento appuntamento — verifica Postman

Disponibile PUT /api/v1/appointments/{appointment_id}/cancellation, solo educatori. Verifica HTTP dell'assistente riuscita; Postman non eseguito. Base URL http://127.0.0.1:8000/api/v1, Bearer valido, nessun body, header X-Expected-Version con la versione corrente. Usare un appuntamento fittizio scheduled creato appositamente: l'annullamento è persistente e non reversibile. Non scegliere un appuntamento da conservare programmato.

1. **Primo annullamento:** leggere ID/versione, inviare PUT con X-Expected-Version corrente. Atteso 201, status=cancelled, cancelled_at valorizzato, versione incrementata di uno e header X-Resource-Version uguale. Autore dell'operazione e updated_at aggiornati; partecipanti e orari conservati. Dettaglio e lista mostrano lo stesso risultato, anche al pedagogista.
2. **Ripetizione:** ripetere con la nuova versione: 200, stessi dati, versione e date. Reinviare la versione precedente: 409 senza modifiche.
3. **Stati e permessi:** completed/no_show con versione corrente danno 409; pedagogista dà 403. ID positivo entro BIGINT verificato assente dà 404. Nessun appuntamento viene eliminato.
4. **Validazione:** header mancante, 0, -1, abc, 1.5, 1,1 oppure duplicato danno 422. ID 0, -1, abc, 1.5 o 9223372036854775808 danno 422 con autenticazione valida.
5. **Agenda e autenticazione:** una nuova prenotazione può riusare l'intervallo annullato se non ci sono altri conflitti; resta salvata se la si crea. Senza token, con token errato o dopo logout: 401 con WWW-Authenticate: Bearer. Le sessioni Postman restano revocate nel database. Non è una verifica di concorrenza.
### Prima registrazione delle presenze — verifica Postman

Disponibile PUT /api/v1/appointments/{appointment_id}/outcome, solo educatori. Verifica HTTP dell'assistente riuscita; Postman non eseguito. Usare Bearer valido, X-Expected-Version corrente e Body raw JSON. Scegliere appuntamenti fittizi scheduled già terminati: le presenze salvate non possono essere corrette nel BASIC. Per ripetere una prova di registrazione usare un altro appuntamento. Nessun ID demo fisso.

```json
{"attendances":[{"student_id":12,"status":"present"},{"student_id":18,"status":"absent"}]}
```

Sostituire gli ID con esattamente tutti i partecipanti dell'appuntamento, ricavati dal dettaglio.

1. **Presenti:** almeno un present produce 201, status completed, session_id uguale all'ID appuntamento, presenze ordinate per student_id, autore/data esito e appointment_version incrementata. X-Resource-Version coincide con appointment_version. Provare presenze miste oppure tutti presenti su appuntamenti distinti.
2. **Tutti assenti:** su un altro appuntamento, tutti absent producono 201, no_show e session_id null. Dettaglio/lista rispecchiano presenze, stato e versione, anche per il pedagogista.
3. **Ripetizioni:** reinviare con versione vecchia dà 409; anche con versione corrente la ripetizione identica o una correzione dà 409, senza modifiche. Nessuna risposta 200 prevista.
4. **Regole:** appuntamento annullato, futuro o in corso dà 409; ID assente dà 404; pedagogista dà 403. Elenco incompleto, aggiuntivo o con ragazzi estranei dà 422. Un esito passato può essere registrato anche con ragazzi oggi archiviati o incaricato oggi inattivo; il richiedente deve essere un educatore attivo.
5. **Validazione e auth:** campi mancanti/aggiuntivi, presenze duplicate o più di 20, status diverso da present/absent o null, ID invalidi e header mancante/malformato/duplicato danno 422. Senza token, con token errato o revocato dopo logout: 401. I dati e le sessioni auth usati in Postman restano nel database. Non è una verifica di concorrenza.

## Versionamento

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.
