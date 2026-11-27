# be-arkemis

Backend per uno studio pedagogico. Stato aggiornato in [docs/05-stato-lavori.md](docs/05-stato-lavori.md); specifiche autorevoli in docs/01–04. Presentazione.md è un riepilogo personale.

## Passo 1: cosa è disponibile

App FastAPI minima, configurazione da variabili d'ambiente e CORS. Il passo 2 ha aggiunto SQL iniziale e database con dati fittizi. Swagger e OpenAPI sono disponibili; non ci sono ancora rotte di dominio, autenticazione, modelli o collegamento applicativo al database. La pagina Swagger mostra quindi “No operations defined in spec!”. È previsto.

- `app/main.py`: costruisce l'app, come il punto di avvio di Express.
- `app/core/config.py`: legge e controlla le impostazioni, come la configurazione centralizzata di Laravel, ma senza caricare automaticamente un file .env.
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

Le variabili devono essere esportate nella stessa shell da cui parte Uvicorn. L'app **non legge .env** e non crea automaticamente database, utenti, tabelle o cartelle PDF.

Per il solo avvio del passo 1 si può usare il seguente URL segnaposto: viene controllato nel formato, ma **non viene aperta una connessione**. Il database be_arkemis e il ruolo be_arkemis_app sono stati predisposti nel passo 2; saranno collegati all'app nel passo 3.

```bash
export APP_ENV=development
export DATABASE_URL='postgresql+psycopg://USER:PASSWORD@127.0.0.1:5432/be_arkemis'
export JWT_ACCESS_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export JWT_REFRESH_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export JWT_ISSUER=be-arkemis
export ACCESS_TOKEN_TTL_MINUTES=60
export REFRESH_TOKEN_TTL_DAYS=7
export ALLOWED_ORIGINS='http://127.0.0.1:8000,http://localhost:8000'
export COOKIE_SECURE=false
export STORAGE_ROOT="$PWD/storage"
export MAX_PDF_BYTES=10000000
export LOG_LEVEL=INFO
```

USER/PASSWORD sono placeholder. Il ruolo PostgreSQL predisposto è be_arkemis_app; il proprietario ha confermato di averne impostato la password il 27 novembre 2026; gli account demo sono descritti sotto. Al collegamento reale serviranno credenziali del progetto e password codificata per URL se contiene caratteri riservati. I comandi delle chiavi generano due segreti casuali distinti senza stamparli nel terminale. Rimangono nell'ambiente della shell; una nuova shell richiede nuova configurazione. Quando sarà implementata l'autenticazione, rigenerare le chiavi invaliderà i token precedenti.

| Variabile | Controllo / default |
|---|---|
| APP_ENV | development (default) oppure production |
| DATABASE_URL | Obbligatoria, schema postgresql+psycopg, host e nome database |
| JWT_ACCESS_SECRET, JWT_REFRESH_SECRET | Obbligatorie, distinte, almeno 32 byte ciascuna; generarne sempre 32 casuali |
| JWT_ISSUER | Obbligatoria, non vuota |
| ACCESS_TOKEN_TTL_MINUTES | Intero positivo, default 60 |
| REFRESH_TOKEN_TTL_DAYS | Intero positivo, default 7 |
| ALLOWED_ORIGINS | Obbligatoria, origini esatte separate da virgole, senza slash finale, percorsi o wildcard |
| COOKIE_SECURE | true (default); false ammesso solo in development con origini locali |
| STORAGE_ROOT | Obbligatorio, percorso Linux assoluto e privato; non creato né pubblicato dall'app |
| MAX_PDF_BYTES | 10000000, limite fisso del contratto |
| LOG_LEVEL | DEBUG, INFO (default), WARNING, ERROR, CRITICAL |

In production le origini devono usare HTTPS e COOKIE_SECURE deve essere true. I controlli verificano la configurazione, non la disponibilità del database o i permessi di storage. La classe Settings nasconde URL database e segreti dalla propria rappresentazione testuale.

CORS usa credenziali e origini esplicite, ammette gli header di versione previsti ed espone quelli di risposta. Non sostituisce autenticazione, autorizzazione o verifica Origin delle future rotte auth, previste nel passo 4. Riferimento: [documentazione FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/).

## Avvio e verifica manuale

Dopo attivazione e configurazione, nella stessa shell:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --no-access-log --log-level "${LOG_LEVEL,,}"
```

Uvicorn è il server che esegue l'app FastAPI. `--reload` riavvia il server quando salvi codice: serve allo sviluppo. Gli access log sono disabilitati per non registrare URL/query con futuri dati personali. Ctrl+C arresta il server.

1. Aprire [Swagger](http://127.0.0.1:8000/docs): titolo Arkemis API, nessuna operazione ancora.
2. Aprire [OpenAPI JSON](http://127.0.0.1:8000/openapi.json): risposta 200, `paths: {}`.
3. Aprire [ReDoc](http://127.0.0.1:8000/redoc), disponibile tramite FastAPI.
4. `GET /` e `GET /api/v1/students` restituiscono 404: non sono state aggiunte rotte provvisorie.
5. Per un controllo negativo, fermare il server e lanciare `env -u JWT_ACCESS_SECRET python -m uvicorn app.main:app`: avvio rifiutato con il nome della variabile mancante. La variabile della shell originale resta intatta.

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

Il prompt chiede la password senza inserirla nel comando. Successivamente DATABASE_URL userà `postgresql+psycopg://be_arkemis_app:<PASSWORD_CODIFICATA_URL>@127.0.0.1:5432/be_arkemis`. Non usare la password degli account demo come credenziale PostgreSQL. Login TCP del ruolo applicativo non ancora verificato; i suoi permessi sono stati provati localmente tramite SET ROLE nella sessione amministrativa.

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
## Passi successivi

Il passo 2 è completato. Il passo 3 (collegamento e modelli SQLAlchemy) richiede una nuova conferma; la password locale di be_arkemis_app risulta impostata secondo la conferma del proprietario; restano configurazione di DATABASE_URL e verifica della connessione. Nessun modello o collegamento applicativo è stato anticipato.

Il proprietario ha creato la repository del progetto; .gitignore è predisposto. Nessun Docker, migrazione, scripts, suite di test, frontend o libreria aggiuntiva di configurazione.

## Versionamento

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.
