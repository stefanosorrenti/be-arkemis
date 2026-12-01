# Stato dei lavori e istruzioni di ripresa

## Perimetro MVP aggiornato — 1 dicembre 2026

Decisione del proprietario per ridurre i tempi: account educatori limitati a elenco e creazione, con GET /educators per la selezione. Modifica, disattivazione/riattivazione e reset password degli account sono fuori MVP. L'intera area documenti PDF è fuori MVP: upload, download, sostituzione, eliminazione, associazioni, classificazione, filtri, storage e relative prove.

Restano invariati ragazzi (incluse archiviazione/riattivazione e assegnazioni), materie e tipologie, agenda, presenze e attività, con permessi, versioni, vincoli e verifica finale. Le precedenti decisioni sulle funzioni auth rinviate restano valide. I dettagli delle funzioni escluse sono conservati come progetto futuro: le precedenti etichette P0 e i casi di accettazione riferiti a esse non sono requisiti dell'MVP corrente. Questa decisione prevale sui riepiloghi precedenti.

Nessuna rimozione di tabelle, modelli, dati, configurazione o dipendenze già presenti. Restano i controlli sugli account inattivi e le eccezioni storiche; non si aggiunge una procedura alternativa di amministrazione account. I cataloghi conservano i vincoli sui riferimenti esistenti, anche documentali, senza implementare flussi PDF. Il prossimo lavoro è l'anagrafica ragazzi, con proposta del codice file per file e approvazione prima delle modifiche.

Aggiornato: **1 dicembre 2026**. Questo file permette di riprendere in una nuova chat; riassume stato e accordi senza sostituire le specifiche.

## Punto esatto di ripresa

**Fase 4 — MVP ridotto il 1 dicembre 2026.** Base tecnica, autenticazione essenziale e account (elenco/creazione) completati con prove Postman confermate. StudentCreate, StudentRead, servizio create_student e router POST /students approvati, implementati e collegati all'app. Prove Postman di POST /students confermate riuscite dal proprietario. StudentListParams approvato, implementato e verificato direttamente. Servizi list_students e get_student approvati, implementati e verificati su PostgreSQL. Due rotte GET ragazzi implementate con tutti i nove gruppi di prove Postman confermati riusciti dal proprietario. Prossimo intervento proposto: StudentUpdate per PATCH /students/{student_id}. Modifica/disattivazione/riattivazione/reset password account e intera area PDF fuori MVP. Restano ragazzi, cataloghi, agenda, presenze/attività e verifica finale. Nessuna modifica Python prima della relativa approvazione.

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
- Configurazione os.environ, preceduta dal caricamento del .env della radice tramite python-dotenv (rilevato nel codice il 1 dicembre). Schemas e services confermati, da creare quando servono.
- PostgreSQL esistente, SQL iniziale con dati fittizi, nessuna creazione automatica di schema/account all'avvio.
- Esclusi Docker, Alembic/migrazioni, uv, Ruff, suite/tests/pytest/httpx, pydantic-settings e scripts. python-dotenv, già installato e bloccato in requirements.txt, è ora usato direttamente da config.py per caricare .env. Non anticipare moduli vuoti, frontend o P1.

## Implementato

| Passo completato | Risultato presente |
|---|---|
| 1 — Ambiente e FastAPI | .venv Linux, requirements.txt, main.py con FastAPI/CORS, core/config.py con variabili di modulo e controlli essenziali su os.environ, .gitignore e README |
| 2 — SQL e demo | sql/init.sql: 12 tabelle, vincoli/indici, btree_gist e demo Argon2; eseguito in una transazione su be_arkemis; ruolo be_arkemis_app con accesso ai dati senza privilegi amministrativi |
| 3 — Collegamento e ORM | app/db/base.py e session.py; 12 modelli tipizzati in 8 moduli app/models più registro __init__; main.py semplificato senza lifespan; engine diretto e get_db con Session; README e specifiche aggiornati |

**Implementato del passo 4:** hash_password e verify_password con pwdlib/Argon2 e create_access_token/decode_access_token con PyJWT/HS256, tutte in app/core/security.py; classe AppError in app/core/errors.py con code, message e details; schemi ErrorDetail, ErrorBody e ErrorRead in app/schemas/common.py (inutilizzati nel traguardo ridotto). Blocco 1 essenziale: LoginRequest/TokenRead in schemas/auth.py, UserRead in schemas/user.py e validation_error_handler in api/error_handlers.py registrato in main.py. Blocco 2: get_current_user, require_educator e require_pedagogist in app/api/dependencies.py. Blocco 3: login, get_profile e logout in app/services/auth.py. Blocco 4: tre rotte in app/api/v1/routers/auth.py, router v1 e collegamento a main.py.

**Traguardo essenziale implementato:** rotte login/profilo/logout, dipendenze/servizi, conversione PermissionError in 401, no-store e verifiche HTTP. Resta la prova nell’interfaccia Postman. **Rinviati:** refresh/cookie e Origin/Referer correlati, cambio password personale, formato uniforme degli errori. AppError e schemi comuni restano inutilizzati. Gli altri domini e i PDF restano ai passi successivi. OpenAPI espone soltanto i tre percorsi auth.

