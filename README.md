# be-arkemis

Backend per uno studio pedagogico. Stato aggiornato in [docs/05-stato-lavori.md](docs/05-stato-lavori.md); specifiche autorevoli in docs/01–04. Presentazione.md è un riepilogo personale.

## Passo 1: cosa è disponibile

App FastAPI minima, configurazione da variabili d'ambiente e CORS. Swagger e OpenAPI sono disponibili; non ci sono ancora rotte di dominio, autenticazione, SQL, modelli o collegamento applicativo al database. La pagina Swagger mostra quindi “No operations defined in spec!”. È previsto.

- `app/main.py`: costruisce l'app, come il punto di avvio di Express.
- `app/core/config.py`: legge e controlla le impostazioni, come la configurazione centralizzata di Laravel, ma senza caricare automaticamente un file .env.
- `__init__.py`: identifica le cartelle come pacchetti Python importabili.
- `.venv`: ambiente Linux che isola le librerie del progetto.
- `requirements.txt`: versioni effettivamente installate, incluse le dipendenze indirette; non si modifica per aggiornare librerie senza discuterlo.

Le librerie dei passi successivi sono installate come parte dello stack approvato; le relative funzionalità non sono implementate.

## Ambiente WSL

Baseline approvata il 27 novembre 2026: **Python 3.12 e PostgreSQL 16**. Rilevati Python 3.12.3 e PostgreSQL 16.15 in Ubuntu 24.04, cluster 16/main sulla porta 5432. Il server esistente non è stato reinstallato o modificato.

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

Per il solo avvio del passo 1 si può usare il seguente URL segnaposto: viene controllato nel formato, ma **non viene aperta una connessione**. Il database e il ruolo applicativo saranno definiti nel passo 2 e collegati nel passo 3.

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

USER/PASSWORD sono placeholder, non account creati. Al collegamento reale serviranno credenziali del progetto e password codificata per URL se contiene caratteri riservati. I comandi delle chiavi generano due segreti casuali distinti senza stamparli nel terminale. Rimangono nell'ambiente della shell; una nuova shell richiede nuova configurazione. Quando sarà implementata l'autenticazione, rigenerare le chiavi invaliderà i token precedenti.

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

## Passi successivi

Il passo 2 (SQL iniziale e dati fittizi) richiede una nuova conferma. La presenza di PostgreSQL non significa che il database del progetto sia già stato inizializzato. btree_gist risulta disponibile sul server, ma non è stata creata alcuna estensione durante il passo 1.

Il proprietario ha creato la repository del progetto; .gitignore è predisposto. Nessun Docker, migrazione, scripts, suite di test, frontend o libreria aggiuntiva di configurazione.

## Versionamento

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.
