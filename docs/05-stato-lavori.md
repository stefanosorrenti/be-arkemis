# Stato dei lavori e istruzioni di ripresa

Aggiornato: **30 novembre 2026**. Questo file permette di riprendere in una nuova chat; riassume stato e accordi senza sostituire le specifiche.

## Punto esatto di ripresa

**Fase 4 — implementazione incrementale, sezione 13 dell'architettura. Passi 1, 2 e 3 completati e verificati.** Ultimo passo concluso: **3, collegamento e modelli SQLAlchemy**. Semplificazioni approvate concluse: db/base.py, db/session.py e main.py il 28 novembre; core/config.py e relativi import/documentazione il 30 novembre. Nessuna revisione di configurazione in sospeso. **Passo 4 avviato limitatamente alle funzioni approvate in core/security.py, alla classe AppError in core/errors.py e agli schemi ErrorDetail/ErrorBody/ErrorRead in schemas/common.py, ora implementati e verificati. Punto di ripresa: presentare la proposta per i gestori HTTP degli errori, attendendo approvazione prima delle modifiche.** Spiegare un passo o aggiornare questo file non equivale ad autorizzarlo.

Il piano e il metodo sono già approvati: non richiederne nuovamente l'approvazione. Nelle riprese leggere prima questo file, poi le specifiche pertinenti, e verificare sempre il codice presente prima di modificare.

**Intervento aggiuntivo autorizzato e completato il 30 novembre: avvio con CLI FastAPI.** Disponibili `fastapi dev app/main.py` e `fastapi run app/main.py --host 127.0.0.1 --port 8000`, dalla radice del progetto con virtualenv attiva e variabili esportate. Non autorizza il passo 4.

## Contesto e riferimenti autorevoli

Backend REST MVP/P0 per un solo studio pedagogico: ragazzi, appuntamenti, presenze, attività e PDF; educatori e pedagogisti con permessi distinti. Frontend React e P1 rinviati.

- [01-funzionalita.md](01-funzionalita.md): requisiti e regole operative.
- [02-architettura-tecnica.md](02-architettura-tecnica.md): stack, responsabilità e piano approvato, in particolare sezione 13.
- [03-database.md](03-database.md): schema, vincoli e concorrenza.
- [04-api.md](04-api.md): contratti HTTP, permessi e priorità.
- [README.md](../README.md): comandi WSL, configurazione, avvio e lettura ORM.
- [CANVAS.md](../CANVAS.md): contesto iniziale. Presentazione.md è soltanto un riepilogo personale.

Le specifiche 01–04 sono autorevoli. Quanto progettato non va dato per implementato.

## Metodo obbligatorio per ogni passo

1. Verificare autorizzazione, stato, specifiche e codice. Non ripetere un passo già completo né avviare automaticamente il successivo.
2. Accordo del 28 novembre: procedere file per file, mostrare il codice proposto, spiegarlo e modificarlo soltanto dopo approvazione. Privilegiare meccanismi semplici e familiari (DeclarativeBase, create_engine, Session, get_db con yield). Prima delle modifiche spiegare brevemente obiettivo e file. Comunicare in italiano, codice in inglese. Il proprietario è principiante in Python/FastAPI, conosce Laravel ed Express: usare confronti quando utili.
3. Implementare soltanto il passo autorizzato. Discutere prima nuove librerie o cambiamenti architetturali; segnalare contraddizioni bloccanti prima della parte interessata.
4. Verificare manualmente: Postman per API; avvio, ispezione PostgreSQL e letture ORM per i passi iniziali. Nessun endpoint provvisorio o suite automatica.
5. Aggiornare questo file a fine passo o all'interruzione: realizzato, verifiche effettive/esiti, problemi, residui, prossimo passo e autorizzazione. Distinguere progettato, implementato e verificato; niente verifiche dichiarate senza eseguirle.
6. Riportare cambiamenti di decisioni anche nelle rispettive specifiche, non soltanto qui. Mantenere lo stato breve e corrente, senza diario o duplicazioni.
7. Spiegare il risultato e fermarsi prima del passo successivo.