Engine lazy sincrono creato direttamente in db/session.py: READ COMMITTED, UTC, pool_pre_ping, timeout connessione 5 secondi. get_db usa with Session(engine, autoflush=False, expire_on_commit=False) e yield; nessuna factory. main.py configura modelli e app con istruzioni in sequenza, senza asynccontextmanager/lifespan. Non si conservano impostazioni/engine in app.state: main.py e db/session.py importano direttamente il modulo config. L'engine è definito in db/session.py e usato da get_db e dalla Session breve in api/dependencies.py, senza import in main.py; il pool dura quanto il processo, senza dispose automatico alla chiusura della sola app. base.py conserva DeclarativeBase e convenzione dei nomi PK per allinearsi allo SQL. core/config.py usa variabili in maiuscolo, required() e semplici if; Settings/dataclass/load_settings rimossi. L'import del modulo richiede le cinque variabili obbligatorie sotto indicate e legge l'ambiente una volta per processo. Il servizio futuro possiederà session.begin(); chiudere la Session non effettua commit. Nessun create_all o onupdate automatico di versioni/autori. ActivityStudent.activity scrive session_id; participation è viewonly con join composto. Cascata solo sulle associazioni di attività/documenti; storico RESTRICT.

## Configurazione approvata — 30 novembre 2026

- Ambiente: DATABASE_URL, JWT_ACCESS_SECRET, JWT_REFRESH_SECRET, ALLOWED_ORIGINS e STORAGE_ROOT obbligatorie; COOKIE_SECURE facoltativa (true per default, false per HTTP locale).
- Costanti nel codice: issuer be-arkemis, access 60 minuti, refresh 7 giorni assoluti, PDF 10000000 byte e log INFO. APP_ENV e override d'ambiente delle costanti non vengono più letti.
- ALLOWED_ORIGINS si divide sulle virgole, eliminando gli spazi esterni. Nessun controllo dettagliato sul formato delle origini o incrociato ambiente/cookie: configurare origini esplicite, senza wildcard, HTTPS e Secure in produzione. Restano controlli su obbligatorietà, prefisso DB, segreti distinti di almeno 32 byte, booleano cookie e percorso assoluto.
- Configurazione invariata: JWT_REFRESH_SECRET, COOKIE_SECURE e CORS allow_credentials=True restano nel codice. **Il refresh in cookie HttpOnly e i controlli Origin/Referer sono ora rinviati**; il traguardo essenziale non emette cookie. Nessun ritorno alla proposta di refresh JSON/CORS wildcard.
- config.py carica il .env della radice con load_dotenv, senza sovrascrivere variabili già esportate. Riavviare il processo dopo cambiamenti alle variabili o al file; usare i comandi aggiornati nel README. Nessun segreto scritto nel repository.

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

Limiti approvati: require verifica la presenza, non il formato dei claim applicativi. Validazione di ID/UUID/token_version, utente attivo, versione corrente, appartenenza e stato della sessione restano alla dipendenza di autenticazione. La precedente distinzione di codici scadenza/revoca per il rinnovo automatico è rinviata con il refresh: nel traguardo essenziale è sufficiente un 401 generico, senza rinnovo. Questa funzione da sola non autentica una richiesta.

## Errore applicativo e schemi — 30 novembre 2026

Creato app/core/errors.py con la sola classe AppError approvata: code, message, details facoltativi con lista vuota per default. Verifica manuale temporanea nella virtualenv: sollevamento/cattura, messaggio, dettagli espliciti e indipendenza delle liste predefinite riusciti. Nessun accesso al database, configurazione richiesta, nuova dipendenza o file di test.

Creati successivamente app/schemas/common.py con ErrorDetail, ErrorBody e ErrorRead approvati e app/schemas/__init__.py vuoto. Verifica manuale temporanea nella virtualenv: JSON concordato con e senza dettagli, liste predefinite indipendenti, dettaglio privo di reason rifiutato. Nessun collegamento alle rotte, accesso al database, nuova dipendenza o file di test. La traduzione degli errori in risposte HTTP resta da implementare; nessuna prova HTTP ripetuta.

## Perimetro essenziale approvato — 30 novembre 2026

La precedente sequenza di dieci proposte è sostituita da quattro blocchi:
1. **Completato e verificato:** schemi LoginRequest/TokenRead/UserRead e unico gestore 422 generico registrato nell'app. Gli altri errori useranno HTTPException standard nei blocchi successivi.
2. **Completato e verificato direttamente:** identità e permessi in api/dependencies.py. Letture esplicite db.get(User, ...) e db.get(AuthSession, ...) nella Session breve separata; ruoli educator/pedagogist. Integrazione nelle rotte al blocco 4.
3. **Completato e verificato direttamente:** login, get_profile e logout in services/auth.py. Login e logout con transazioni/blocchi; profilo in sola lettura senza ricontrollo della sessione. Sessioni di 60 minuti senza rinnovo; ritorno dal servizio dopo commit. Verifiche con savepoint e rollback esterno, non commit persistenti.
4. **Implementato e verificato via HTTP:** rotte e collegamento all’app; prova nell’interfaccia Postman ancora da eseguire.