## Stack e vincoli confermati

- Baseline Python 3.12/PostgreSQL 16 esistenti, approvata il 27 novembre 2026 in sostituzione della proposta 3.13/17.
- FastAPI/Uvicorn con fastapi-cli 0.0.34, SQLAlchemy 2.0 e psycopg sincroni, Pydantic 2; venv/pip, dipendenze bloccate in requirements.txt. PyJWT, pwdlib[argon2], email-validator, python-multipart e pypdf già installati.
- Configurazione os.environ; nessun caricamento automatico .env. Schemas e services confermati, da creare quando servono.
- PostgreSQL esistente, SQL iniziale con dati fittizi, nessuna creazione automatica di schema/account all'avvio.
- Esclusi Docker, Alembic/migrazioni, uv, Ruff, suite/tests/pytest/httpx, pydantic-settings e scripts. python-dotenv è ora presente soltanto come dipendenza indiretta di uvicorn[standard], richiesta dalla CLI autorizzata; nessun caricamento .env introdotto. Non anticipare moduli vuoti, frontend o P1.

## Implementato

| Passo completato | Risultato presente |
|---|---|
| 1 — Ambiente e FastAPI | .venv Linux, requirements.txt, main.py con FastAPI/CORS, core/config.py con variabili di modulo e controlli essenziali su os.environ, .gitignore e README |
| 2 — SQL e demo | sql/init.sql: 12 tabelle, vincoli/indici, btree_gist e demo Argon2; eseguito in una transazione su be_arkemis; ruolo be_arkemis_app con accesso ai dati senza privilegi amministrativi |
| 3 — Collegamento e ORM | app/db/base.py e session.py; 12 modelli tipizzati in 8 moduli app/models più registro __init__; main.py semplificato senza lifespan; engine diretto e get_db con Session; README e specifiche aggiornati |

**Implementato del passo 4:** hash_password e verify_password con pwdlib/Argon2 e create_access_token/decode_access_token con PyJWT/HS256, tutte in app/core/security.py; classe AppError in app/core/errors.py con code, message e details; schemi ErrorDetail, ErrorBody e ErrorRead in app/schemas/common.py. Nessun collegamento a rotte o servizi ancora presente.

**Solo progettato:** validazione dei claim applicativi e controlli sul database, creazione/verifica refresh e flussi di autenticazione, dipendenze di identità/permessi, gestori HTTP degli errori, router/schemi di dominio/servizi, controlli applicativi di permessi/concorrenza/versioni, gestione PDF. La dipendenza get_db è presente ma non ancora usata da rotte di dominio. OpenAPI ha ancora paths vuoto. Il modello AuthSession non implementa il login.

Engine lazy sincrono creato direttamente in db/session.py: READ COMMITTED, UTC, pool_pre_ping, timeout connessione 5 secondi. get_db usa with Session(engine, autoflush=False, expire_on_commit=False) e yield; nessuna factory. main.py configura modelli e app con istruzioni in sequenza, senza asynccontextmanager/lifespan. Non si conservano impostazioni/engine in app.state: main.py e db/session.py importano direttamente il modulo config. L'engine è definito in db/session.py e usato direttamente da get_db, senza import in main.py; il pool dura quanto il processo, senza dispose automatico alla chiusura della sola app. base.py conserva DeclarativeBase e convenzione dei nomi PK per allinearsi allo SQL. core/config.py usa variabili in maiuscolo, required() e semplici if; Settings/dataclass/load_settings rimossi. L'import del modulo richiede le cinque variabili obbligatorie sotto indicate e legge l'ambiente una volta per processo. Il servizio futuro possiederà session.begin(); chiudere la Session non effettua commit. Nessun create_all o onupdate automatico di versioni/autori. ActivityStudent.activity scrive session_id; participation è viewonly con join composto. Cascata solo sulle associazioni di attività/documenti; storico RESTRICT.

## Configurazione approvata — 30 novembre 2026

- Ambiente: DATABASE_URL, JWT_ACCESS_SECRET, JWT_REFRESH_SECRET, ALLOWED_ORIGINS e STORAGE_ROOT obbligatorie; COOKIE_SECURE facoltativa (true per default, false per HTTP locale).
- Costanti nel codice: issuer be-arkemis, access 60 minuti, refresh 7 giorni assoluti, PDF 10000000 byte e log INFO. APP_ENV e override d'ambiente delle costanti non vengono più letti.
- ALLOWED_ORIGINS si divide sulle virgole, eliminando gli spazi esterni. Nessun controllo dettagliato sul formato delle origini o incrociato ambiente/cookie: configurare origini esplicite, senza wildcard, HTTPS e Secure in produzione. Restano controlli su obbligatorietà, prefisso DB, segreti distinti di almeno 32 byte, booleano cookie e percorso assoluto.
- **Refresh in cookie HttpOnly confermato**, CORS con allow_credentials=True. Scartata la proposta intermedia di refresh nel JSON/CORS wildcard. Login, emissione/rotazione cookie e controlli Origin/Referer delle richieste auth restano al passo 4.
- Nessun caricamento automatico .env. Riavviare il processo dopo cambiamenti alle variabili; usare i comandi aggiornati nel README. Nessun segreto scritto nel repository.

## Ambiente e dati locali

Workspace /home/stefa/dev/be-arkemis in WSL Ubuntu-24.04; .venv Linux, Python 3.12.3, PostgreSQL 16.15, cluster 16/main su porta 5432, btree_gist 1.7 nel database del progetto. Usare Bash del README, non Python Windows.

Database be_arkemis, proprietario amministrativo stefa; **identità dell'app be_arkemis_app**, non amministratore. Password impostata dal proprietario e mai condivisa con l'assistente. **Connessione TCP SQLAlchemy con password confermata dal proprietario nel passo 3:** current_user=be_arkemis_app, 4 utenti. Non richiedere di reimpostare la password. Il README costruisce DATABASE_URL con getpass e codifica URL, senza salvarla in file. Le variabili della shell del proprietario non sono disponibili ai processi dell'assistente né vanno presunte persistenti nelle nuove shell.

Demo: 4 utenti, 4 ragazzi, 4 materie, 4 tipologie, 7 appuntamenti, 11 partecipazioni, 3 sessioni, 3 attività, 4 attribuzioni. documents, document_students e auth_sessions vuote. Account/password dimostrativi pubblici nel README, distinti dalla password PostgreSQL. Le date degli appuntamenti programmati sono fissate al 28 novembre 2026 e non si aggiornano col tempo.

Non rieseguire init.sql sul database popolato: non è una migrazione/reset. Le prove del passo 3 non hanno conservato modifiche ai dati; gli inserimenti annullati possono avanzare le sequenze, comportamento normale. Il server temporaneo di verifica è stato arrestato.

## Verifiche effettuate — 27 novembre 2026