Rinviati refresh rotante/cookie/Origin, cambio password personale (da riprendere prima dell'uso reale) e gestione uniforme ErrorRead. Non cancellare AppError o gli schemi già approvati: restano inutilizzati. Conservare tabella auth_sessions, modelli, config e funzioni JWT esistenti. Errori standard HTTPException; nessuna mappa generale codice/status. Il nuovo traguardo non chiude le parti rinviate del perimetro originario.

Alla conferma del perimetro sono stati aggiornati README e specifiche 01–04, senza modifiche Python. Successivamente è stato approvato e implementato il blocco 1, con gli esiti sotto riportati.

## Blocco 1 essenziale — 30 novembre 2026

Creati app/schemas/auth.py, app/schemas/user.py, app/api/error_handlers.py e app/api/__init__.py vuoto; registrato in main.py il solo gestore RequestValidationError. Codice identico alla proposta approvata. LoginRequest rifiuta campi aggiuntivi, valida email e password 12–128 senza trim; TokenRead descrive token/tipo/durata; UserRead serializza i nove campi pubblici dal modello ORM. Il gestore restituisce sempre 422 con {"detail": "I dati inviati non sono validi."}, senza leggere o riportare input/contesto. Normalizzazione completa dell'email in minuscolo resta al futuro servizio.

Verifica manuale temporanea nella virtualenv: accettate lunghezze 12 e 128 e conservati gli spazi della password; rifiutati sei casi invalidi (11/129 caratteri, email non valida, campo aggiuntivo, password mancante o numerica). Il gestore chiamato direttamente con le eccezioni contenenti gli input ha restituito soltanto il JSON generico. Verificati TokenRead, serializzazione di un User ORM transitorio senza hash/token_version e registrazione del gestore nell'app. CLI avviata/arrestata su porta libera; docs/redoc/openapi HTTP 200 e paths vuoto, percorso auth ancora 404. Nessun accesso al database, endpoint provvisorio, nuova libreria o file di test. Il 422 attraverso una reale rotta auth sarà provato nel blocco 4; qui gli schemi e il gestore sono stati verificati direttamente.

## Blocco 2 essenziale — 30 novembre 2026

Creato app/api/dependencies.py con il codice approvato e la semplificazione concordata: HTTPBearer(auto_error=False), get_current_user con letture separate via db.get, controlli su utente attivo, token_version, appartenenza della sessione, revoked_at ed expires_at. Errori auth uniformi 401 con WWW-Authenticate: Bearer; ruolo errato 403. Identità restituita come dizionario user_id/role/session_id/token_version, senza oggetti ORM. La Session(engine) viene chiusa prima del caso d'uso; get_db resta separato, per non condividere una transazione avviata dalle letture auth. Nessuna nuova libreria, modifica di schema o rotta.

Verifica manuale temporanea nella virtualenv: 13 casi negativi di token/claim rifiutati con 401, tre header mancanti/malformati gestiti dal lettore Bearer, permessi dei due ruoli verificati in entrambe le direzioni. Su PostgreSQL, connessione amministrativa locale con SET LOCAL ROLE be_arkemis_app: quattro righe auth_sessions temporanee in una transazione esterna, chiamate dirette con Session legata alla connessione della prova; verificate due identità valide e sette rifiuti (versione errata, sessione altrui/scaduta/revocata/inesistente, utente inattivo/inesistente). Rollback eseguito e confronto successivo di utenti/sessioni invariato. Verificati ritorno al pool dopo un rifiuto con engine e Session del caso d'uso inizialmente priva di transazione. Nessuna password TCP utilizzata, endpoint provvisorio o file di test. OpenAPI ancora senza paths. Non è una prova HTTP o di concorrenza: integrazione delle dipendenze e ricontrolli nei servizi restano ai blocchi 3–4.

## Blocco 3 essenziale — 30 novembre 2026

Creati app/services/auth.py e __init__.py vuoto. Tre sole funzioni, nella variante semplificata approvata: login normalizza email, verifica account/password, blocca User e crea AuthSession da 60 minuti; get_profile legge User senza FOR UPDATE e senza ripetere l'autenticazione già eseguita; logout ricontrolla direttamente utente/versione/sessione, blocca prima User poi AuthSession e imposta revoked_at/updated_at. Nessuna funzione _get_user_and_session. Un profilo già autorizzato può completarsi durante un logout; le richieste successive sono respinte dalla dipendenza. I servizi usano db.begin() e restituiscono dopo commit; PermissionError sarà convertito in HTTP 401 nel router del blocco 4. Nessun aggiornamento users.version/token_version al login/logout.

Verifica manuale temporanea WSL/PostgreSQL con connessione locale amministrativa e SET LOCAL ROLE be_arkemis_app, Session legate a transazione esterna tramite savepoint. Login dei due ruoli, normalizzazione email, tre rifiuti credenziali, durata sessioni 60 minuti, serializzazione profilo senza hash/token_version. Rilevata assenza di FOR UPDATE sul profilo e ordine User/AuthSession nel logout; una seconda connessione ha incontrato il blocco dell'utente con lock_timeout di 250 ms. Errori simulati dopo flush e prima del commit hanno annullato gli inserimenti. Logout: sette rifiuti per stati/identità non validi, revoca della sola sessione corrente, token successivamente rifiutato, altra sessione preservata; confermato il completamento della lettura profilo già autorizzata. User inesistente nel profilo rifiutato.

Rollback esterno conclusivo e confronto completo users/auth_sessions invariato; pool senza connessioni occupate. Nessuna password TCP, nuova libreria, file di test o endpoint provvisorio. OpenAPI ancora vuoto. Non è una prova HTTP/Postman né un commit durevole: le chiamate dei servizi hanno concluso i propri savepoint dentro una transazione poi annullata. Non dichiarare verificata tutta la concorrenza applicativa sulla base della sola prova del blocco di riga.

## Blocco 4 essenziale — 30 novembre 2026

Implementato il codice approvato: app/api/v1/routers/auth.py con tre rotte sincrone; app/api/v1/router.py con prefisso /api/v1; due __init__.py; import e include_router in main.py. Tre try/except locali convertono PermissionError in HTTPException 401 con WWW-Authenticate: Bearer. Login 200 con TokenRead e Cache-Control: no-store; profilo 200 con UserRead; logout 204 con body vuoto dopo commit. Nessuna modifica a servizi, dipendenze, configurazione, schema o librerie.

Verifica temporanea nella virtualenv WSL, Uvicorn su porta locale libera e richieste HTTP via urllib (non Postman/TestClient). PostgreSQL locale tramite identità stefa e SET ROLE be_arkemis_app sulle connessioni della sola prova, current_user verificato; nessuna password TCP utilizzata, nessun override delle dipendenze applicative. OpenAPI: esattamente tre percorsi, login senza requisito Bearer e profilo protetto, risposta 204 senza schema di body; Swagger HTTP 200.

Login e profilo riusciti per educator e pedagogist; email con spazi/maiuscole normalizzata, durata massima 3600 secondi, no-store e nessun cookie. Tre rifiuti credenziali (password errata, account inesistente, inattivo) con 401 generico e header Bearer. Quattro body invalidi con 422 generico senza input. Profilo/logout rifiutano Bearer assente, schema Basic, token malformato e JWT firmato già scaduto (senza attendere 60 minuti o cambiare la durata applicativa).

Logout 204 vuoto; commit della revoca osservato da connessione distinta, richieste successive con token revocato 401 e seconda sessione dello stesso utente ancora valida. Tre sessioni demo realmente salvate/revocate, poi rimosse selettivamente per UUID. Confronto finale completo users/auth_sessions invariato, pool libero e server arrestato. Nessun file di test o suite aggiunto. Queste prove non dimostrano tutta la concorrenza. La prova nell’interfaccia Postman resta da eseguire; 403 HTTP rinviato alle prime rotte riservate, perché le tre rotte auth ammettono entrambi i ruoli.

## Decisioni di ripresa — 1 dicembre 2026

Il perimetro MVP resta quello concordato: passi 5–10 (account/ragazzi, cataloghi, agenda, presenze/attività, PDF e verifica finale). La discussione su una versione ridotta non ha modificato le specifiche. Continuare con codice semplice, proposta file per file e approvazione prima delle modifiche; nessuna autorizzazione automatica al passo 5. La prova Postman non è stata confermata dal proprietario.

Durante la preparazione della nuova chat è stato rilevato in config.py l’import di load_dotenv e il caricamento di Path(__file__).resolve().parents[2] / ".env" prima delle letture. Questa modifica era già presente, non è stata applicata dall’assistente in questa preparazione. .gitignore include .env e .env.*; python-dotenv==1.2.4 è già in requirements.txt. Allineati README e architettura. Non letti i contenuti del .env, non verificati valori o avvio con questa configurazione. Le variabili esportate prevalgono sul file. I segreti JWT sono chiavi di firma distinte dai token restituiti dal login; non generarli nuovamente senza necessità, perché cambiare chiave invalida i token precedenti.

## Problemi e prossimo passo

**Prossimo: eseguire la prova nell’interfaccia Postman descritta nel README.** Il codice del blocco 4 è già approvato, implementato e verificato via HTTP: non riproporlo né richiedere nuovamente autorizzazione. Le parti auth rinviate e il passo 5 richiedono una proposta separata. Configurare l’ambiente con i comandi README, senza copiare segreti in chat o file versionati.

Conservare separazione fra Session breve di autenticazione e Session pulita del caso d'uso, transazioni esplicite, revoca effettiva al logout e controlli E/P. Non iniziare account/ragazzi del passo 5 né le funzioni auth rinviate automaticamente.

## Aggiornamento di ripresa e primo intervento del passo 5 — 1 dicembre 2026

Questo aggiornamento supera le indicazioni precedenti sulla prova Postman ancora da iniziare. Il proprietario ha confermato in chat login/profilo/logout per educator e pedagogist; logout 204 vuoto e successivi profilo/logout 401; password errata/account inattivo 401; email invalida/password corta/campo extra 422 generico; Bearer assente o malformato 401; logout di una sessione conserva la seconda. Sono esiti riferiti dal proprietario, non nuove prove eseguite dall'assistente. Restano scadenza naturale dopo 60 minuti non confermata e 403 HTTP alle prime rotte riservate. Le sessioni Postman sono revocate tramite logout, non eliminate.

Autorizzata la proposta delle letture users/educators, con approvazione file per file. Approvati e aggiunti in app/schemas/user.py EducatorRead (id, first_name, last_name, is_active, from_attributes) e UserListParams (limit 20, intervallo 1–100; offset >= 0; is_active facoltativo; extra forbid). UserRead invariato. Verifica diretta temporanea nella virtualenv WSL riuscita: valori predefiniti, conversione di query string, cinque input invalidi rifiutati e serializzazione dei soli quattro campi pubblici da attributi. Nessun accesso al database, nuova libreria, file di test o rotta aggiunta. Collegamento HTTP dei parametri non ancora implementato né verificato.

Approvata e aggiunta in app/schemas/common.py la classe Page[T]: items tipizzati, total >= 0, limit tra 1 e 100, offset >= 0; tutti i campi obbligatori. Verifica diretta temporanea nella virtualenv WSL riuscita: import e serializzazione JSON di Page[EducatorRead] con un elemento e i quattro campi attesi. Nessun accesso al database, nuova libreria, file di test o rotta aggiunta. Lo schema non esegue query o conteggi; integrazione HTTP ancora da implementare e verificare.

Approvato e creato app/services/user.py con list_users e list_educators, identiche alla proposta: filtro facoltativo is_active, ruolo educator nella sola seconda funzione, conteggio filtrato e pagina ordinata per last_name/first_name/id, transazione esplicita e risposta Page con schemi pubblici. Verifica diretta temporanea WSL/PostgreSQL riuscita in 24 casi: entrambe le funzioni, filtro omesso/true/false, limiti e offset diversi, pagina oltre i risultati con total conservato, ordinamento confrontato con query SQL, serializzazione senza hash/token_version e soli quattro campi per gli educatori. Verificate chiusura delle transazioni e restituzione delle connessioni al pool. Connessione locale amministrativa con SET LOCAL ROLE be_arkemis_app e transazioni READ ONLY; nessuna password TCP, modifica ai dati, nuova libreria o file di test. Servizi non ancora collegati alle rotte: nessuna nuova verifica HTTP o dei permessi.

Approvato e creato il solo app/api/v1/routers/user.py, identico alla proposta: GET /users con require_pedagogist e Page[UserRead], GET /educators con get_current_user e Page[EducatorRead], UserListParams tramite Query e Session tramite get_db. Verifica temporanea nella virtualenv WSL: import riuscito, OpenAPI del router con due GET, tre parametri query, risposte e requisito Bearer; controllate le dipendenze dichiarate per ciascuna rotta. L'OpenAPI dell'app principale espone ancora soltanto le tre rotte auth: il nuovo router non è collegato. Configurazione temporanea, caricamento .env disabilitato nella sola prova, nessun accesso DB o nuova dipendenza/file di test. Non ancora verificati via HTTP parametri, permessi o risposte delle nuove rotte.

Approvato e applicato il collegamento in app/api/v1/router.py: import user_router e include_router. Le due liste sono ora esposte sotto /api/v1; OpenAPI verificato con cinque percorsi complessivi. Prova HTTP reale temporanea con Uvicorn/urllib e PostgreSQL nella virtualenv WSL: 56 casi di liste/parametri/autenticazione riusciti, oltre a controlli dei default, login/logout dei due ruoli, revoca e 403 dell'educatore su GET /users. Verificati GET /users per il pedagogista, GET /educators per entrambi, filtri omesso/true/false, conteggi, ordine, limiti/offset, pagina vuota con total conservato e campi pubblici esatti; parametri invalidi o aggiuntivi (inclusi q e role) restituiscono 422 generico; Bearer assente/Basic/malformato dà 401 con header Bearer. Il 403 HTTP prima rinviato è quindi verificato.

Configurazione temporanea senza lettura .env, connessione locale amministrativa con SET LOCAL ROLE be_arkemis_app, nessuna password TCP o override delle dipendenze applicative. Due login demo hanno creato sessioni reali, poi revocate via logout e rimosse selettivamente per UUID. Confronto finale completo users/auth_sessions invariato; server arrestato e pool libero. Nessuna nuova libreria, suite o file di test. Non è una prova nell'interfaccia Postman né una verifica della concorrenza. README aggiornato con le prove delle liste.

Il proprietario ha confermato in chat tutti gli otto gruppi di prove Postman: login dei due ruoli, liste/campi/conteggi/ordine, permessi, filtri, paginazione e filtro combinato, parametri invalidi, Bearer assente/malformato con header, logout e revoca. Sono esiti riferiti dal proprietario, distinti dalle prove HTTP dell'assistente. Il precedente 404 era dovuto al server ancora con le sole rotte auth, rilevate tramite OpenAPI; dopo l'indicazione di riavvio le prove sono state confermate riuscite. La scadenza naturale dopo 60 minuti resta da verificare: il proprietario ha esplicitamente consentito di procedere senza attendere questa prova.

Approvato e aggiunto EducatorCreate in app/schemas/user.py nella variante con Annotated e StringConstraints, senza field_validator/classmethod. Nome e cognome ripuliti degli spazi esterni e lunghi 1–100 caratteri; email valida fino a 254 caratteri; password 12–128 senza trim; quattro campi obbligatori, extra rifiutati. Normalizzazione completa dell'email in minuscolo e assegnazione role=educator/is_active=true restano al futuro servizio. Verifica diretta temporanea nella virtualenv WSL riuscita: trim nomi, spazi interni e password conservati, limiti validi; 17 casi invalidi rifiutati (nomi vuoti/lunghi o di tipo errato, email invalida, password corta/lunga/numerica, role/is_active/extra e campi mancanti). Nessun accesso DB, lettura della configurazione, nuova libreria o file di test. POST /users non ancora implementato né verificato via HTTP.

Approvato e aggiunto create_educator in app/services/user.py: transazione esplicita, blocco User dell'attore prima di AuthSession, ricontrollo account/versione/sessione/ruolo, email in minuscolo, hash password, ruolo educator e stato attivo assegnati dal server; risposta UserRead costruita dopo flush e restituita dopo commit. Gestione IntegrityError nella variante semplificata approvata: controllo del solo nome uq_users_email e AppError email_already_exists; gli altri vincoli propagano l'errore originale. AppError è ora usato da questo servizio anche per forbidden; PermissionError resta per autenticazione non valida. Traduzione HTTP ancora da implementare nella rotta, senza introdurre il formato uniforme ErrorRead.

Verifica diretta temporanea WSL/PostgreSQL riuscita: creazione, normalizzazione email, nomi ripuliti, default, hash corretto con spazi password conservati e risposta senza hash/token_version; email duplicata riconosciuta; sette rifiuti auth (account assente/inattivo, versione errata, sessione assente/altrui/scaduta/revocata), ruolo educator rifiutato. Errore simulato dopo flush annulla l'inserimento; violazione di un diverso CHECK propagata come IntegrityError, senza falsa email duplicata. Connessione amministrativa locale con SET LOCAL ROLE be_arkemis_app, sessioni legate a savepoint dentro transazione esterna poi annullata: users/auth_sessions invariati al confronto finale, pool libero. Le sequenze possono avanzare anche con rollback. Configurazione temporanea, nessuna lettura .env, password TCP, nuova libreria o file di test. Non è una verifica HTTP, di commit durevole o di concorrenza.

Approvata e aggiunta in app/api/v1/routers/user.py la rotta POST /users, nella variante richiesta senza `from None`: EducatorCreate, require_pedagogist, chiamata al servizio esistente, risposta 201 UserRead e header X-Resource-Version dopo commit. Traduzione locale di PermissionError in 401 con WWW-Authenticate: Bearer e di AppError forbidden/email_already_exists in 403/409; gli altri AppError propagano. Formato standard detail, validazione 422 esistente e GET invariate. Router già collegato sotto /api/v1.

Verifica temporanea nella virtualenv WSL riuscita: sintassi, import dell'app, OpenAPI POST con 201 e Bearer; chiamate dirette alla funzione con servizio sostituito soltanto in memoria per controllare risposta/header, conversione 401/403/409 e propagazione di AppError inatteso. Nessun accesso DB, lettura .env, nuova libreria o file di test. Non è una verifica HTTP, dei permessi reali o di commit durevole. L'avvio WSL inizialmente negato dal sandbox è riuscito con esecuzione autorizzata fuori sandbox.

Il proprietario ha confermato riusciti tutti gli otto gruppi di prove Postman di POST /users: creazione 201 con campi pubblici, normalizzazione e header X-Resource-Version; email duplicata 409; educatore rifiutato con 403; token assente/errato 401 con header Bearer; otto casi di validazione 422 generica; account salvato una sola volta e account delle richieste rifiutate assente; login/profilo/logout del nuovo educatore; POST con token revocato 401 con header Bearer. Sono esiti riferiti dal proprietario, non nuove prove eseguite dall'assistente. L'account di prova resta nel database e la sua sessione è stata revocata tramite logout. Non è una verifica della concorrenza; la scadenza naturale dopo 60 minuti resta non confermata come già concordato.

**POST /users completato e prove Postman confermate. Area account conclusa per il nuovo MVP. Prossimo intervento: anagrafica ragazzi, a partire dalla proposta di StudentCreate.** PATCH utenti e reset password esclusi insieme all'intera area PDF dalla decisione del proprietario del 1 dicembre 2026. Aggiornati specifiche 01–04, piano e README; nessun codice, database o configurazione modificato. Prima del prossimo intervento rileggere specifiche e codice; procedere ancora file per file con proposta e approvazione prima delle modifiche.

## Anagrafica ragazzi — primo schema approvato

Creato app/schemas/student.py con il solo StudentCreate, identico alla proposta approvata: cinque campi obbligatori, extra forbid, testi con trim e limiti 100/100/150/30, educator_id intero strict positivo entro BIGINT. Verifica diretta temporanea nella virtualenv WSL riuscita: trim, spazi interni conservati, limiti validi e 37 input invalidi rifiutati (testi vuoti/lunghi/tipo errato, ID invalidi inclusi stringhe/float/booleani, campi mancanti e aggiuntivi). Nessun accesso DB, import configurazione, nuova libreria o file di test. Non è una verifica HTTP; controllo di esistenza/ruolo/stato dell'educatore rimane al futuro servizio. Nessuna rotta ragazzi aggiunta.

Approvato e aggiunto StudentRead nello stesso file: campi pubblici del contratto, educator come EducatorRead, is_archived, archived_at nullable, timestamp e version. Nessun from_attributes sullo schema: il futuro servizio costruirà esplicitamente la risposta e calcolerà is_archived da archived_at. Verifica diretta temporanea nella virtualenv WSL riuscita per risposte di ragazzo attivo e archiviato: campi JSON esatti, soli quattro campi pubblici dell'educatore, null e date UTC serializzati correttamente. Nessun accesso DB/configurazione, nuova libreria o file di test. Non è una verifica HTTP o del futuro calcolo nel servizio.

Approvata l'estrazione in app/services/auth_checks.py di check_actor e check_auth_session con tutti i controlli precedenti: esistenza/stato/versione account, esistenza/appartenenza/revoca/scadenza sessione. Funzioni senza query o transazioni, con PermissionError e messaggio invariato. Riutilizzate in services/user.py (create_educator), services/auth.py (logout) e api/dependencies.py (get_current_user, con conversione locale in 401 e header Bearer). Letture e ordine dei blocchi restano nei chiamanti; ruolo resta specifico del caso d'uso. Login e profilo mantengono i controlli differenti già approvati.

Verifica temporanea nella virtualenv WSL riuscita: 24 scenari diretti nei tre chiamanti (valido e sette rifiuti account/sessione), rifiuto del ruolo educator nella creazione account, ordine delle letture e flag di blocco, risposta pubblica, timestamp logout, messaggio/header 401, import app e OpenAPI. Database e decodifica JWT sostituiti solo in memoria; nessun accesso DB reale, lettura .env, nuova libreria o file di test. Non sono nuove prove HTTP/PostgreSQL o di concorrenza. I precedenti esiti Postman precedono questa estrazione.

Approvato e creato app/services/student.py con create_student: for sugli ID distinti e ordinati di attore/educatore, blocchi User prima di AuthSession, riuso check_actor/check_auth_session, ruolo educator per chi opera, verifica esistenza/ruolo/stato attivo dell'educatore assegnato. Inserimento e risposta StudentRead esplicita nella transazione, restituzione dopo commit. Omonimi ammessi; AppError forbidden/not_found/invalid_educator/inactive_resource e PermissionError da tradurre nella futura rotta. Nessuna rotta ragazzi aggiunta.

Verifica diretta temporanea WSL/PostgreSQL riuscita: assegnazione a sé e ad altro educatore in entrambe le direzioni degli ID, omonimi, trim e default, risposta con soli campi pubblici e date con fuso, undici rifiuti (sette auth, ruolo attore, educatore assente/ruolo errato/inattivo), rollback su errore simulato dopo flush. Connessione amministrativa locale con SET LOCAL ROLE be_arkemis_app, Session legate a savepoint dentro transazione esterna annullata; confronto finale completo users/auth_sessions/students invariato e pool libero. Le sequenze possono avanzare anche con rollback. Nessuna lettura .env, password TCP, nuova libreria o file di test. Non è una verifica HTTP, di commit durevole o di concorrenza.

Approvato e creato app/api/v1/routers/student.py, identico alla proposta senza from None: POST /students con StudentCreate, require_educator, get_db, risposta 201 StudentRead e header X-Resource-Version; traduzione PermissionError in 401 con header Bearer e AppError forbidden/not_found/invalid_educator/inactive_resource in 403/404/409. AppError inattesi propagano; validazione 422 resta al gestore esistente.

Verifica temporanea nella virtualenv WSL riuscita: import, OpenAPI del router isolato con POST/201/Bearer e schemi attesi, dipendenza require_educator, risposta/header e cinque conversioni degli errori tramite servizio sostituito soltanto in memoria, propagazione AppError inatteso. Confermata assenza di /api/v1/students nell'OpenAPI dell'app principale. Nessun accesso DB, lettura .env, nuova libreria o file di test. Non è una verifica HTTP o dei permessi reali.

Approvato e applicato il collegamento in app/api/v1/router.py: import student_router e include_router. OpenAPI dell'app verificato con sei percorsi e sette operazioni, inclusa POST /api/v1/students con risposta 201 e Bearer. Verifica HTTP reale con Uvicorn temporaneo: OpenAPI 200; POST senza token e con token malformato restituisce 401 con messaggio generico e WWW-Authenticate: Bearer. Server arrestato. Configurazione temporanea, nessuna lettura .env o accesso DB. Non verificati via HTTP i casi autenticati in questo intervento.

Il proprietario ha confermato riusciti tutti gli otto gruppi di prove Postman di POST /students: creazione con campi/header, assegnazione ad altro educatore, omonimi con nuovo ID, pedagogista 403, riferimenti inesistenti/non assegnabili 404/409, token assente/errato 401, quattordici casi di validazione 422 e logout/token revocato. Sono esiti riferiti dal proprietario, non nuove prove eseguite dall'assistente. I ragazzi creati restano nel database. POST /students completato per il flusso verificato; concorrenza non verificata.

Autorizzata la proposta delle GET /students e /students/{student_id}, per entrambi i ruoli, sempre file per file. Approvato e aggiunto StudentListParams in app/schemas/student.py, identico alla proposta: limit 20 (1–100), offset 0 (>= 0), state active/archived/all con default active, q facoltativo con trim e lunghezza 1–100, extra forbid. Verifica diretta temporanea nella virtualenv WSL riuscita: default, conversione di query string numeriche, tre stati, limiti validi, trim e spazi interni conservati; 16 input invalidi rifiutati, inclusi educator_id e parametri extra. Nessun accesso DB/configurazione, nuova libreria o file di test. Non è una verifica HTTP: ricerca, paginazione e filtro non ancora collegati a servizi o rotte.

Approvati e aggiunti list_students e get_student in app/services/student.py, identici alla proposta. Funzione privata _student_read condivisa anche con create_student; nessuna modifica alla logica di creazione. Lista con filtro active/archived/all, ricerca case-insensitive sul nome completo con icontains(autoescape=True), conteggio filtrato, ordine cognome/nome/ID e paginazione. joinedload carica l'educatore insieme al ragazzo. Dettaglio anche archiviato, AppError not_found se assente. Transazioni esplicite; servizi non ancora collegati alle GET.

Verifica temporanea WSL/PostgreSQL riuscita: 81 combinazioni di stato/ricerca/paginazione confrontate con SQL indipendente, ricerca letterale di %, _, / e backslash, pagina oltre i risultati con total conservato, serializzazione pubblica, dettaglio attivo/archiviato anche con educatore inattivo, ID inesistente e confronto risposta creazione/dettaglio dopo estrazione della funzione. Confermate due SELECT per lista e una per dettaglio, senza query per ogni educatore. Il primo tentativo si è fermato per un parametro NULL senza tipo nella sola query di confronto; corretto con CAST e ripetuto con esito positivo, senza modifica al codice applicativo. Connessione amministrativa locale con SET LOCAL ROLE be_arkemis_app, dati temporanei/savepoint e rollback esterno; confronto finale completo users/auth_sessions/students invariato e pool libero. Le sequenze possono avanzare. Nessuna lettura .env, nuova libreria o file di test. Non è una verifica HTTP, di commit durevole o di concorrenza.

Approvate e aggiunte GET /students e GET /students/{student_id} in app/api/v1/routers/student.py: Page[StudentRead] con StudentListParams via Query, dettaglio StudentRead con traduzione AppError not_found in 404, get_current_user per entrambi i ruoli. Router già collegato. Su richiesta esplicita del proprietario, student_id usa il solo int, senza Path e senza controlli di positività/limite BIGINT; 0 e negativi arrivano al servizio, valori non interi sono rifiutati da FastAPI. Eccezione al contratto documentata in 04-api.md; un valore fuori BIGINT può produrre errore DB non gestito.

Verifica temporanea WSL riuscita: OpenAPI con sette percorsi/nove operazioni, quattro parametri della lista e ID senza limiti aggiuntivi. HTTP reale su Uvicorn temporaneo: quattro casi token assente/malformato sulle due GET danno 401 con header Bearer. Con identità e servizi sostituiti solo in memoria: entrambi i ruoli 200, tre casi not_found 404, dieci casi di validazione 422 generica, conversione parametri e serializzazione. Nessun accesso DB o lettura .env, server arrestato, nessuna libreria o file di test. Non è verifica integrata dei flussi autenticati con PostgreSQL: da completare in Postman; verifiche dirette dei servizi DB descritte sopra.

Il proprietario ha confermato riusciti tutti i nove gruppi di prove Postman delle GET ragazzi: lista/campi, stati/conteggi, ricerca, paginazione/filtri combinati, dettaglio attivo/archiviato, accesso pedagogista, ID inesistenti/non numerici, query non valide e token assente/errato/revocato. Sono esiti riferiti dal proprietario, non nuove prove eseguite dall'assistente. Lista e dettaglio completati per i flussi verificati.

Prossimo intervento proposto: PATCH /students/{student_id}, iniziando dallo schema StudentUpdate, per modifica dati, riassegnazione e archiviazione/riattivazione. Rileggere specifiche e codice; proporre file per file e attendere approvazione prima delle modifiche. PATCH ragazzi non ancora implementata; nessuna autorizzazione automatica al passo successivo.

## Versionamento riservato al proprietario

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.

Alla ripresa del 30 novembre erano ancora presenti le modifiche non versionate del passo 3 e delle semplificazioni precedenti (app/db e app/models non tracciate); sono state preservate. L'assistente ha applicato soltanto la semplificazione approvata e aggiornato la documentazione, senza staging/commit/push. Verificare nuovamente lo stato in lettura nelle riprese.

All'inizio del successivo intervento CLI, git status risultava pulito. L'intervento modifica soltanto app/main.py, requirements.txt, README.md, docs/02-architettura-tecnica.md e questo file, oltre ai pacchetti installati nella .venv. Nessuna operazione di versionamento eseguita dall'assistente.