| Passo | Esito osservato |
|---|---|
| 1 | Installazione/pip check riusciti; avvio/arresto Uvicorn; Swagger nel browser; /docs, /redoc, /openapi.json 200 con paths vuoto; CORS e rifiuto configurazioni invalide; segreti esclusi dalla repr Settings |
| 2 | SQL COMMIT e ispezione schema riusciti; demo coerenti, hash verificati; vincoli di durata/conflitto educatore, unicità/CHECK/FK/cancellazioni provati; SET ROLE consentiva CRUD e rifiutava CREATE TABLE; riesecuzione SQL rifiutata preservando i dati |
| 3 — Mapping/schema | configure_mappers senza avvisi; confronto delle 12 tabelle/84 colonne per tipi, nullabilità, default, identity; PK/FK con colonne e azioni, nomi CHECK/UNIQUE, indici con espressioni/unicità; esclusione GiST ispezionata |
| 3 — Letture e scritture ORM | Relazioni dei dati popolati leggibili; FK utenti disambiguate, join composti e timestamp UTC corretti; creazione temporanea attività/attribuzione con propagazione session_id e default; cascata attività con figli caricati e documento con figli non caricati; RESTRICT su storico |
| 3 — Transazioni | READ COMMITTED/UTC, Session nuova senza transazione attiva; session.begin esplicito; flush seguito da chiusura senza commit annulla modifiche; conteggi e valore modificato risultano invariati |
| 3 — FastAPI | Lifespan rende disponibili engine/factory senza connessione anticipata e dispone il pool; Uvicorn avvio/arresto puliti; /docs, /redoc e /openapi.json HTTP 200, paths vuoto |
| 3 — Password/TCP | Eseguita dal proprietario nel suo terminale e confermata in chat: connessione SQLAlchemy/psycopg come be_arkemis_app, 4 utenti letti; l'assistente non conosce la password |

Verifiche dell'assistente tramite comandi temporanei Python/psql, senza file di test o nuove librerie. Per le prove ORM è stata usata una connessione locale amministrativa con SET LOCAL ROLE be_arkemis_app, non un login TCP dell'assistente. Scritture annullate con rollback; nessuna prova di concorrenza applicativa o API Postman ancora possibile. L'avvio HTTP da solo non verifica il database. Controlli finali Git esclusivamente in lettura.

## Verifiche della semplificazione — 28 novembre 2026

Import senza apertura di connessioni; mapping di 12 tabelle/84 colonne e nomi PK conservati. get_db crea Session distinte senza transazioni già avviate; letture di 4 utenti/7 appuntamenti, READ COMMITTED e UTC confermati. Chiusura del generatore sia normale sia con errore restituisce le connessioni al pool; un aggiornamento con flush viene annullato alla chiusura e il valore originale è conservato. Transazione esplicita con begin verificata. Uvicorn avviato/arrestato, docs/redoc/openapi 200 e paths vuoto; preflight CORS riuscito; chiave JWT mancante continua a impedire l'avvio. config.py invariato, nessuna dipendenza aggiunta.

Prove manuali temporanee, senza file di test o endpoint aggiunti. DB verificato tramite autenticazione locale amministrativa + SET LOCAL ROLE be_arkemis_app; password TCP non riprovata dall'assistente. Dati conservati, server temporaneo arrestato. Le prove lifespan della tabella precedente descrivono la versione del 27 novembre, ora sostituita.

Rimosso successivamente, su conferma del proprietario, app.state.db_engine e il relativo import da main.py. Verificati import dell'app e generazione OpenAPI con paths vuoto; config.py ancora invariato. Non ripetute le prove HTTP/DB per questa sola rimozione.

## Verifiche configurazione — 30 novembre 2026

Import di app e ORM riusciti senza connessione anticipata; lista origini ripulita dagli spazi; COOKIE_SECURE true predefinito e false esplicito; costanti non sovrascritte dai vecchi export. Rifiutati 12 casi di valori mancanti/invalidi (obbligatori, driver DB, segreti corti/uguali, booleano cookie, percorso relativo), senza esporre i segreti generati nei messaggi.

Uvicorn avviato/arrestato: docs/redoc/openapi 200 e paths vuoto. Preflight CORS consentito per entrambe le origini locali, con credenziali e header auth/versioni; origine non elencata rifiutata, header di versione esposti. Lettura tramite get_db di 4 utenti/7 appuntamenti, UTC/READ COMMITTED e restituzione della connessione al pool riuscite. Connessione di prova locale amministrativa + SET LOCAL ROLE, senza password TCP. Nessuna modifica ai dati, libreria, endpoint o file di test aggiunto.

**Non verificati cookie reali, login, refresh o CSRF: non sono ancora implementati.** Le verifiche del 27/28 novembre documentano le versioni precedenti, compresi Settings e lifespan ora rimossi.

## Avvio CLI FastAPI — 30 novembre 2026

Installati fastapi-cli 0.0.34 e 13 dipendenze indirette nella .venv WSL, registrando tutte le versioni in requirements.txt. Versioni preesistenti conservate; nessun FastAPI Cloud installato. pip check riuscito e corrispondenza di tutti i pin con l'ambiente verificata. Il file requirements contiene extras: per l'installazione si usa `-r requirements.txt`, non `-c requirements.txt` (pip rifiuta extras nei constraints).

main.py filtra tutti i record del logger uvicorn.access. La sola proprietà disabled=True, inizialmente proposta, veniva annullata dalla riconfigurazione di fastapi run: la prova ha rilevato il problema e il filtro lo risolve per entrambi i comandi. README e architettura aggiornati con avvio dev/run e configurazione invariata via os.environ.

Verificati con processi temporanei su porte locali libere: avvio/arresto puliti di fastapi run, fastapi dev e Uvicorn diretto; HTTP 200 per docs/redoc/openapi, paths vuoto; assenza di access log anche per una richiesta con query di controllo; reload effettivo di dev dopo modifica del timestamp di main.py. L'assenza di JWT_ACCESS_SECRET impedisce correttamente l'avvio CLI. Tutti i processi sono stati arrestati. Prove con variabili temporanee e URL DB inutilizzabile: nessun collegamento o modifica al database, nessuna prova di autenticazione, nessuna suite o endpoint aggiunto.

## Funzioni password — 30 novembre 2026

Creato app/core/security.py con il codice approvato: PasswordHash.recommended(), hash_password e verify_password. Verifica manuale temporanea nella virtualenv WSL: hash Argon2id generato, password corretta accettata, password errata e password con spazio aggiunto rifiutate. Nessun accesso al database, nuova dipendenza, endpoint o file di test. In questo primo intervento JWT e flussi di autenticazione non erano ancora implementati. Non ripetute le prove HTTP, poiché il modulo non è ancora collegato all'app.

## Creazione access JWT — 30 novembre 2026

Aggiunta create_access_token con il codice approvato: riceve ID utente, UUID sessione tecnica, token_version e scadenza della sessione come datetime UTC; restituisce token firmato HS256 ed expires_in. Durata massima 3600 secondi, limitata dalla scadenza della sessione; ValueError per sessione già scaduta. Claim sub, sid, token_version, iss, aud=access, type=access, iat ed exp. Importa config: ora anche l'import di security.py richiede le variabili d'ambiente obbligatorie.

Verifica manuale temporanea nella virtualenv: firma e claim decodificati con PyJWT, durata 3600 secondi con sessione lunga e 600 secondi con sessione vicina alla scadenza; chiave refresh e audience refresh rifiutate da PyJWT; sessione scaduta e scadenza al secondo corrente rifiutate dalla funzione. Ricontrollate le funzioni password. Chiavi casuali e token solo in memoria, nessun accesso al database, nuova dipendenza o file di test. In questo intervento la verifica JWT era soltanto nel comando di prova; la funzione applicativa è stata aggiunta nell'intervento successivo descritto sotto. Nessuna prova HTTP ripetuta: il modulo non è ancora collegato alle rotte.

## Verifica access JWT — 30 novembre 2026

Aggiunta decode_access_token con il codice approvato: PyJWT controlla firma HS256 con JWT_ACCESS_SECRET, issuer, audience access, date e presenza degli otto claim; un controllo esplicito richiede type=access. Restituisce il payload e lascia propagare le eccezioni PyJWT. Nessun nuovo import o pacchetto.

Verifica manuale temporanea nella virtualenv: token emesso da create_access_token decodificato correttamente; rifiutati 16 casi negativi (token malformato, firma/algoritmo/issuer/audience/type errati, scadenza trascorsa, iat futuro e ciascuno degli otto claim mancante). Chiavi e token solo in memoria, nessun accesso al database, endpoint o file di test. Nessuna prova HTTP ripetuta: il modulo non è ancora collegato alle rotte.

Limiti approvati: require verifica la presenza, non il formato dei claim applicativi. Validazione di ID/UUID/token_version, utente attivo, versione corrente, appartenenza e stato della sessione restano alla dipendenza di autenticazione. Non tradurre automaticamente ExpiredSignatureError in access_token_expired prima di aver distinto revoche e altri stati invalidi secondo il contratto API. Questa funzione da sola non autentica una richiesta.

## Errore applicativo e schemi — 30 novembre 2026

Creato app/core/errors.py con la sola classe AppError approvata: code, message, details facoltativi con lista vuota per default. Verifica manuale temporanea nella virtualenv: sollevamento/cattura, messaggio, dettagli espliciti e indipendenza delle liste predefinite riusciti. Nessun accesso al database, configurazione richiesta, nuova dipendenza o file di test.

Creati successivamente app/schemas/common.py con ErrorDetail, ErrorBody e ErrorRead approvati e app/schemas/__init__.py vuoto. Verifica manuale temporanea nella virtualenv: JSON concordato con e senza dettagli, liste predefinite indipendenti, dettaglio privo di reason rifiutato. Nessun collegamento alle rotte, accesso al database, nuova dipendenza o file di test. La traduzione degli errori in risposte HTTP resta da implementare; nessuna prova HTTP ripetuta.

Sequenza proposta per completare il passo 4: errore comune (concluso), schemi errori (conclusi), gestori HTTP, dipendenza di autenticazione/ruoli, JWT refresh, schemi auth/profilo, servizio login/profilo, servizio refresh/logout, servizio cambio password, rotte/cookie/Origin e collegamento all'app; infine verifica Postman. Restano circa 8 proposte, da approvare singolarmente; i blocchi lunghi potranno essere divisi. La sequenza non autorizza l'implementazione dei blocchi successivi.

## Problemi e prossimo passo

Nessun blocco aperto della semplificazione approvata; nessun cambiamento allo schema o al trasporto dei token. Costanti e modalità di configurazione aggiornate nei documenti 01–04 e nel README. La nuova organizzazione tecnica e il ciclo di vita del pool sono documentati in 02-architettura-tecnica.md. Configurare le variabili nella shell di avvio seguendo il README; non copiare segreti in chat o nei file versionati.

**Prossimo: proposta per i gestori HTTP degli errori in app/api/error_handlers.py, da mostrare prima di qualsiasi modifica.** Sono state approvate e implementate soltanto le due funzioni password, create_access_token, decode_access_token, AppError e gli schemi ErrorDetail/ErrorBody/ErrorRead; nessuna autorizzazione generale ai restanti file del passo 4. Il proprietario richiede il minimo indispensabile e codice il più semplice possibile, procedendo per piccole proposte approvate. Non ripetere gli interventi già conclusi. Leggere le sezioni auth di 01–04 e verificare il codice. Ambito previsto: login, access JWT 60 minuti, refresh rotante, logout, profilo, cambio password, dipendenze E/P ed errori comuni. Seguire la separazione approvata fra Session breve di autenticazione e Session pulita del caso d'uso, con commit prima delle risposte. Non iniziare account/ragazzi del passo 5.

## Versionamento riservato al proprietario

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.

Alla ripresa del 30 novembre erano ancora presenti le modifiche non versionate del passo 3 e delle semplificazioni precedenti (app/db e app/models non tracciate); sono state preservate. L'assistente ha applicato soltanto la semplificazione approvata e aggiornato la documentazione, senza staging/commit/push. Verificare nuovamente lo stato in lettura nelle riprese.

All'inizio del successivo intervento CLI, git status risultava pulito. L'intervento modifica soltanto app/main.py, requirements.txt, README.md, docs/02-architettura-tecnica.md e questo file, oltre ai pacchetti installati nella .venv. Nessuna operazione di versionamento eseguita dall'assistente.
