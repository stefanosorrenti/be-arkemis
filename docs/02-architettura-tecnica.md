# Architettura tecnica e piano di implementazione

## MVP FLUSSO BASIC — aggiornato il 2 dicembre 2026

Obiettivo della demo: ragazzo → appuntamento con ragazzi associati → prima registrazione esito/presenze e sessione automatica → inserimento, consultazione ed eliminazione delle attività svolte → consultazione delle attività con i ragazzi associati; storico filtrato del ragazzo rinviato.

Inclusi: gestione ragazzi già completata; agenda con creazione, elenco, dettaglio e annullamento; prima registrazione delle presenze con esito completed/no_show e creazione automatica della sessione se esiste almeno un presente; creazione, elenco completo paginato senza filtri ed eliminazione delle attività svolte. I filtri student_id e session_id e lo storico filtrato del ragazzo sono rinviati. L'annullamento resta distinto dall'archiviazione del ragazzo. Nessun CRUD autonomo delle sessioni. Ulteriore semplificazione approvata: outcome accetta solo la prima registrazione da scheduled; anche le ripetizioni identiche sono rifiutate. Si controlla prima la versione: se superata, 409 stale_version; con versione corrente e stato diverso da scheduled, 409 invalid_appointment_state. Ogni registrazione riuscita restituisce 201, senza risposta alternativa 200. La ripetizione dell'annullamento resta consentita con versione corrente. Per correggere una prenotazione scheduled si può annullarla e ricrearla; per correggere un'attività si può eliminarla e reinserirla.

Materie e tipologie di attività sono cataloghi precompilati nel database, da consultare e selezionare. Le loro scritture sono escluse dalla demo: le POST e la PATCH materie già implementate restano disponibili, senza rimozione o disabilitazione; non si completa la gestione dei cataloghi. Le prove Postman della PATCH materie restano non confermate e non bloccano questo MVP. ActivityType è una voce di catalogo; Activity è un'attività svolta, per cui restano incluse creazione, lettura ed eliminazione, mentre la modifica è rinviata.

Rinviati: modifica degli appuntamenti scheduled, correzioni delle presenze già registrate (incluse transizioni completed/no_show e rimozione della sessione vuota tramite outcome), modifica delle attività, completamento delle scritture dei cataloghi, DELETE appuntamenti e rettifica storica di data/orario/educatore, PDF, ampliamenti account/auth e funzionalità P1. Restano disponibili elenco/creazione educatori e account demo. La progettazione delle funzioni rinviate è conservata, ma non costituisce un obbligo della demo.

Restano obbligatori permessi, revoca auth, versioni, transazioni, limiti, conflitti di orario, coerenza dei partecipanti/presenti, tracciabilità e primo utilizzo dei cataloghi. Si conservano tabelle, modelli, dati, dipendenze e codice esistenti; nessun reset del database o riesecuzione di init.sql. Usare dati fittizi senza legare il codice a ID o nomi demo.

La riduzione approvata il 2 dicembre prevale sui perimetri precedenti e sulle etichette P0 delle funzioni ora rinviate. Activity è un'attività svolta: nel BASIC si implementano creazione, lettura ed eliminazione, non il CRUD completo. Priorità: dettaglio e annullamento appuntamenti → prima registrazione presenze/sessione → attività → verifica integrata. Metodo invariato: codice semplice, proposta e approvazione file per file, piccoli passi con spiegazione.

Stato: Fase 4, primo momento completato. Piano e metodo approvati il 25 novembre 2026, integrati con correzioni storiche, versioni, tracciabilità minima e limiti approvati il 26 novembre 2026. Schemas e services confermati, scripts escluso, configurazione tramite os.environ. Secondo momento: passi 1–3 autorizzati e completati il 27 novembre 2026. Baseline aggiornata dal proprietario a Python 3.12/PostgreSQL 16 esistenti. Ultimo aggiornamento: 30 novembre 2026 (perimetro auth ridotto approvato; refresh/cookie e cambio password personale rinviati). Stato implementato e verifiche in [05-stato-lavori.md](05-stato-lavori.md).

Questo documento descrive scelte tecniche e struttura prevista. Il 27 novembre 2026 il proprietario ha autorizzato e concluso i passi 1–3: ambiente, app/configurazione, SQL/demo e collegamento/modelli ORM. Le API e i servizi di dominio restano subordinati all'autorizzazione dei rispettivi passi. Le precedenti proposte di Alembic, Docker, uv, Ruff e test automatici sono superate; non fanno parte del progetto.

Riferimenti: [funzionalità](01-funzionalita.md), [database](03-database.md), [API e priorità](04-api.md). I contratti approvati restano validi; le scelte organizzative approvate diventano operative limitatamente al passo autorizzato. Le rotte e i filtri P1 non fanno parte della prima implementazione.

## 1. Architettura proposta

Un monolite modulare: una sola applicazione FastAPI distribuita come un unico backend, con moduli distinti per dominio. PostgreSQL conserva i dati relazionali; un volume privato conserva i PDF. Il frontend React futuro consuma le API, ma non viene implementato qui.

Flusso: richiesta HTTP → dipendenze di autenticazione/autorizzazione e validazione Pydantic → router → servizio applicativo → SQLAlchemy/PostgreSQL e, per i documenti, servizio di storage → schema di risposta → HTTP.

L'architettura a responsabilità separate è approvata. Pydantic controlla il formato, il servizio il comportamento, PostgreSQL l'integrità dei dati. Le cartelle schemas e services sono confermate e non richiedono nuove librerie. Non serve un framework di dependency injection aggiuntivo: si usa Depends di FastAPI.

Non sono previsti microservizi, Redis, Celery, code di messaggi, repository generici, CQRS, event bus o un ORM diverso da SQLAlchemy. Nessun job archivia automaticamente ragazzi o conclude appuntamenti. La scadenza dei token viene verificata quando sono usati, senza un processo periodico obbligatorio.

## 2. Stack, versioni di base e motivazioni

Baseline approvata il 27 novembre 2026: Python 3.12, PostgreSQL 16, SQLAlchemy 2.0 e Pydantic 2. Sostituisce la proposta Python 3.13/PostgreSQL 17 per usare l'ambiente esistente, senza reinstallazioni. Rilevati Python 3.12.3 e PostgreSQL 16.15 in WSL Ubuntu 24.04; le versioni delle librerie sono state risolte nell'ambiente reale e bloccate in requirements.txt, incluse le dipendenze transitive. pip check non rileva incompatibilità; la verifica completa dei vincoli SQL e delle funzionalità resta nei rispettivi passi.

| Componente | Scelta | Motivo |
|---|---|---|
| API | FastAPI | Validazione, dependency injection e OpenAPI integrate |
| Server | Uvicorn | Esegue l'applicazione ASGI |
| Comando di avvio | fastapi-cli | Avvia Uvicorn con `fastapi dev app/main.py` in sviluppo o `fastapi run app/main.py --host 127.0.0.1 --port 8000` senza reload |
| ORM | SQLAlchemy 2.0 | Modelli tipizzati, query esplicite e controllo delle transazioni |
| Driver | psycopg[binary], serie 3 | Connessione PostgreSQL sincrona; installazione iniziale semplice |
| Schemi | Pydantic v2 | Contratti Create/Update/Read, tipi e validazione |
| Configurazione | os.environ della libreria standard | Lettura centralizzata delle variabili d'ambiente, senza pydantic-settings |
| Email | email-validator, piccola dipendenza di supporto da esplicitare nel setup | Supporta EmailStr di Pydantic |
| Inizializzazione DB | File SQL iniziale con schema e dati fittizi | Scelta esplicita: nessun sistema di migrazioni |
| JWT | PyJWT | Firma e verifica di access/refresh token |
| Password | pwdlib[argon2] | Hash Argon2; nessuna crittografia scritta a mano |
| Upload | python-multipart | Parsing delle richieste multipart di FastAPI |
| Controllo PDF | pypdf | Verifica strutturale del file senza renderizzare o estrarre appunti |
| Verifiche | Chiamate manuali con Postman | Nessuna suite automatica o cartella tests |
| Dipendenze | venv + pip + requirements.txt | Strumenti già conosciuti dal proprietario |
| Database locale | PostgreSQL già installato, con estensione VS Code | Nessun Docker o container |

venv isola le librerie del progetto dentro WSL, pip le installa. requirements.txt registra le dipendenze dirette e transitive effettivamente installate, con versioni bloccate. Non sono previsti uv, uv.lock o tool aggiuntivi di gestione dell'ambiente. La virtualenv .venv è stata creata e lo stack approvato installato nel passo 1; i pacchetti per SQL/JWT/PDF non implicano implementazione dei relativi moduli.

Il server PostgreSQL esistente è stato verificato in WSL: cluster 16/main, versione 16.15, porta 5432, online. Una lettura sul database amministrativo postgres con il ruolo locale stefa ha confermato versione e disponibilità di btree_gist 1.7, non installata in quel database. Questa ispezione del passo 1 non aveva creato database, ruoli o estensioni. Nel successivo passo 2 sono stati creati be_arkemis, il ruolo be_arkemis_app e btree_gist nel solo database del progetto. L'API gira nella virtualenv WSL; DATABASE_URL è validata nel formato; il passo 3 ha aggiunto engine e Session dopo l'inizializzazione esplicita del passo 2. Il proprietario ha confermato il login TCP con password e la lettura ORM dei 4 utenti demo. Non si crea un database separato per test automatici.

Riferimenti: [venv e pip](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/), [installazione Psycopg 3](https://www.psycopg.org/psycopg3/docs/basic/install.html), [JWT e password in FastAPI](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/), [PdfReader](https://pypdf.readthedocs.io/en/latest/modules/PdfReader.html).

### Configurazione confermata: os.environ

Il proprietario ha escluso pydantic-settings. Semplificazione approvata il 30 novembre 2026: core/config.py contiene semplici variabili di modulo, la funzione required() e controlli espliciti con ValueError. DATABASE_URL, chiavi JWT, origini consentite, percorso PDF e COOKIE_SECURE provengono da os.environ. Issuer, durate token, limite PDF e livello log sono costanti nel codice. Eliminati Settings/dataclass, load_settings(), funzioni generiche di conversione e APP_ENV.

Restano i controlli di presenza/non vuoto, prefisso postgresql+psycopg://, segreti distinti di almeno 32 byte, COOKIE_SECURE true/false e STORAGE_ROOT assoluto. ALLOWED_ORIGINS viene soltanto divisa sulle virgole e ripulita dagli spazi esterni: niente validazione dettagliata delle origini o controlli incrociati ambiente/HTTPS/cookie. La configurazione deve comunque usare origini esplicite (niente wildcard con credenziali), HTTPS e cookie Secure in produzione; false solo per HTTP locale. Non confondere i controlli eliminati sulla configurazione con i controlli Origin/Referer, da riprendere quando sarà implementato il refresh in cookie, ora rinviato.

Dal controllo del 1 dicembre 2026, config.py usa load_dotenv per caricare il .env della radice prima delle letture os.environ. Le variabili già esportate prevalgono sul file. python-dotenv==1.2.4, già installato con la CLI, è ora usato direttamente. Pydantic rimane lo strumento per gli schemi API; pydantic-settings resta escluso.

La CLI e le sue dipendenze sono bloccate in requirements.txt, senza modificare le versioni preesistenti né installare FastAPI Cloud. Uvicorn resta il server; dev abilita il reload, run lo disabilita per default. Un filtro sul logger uvicorn.access in main.py scarta gli access log anche dopo la riconfigurazione del logging eseguita dalla CLI, preservando l'esclusione di URL/query dai log delle richieste. Non sono necessari un file main.py nella radice o un pyproject.toml.

## 3. Accesso sincrono al database

Per l'MVP si usano SQLAlchemy Session e driver psycopg sincroni. Le rotte che eseguono query e I/O bloccante sono normali funzioni def, che FastAPI esegue nel proprio thread pool. Non si chiamano funzioni SQLAlchemy sincrone direttamente dentro endpoint async def.

La scelta riduce il numero di concetti da gestire durante lo sviluppo e la discussione. Non significa una sola richiesta alla volta: la concorrenza esiste comunque e richiede i vincoli e i blocchi già previsti. Un futuro passaggio ad async richiederebbe modifiche esplicite; non è una necessità dimostrata per questo gestionale.

Una Session non viene condivisa tra richieste o usata in parallelo da più task/thread. Engine e pool possono essere condivisi; Session e transazioni no. Le operazioni di lettura dei file e parsing PDF restano fuori dall'event loop.

Riferimenti: [FastAPI e def/async def](https://fastapi.tiangolo.com/async/), [ciclo di vita della Session](https://docs.sqlalchemy.org/en/20/orm/session_basics.html).

## 4. Alberatura futura

L'albero è una mappa, non un elenco di file da generare subito. Schemas e services sono confermati; scripts è escluso dall'MVP. I moduli nasceranno quando serviranno; __init__.py è omesso per leggibilità.

```text
be-arkemis/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── dependencies.py
│   │   ├── error_handlers.py
│   │   └── v1/
│   │       ├── router.py
│   │       └── routers/
│   │           ├── auth.py
│   │           ├── users.py
│   │           ├── students.py
│   │           ├── appointments.py
│   │           ├── catalogs.py
│   │           ├── activities.py
│   │           └── documents.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── errors.py
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   ├── models/
│   │   ├── user.py
│   │   ├── auth_session.py
│   │   ├── student.py
│   │   ├── appointment.py
│   │   ├── study_session.py
│   │   ├── catalog.py
│   │   ├── activity.py
│   │   └── document.py
│   ├── schemas/                 # Modelli Pydantic
│   │   ├── common.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── student.py
│   │   ├── appointment.py
│   │   ├── catalog.py
│   │   ├── activity.py
│   │   └── document.py
│   ├── services/                # Funzioni applicative
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── students.py
│   │   ├── appointments.py
│   │   ├── catalogs.py
│   │   ├── activities.py
│   │   └── documents.py
│   └── storage/
│       └── local.py
├── sql/
│   └── init.sql                # Schema e demo implementati nel passo 2
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

Le tabelle ponte sono definite nel file del rispettivo dominio: AppointmentStudent in appointment.py, ActivityStudent in activity.py, DocumentStudent in document.py. StudySession indica l'incontro pedagogico ed evita confusione con sqlalchemy.orm.Session; il nome della tabella resta sessions. AuthSession rappresenta l'accesso tecnico e usa auth_sessions.

Non serve un router sessions nell'MVP: esito, presenze, rimozione della sessione vuota e rettifica storica appartengono al router appuntamenti; la creazione di attività sotto /sessions/{id}/activities è registrata dal router attività. Non esistono creazione o cancellazione pubbliche autonome della sessione. Un file non deve necessariamente coincidere con il primo segmento dell'URL.

## 5. Responsabilità dei livelli

Le responsabilità di schemas e services sono confermate; nessuna di queste cartelle viene creata durante la progettazione.

| Livello | Responsabilità | Limite |
|---|---|---|
| main.py | Costruzione dell'app, router, CORS e gestori errori | Non crea tabelle o utenti all'avvio |
| api/dependencies.py | Sessione dati, identità autenticata, controllo ruolo | Non contiene il flusso degli appuntamenti |
| routers | Traducono HTTP in chiamate ai servizi, impostano cookie/header/status | Non contengono query complesse o commit |
| schemas | Campi ammessi, tipi, limiti, query P0, serializzazione | Non verificano il database |
| models | Colonne, relazioni ORM, vincoli e indici | Non contengono HTTPException o cookie |
| services | Casi d'uso, query SQLAlchemy, controlli, transazioni e blocchi | Non dipendono da Request/Response FastAPI |
| core/security.py | Hash password, firma/verifica JWT | Non decide quali ragazzi può modificare un ruolo |
| core/errors.py | AppError già presente, non usato dal traguardo essenziale | Nessun obbligo di completare il gestore personalizzato ora |
| api/error_handlers.py | Nel traguardo essenziale, sola risposta 422 generica per input invalidi | Non include body, valori ricevuti o dettagli interni |
| storage/local.py | File temporanei, percorsi privati, rinomina, lettura e rimozione | Non decide autorizzazioni o associazioni dei ragazzi |

I servizi contengono query e logica insieme quando sono brevi e legate allo stesso caso d'uso. Non si crea un livello crud/repositories che ripeta ogni funzione senza aggiungere valore. Query riutilizzate possono diventare funzioni private nello stesso modulo; si estrarranno solo quando emergerà una duplicazione concreta.

Estrazione approvata il 1 dicembre 2026: services/auth_checks.py contiene check_actor e check_auth_session, condivise da creazione account, logout e dipendenza Bearer. Ricevono record già letti e verificano stato/versione account e validità/appartenenza della sessione; non eseguono query, commit o controlli di ruolo. Letture, transazioni e ordine dei blocchi rimangono nei chiamanti. Sollevano PermissionError; la dipendenza Bearer lo traduce in HTTPException 401 con WWW-Authenticate: Bearer. Login e profilo conservano i propri controlli specifici.

### Motivazione delle cartelle confermate ed escluse

- **schemas:** classi Pydantic come StudentCreate (dati accettati alla creazione), StudentUpdate (campi modificabili), StudentRead (dati restituiti). Non sono tabelle PostgreSQL e non eseguono SQL. Per chi conosce Laravel, coprono aspetti analoghi alla validazione delle Form Request e alla forma delle risposte delle API Resource, senza essere strumenti identici.
- **services:** normali funzioni Python che svolgono un caso d'uso. Per creare un appuntamento: verificare educatore e ragazzi, controllare sovrapposizioni, salvare appuntamento e partecipanti nella stessa transazione. Un router FastAPI ha una responsabilità simile a route/controller di Express/Laravel; delega questa logica per restare leggibile. Non serve una libreria o una classe Service di framework.
- **scripts:** cartella esclusa dall'MVP. Il primo admin dimostrativo e i dati fittizi saranno inclusi negli INSERT del file SQL iniziale. La manutenzione necessaria sarà documentata senza introdurre automaticamente programmi o cartelle aggiuntivi.

Si preferiscono funzioni esplicite e tipizzate a classi base generiche. I servizi non si chiamano a vicenda creando commit annidati: un caso d'uso principale coordina funzioni interne che condividono la stessa transazione.

## 6. Modelli, schemi e risposte

SQLAlchemy usa DeclarativeBase, Mapped, mapped_column, relationship e select() nello stile 2.0. Stati e ruoli restano stringhe con CHECK del modello approvato; eventuali enum Python aiutano il codice senza introdurre automaticamente ENUM nativi PostgreSQL.

Schemi Create/Update/Read separati. Pydantic v2: extra=forbid, campi omessi distinti da null, validazione di interi e date consapevoli del fuso; gli ID JSON non accettano booleani. I query parameter HTTP vengono invece parsati dalle stringhe e validati. Risposte annidate costruite esplicitamente per evitare nomi/strutture accidentali derivati dai modelli ORM.

Eccezione approvata il 2 dicembre 2026 per la lettura appuntamenti: conversione con AppointmentRead.model_validate e from_attributes, proprietà ORM duration_minutes/session_id e validation_alias espliciti per nomi dei partecipanti e autori. validate_by_name conserva la costruzione manuale della POST; un validatore ordina i partecipanti nella risposta per student_id. Contratto JSON, paginazione e caricamento anticipato delle relazioni invariati; nessuna nuova colonna. Implementati: le due proprietà ORM, ParticipantRead con AliasPath per nome/cognome e AppointmentRead con alias degli autori e ordinamento dei partecipanti. Entrambi gli schemi usano from_attributes e validate_by_name. Implementato anche list_appointments: count separato, joinedload delle relazioni singole e selectinload dei partecipanti con joinedload del ragazzo; Page costruita nella transazione. Rotta GET ancora da aggiungere.

La lista non esegue una query per ogni ragazzo o materia: caricamenti anticipati mirati (per esempio selectinload) o query con join evitano il problema N+1. Pagination count e selezione condividono gli stessi filtri; gli ID della pagina vengono determinati senza moltiplicarli attraverso join N:M.

I dati di risposta vengono materializzati mentre la Session è aperta, poi il commit deve riuscire prima che la risposta sia inviata. Non si restituiscono oggetti ORM con relazioni ancora da caricare dopo la chiusura della Session.

### Versioni, autori e limiti nei modelli e schemi

Le sette risorse modificabili indicate in 03-database.md hanno version positiva, iniziale 1, distinta da token_version e refresh_generation. Le API espongono la versione nelle letture e ricevono X-Expected-Version; le attività richiedono anche la versione dell'appuntamento (X-Expected-Appointment-Version). I router validano e passano gli interi ai servizi; il confronto definitivo avviene sotto blocco nella transazione. Header assente/malformato: 422; versione superata: 409 stale_version. Nessun retry automatico con versione aggiornata.

Il servizio incrementa una volta per richiesta ogni risorsa effettivamente modificata, anche per cambiamenti delle associazioni. Il controllo/incremento è esplicito: non ci si affida a un semplice onupdate del timestamp o a un automatismo ORM che ignori le tabelle ponte. L'appuntamento cambia versione anche quando si creano/modificano/eliminano attività o si crea/rimuove la sessione. Le attività hanno una propria versione per le modifiche dirette e una appointment_version di contesto nelle risposte. La rimozione/ricreazione della sessione non azzera mai la versione dell'appuntamento.

Le letture devono restituire dati modificabili e versione da uno stato coerente. Per esempio una versione letta prima e un elenco partecipanti caricato dopo un'altra transazione non devono essere combinati. Per la rappresentazione di un appuntamento/documento si può usare una singola query con aggregazione dei figli; per più query, una lettura breve con snapshot coerente. Le transazioni di scrittura mantengono READ COMMITTED. Le risposte di scrittura sono costruite mentre i blocchi proteggono l'aggregato e inviate solo dopo commit. Le versioni non sono ETag dell'intera rappresentazione: rinominare una materia non modifica in cascata tutte le attività.

updated_by/updated_at dell'appuntamento tracciano l'ultima operazione sull'incontro, incluse quelle sulle attività. outcome_updated_by/outcome_updated_at tracciano separatamente l'ultima registrazione/correzione delle presenze. activities.updated_by/updated_at tracciano le modifiche dirette all'attività, comprese le attribuzioni ai ragazzi. Alla creazione updated_by è l'autore corrente. Una richiesta senza cambiamenti effettivi, con versione corrente, non modifica autori/date/versioni. Non si introduce una tabella di audit, una cronologia o un motivo obbligatorio. Gli autori sono ottenuti dall'identità autenticata e mai accettati dal client.

Gli schemi validano durata intera 15–480 minuti, 1–20 partecipanti per appuntamento, 1–5.000 caratteri per descrizione dopo trim e al massimo 100 ID distinti nel caricamento PDF. Le attività hanno 1–20 ragazzi, tutti presenti nell'incontro; la lista presenze deve corrispondere esattamente ai partecipanti. Limiti inclusivi, nessuna troncatura, nessun obbligo di passi da 15 minuti. Date finite e overflow nel calcolo della fine vengono rifiutati come input non valido. SQL mantiene anche i CHECK locali di durata e lunghezza; cardinalità e appartenenza ai presenti richiedono il servizio. Il limite di 100 non si applica al totale dei collegamenti documentali.

ActivityStudent usa le due FK composte del modello. session_id viene derivato dall'attività e scritto da un unico percorso; la relazione verso AppointmentStudent può essere viewonly con join completo. Non configurare due relazioni scrivibili che assegnano entrambe session_id, né sopprimere soltanto un warning di sovrapposizione. Le scritture preservano le FK e i controlli di presenza.

Le relazioni di Appointment verso User distinguono esplicitamente le FK educator_id, updated_by e outcome_updated_by, evitando join ambigui e confusione fra conduttore e autore. Le nuove FK non consentono di eliminare gli account ancora referenziati. Gli attributi di traccia appartengono ai modelli, ma vengono valorizzati dal servizio che conosce l'utente autenticato.

### Classificazione dei documenti per materia

Document ha subject_id nullable verso Subject, con ON DELETE RESTRICT, relazione opzionale e indice sulla FK. Non si aggiungono modelli Folder, nuove tabelle o legami con sessioni. Subject è condiviso fra attività e documenti; ActivityType resta limitato alle attività. La materia sul documento vale per tutti i ragazzi associati. Il primo utilizzo di Subject conta anche un documento privo di ragazzi; quello di ActivityType conta solo attività.

POST multipart accetta una materia facoltativa e attiva; omissione significa nessuna materia. PATCH /documents/{id} usa DocumentUpdate con subject_id obbligatoriamente presente ma nullable: null rimuove la materia, omissione/body vuoto è errore. È l'eccezione esplicita alla regola generale dei campi modificabili non nulli. PUT del file non cambia la materia. Le letture includono subject con id/name/is_active o null, tramite caricamento mirato senza query per ogni documento.

GET /documents mantiene la lista paginata e aggiunge i filtri P0 subject_id e without_subject. Il futuro client raggruppa per ID della materia, usando NULL per «Senza materia» e caricando le pagine necessarie: una sola pagina non rappresenta tutta la raccolta. Una rinomina si riflette nei nomi mostrati; una disattivazione non nasconde i documenti già classificati. Non si usa il nome della materia come chiave o percorso file e non si generano cartelle fisiche. La presentazione resta un compito del frontend futuro.

### Base ORM implementata nel passo 3

`app/db/base.py` contiene DeclarativeBase; `app/models/__init__.py` importa tutte le 12 classi per registrare anche le relazioni fra domini. I modelli rispecchiano SQL, incluse identity, default server, vincoli nominati, FK composte, indici lower(name) ed esclusione GiST. Nessuna generazione dello schema.

Semplificazione approvata il 28 novembre 2026: i file restano separati. `app/db/session.py` definisce direttamente `engine = create_engine(...)` e `get_db()`, con `with Session(engine, autoflush=False, expire_on_commit=False) as db: yield db`. Nessuna factory o funzione costruttrice aggiuntiva; la Session è distinta per richiesta e viene chiusa anche in caso di errore, senza commit implicito. Il servizio mantiene la responsabilità di begin/commit/rollback.

L'engine conserva psycopg sincrono, READ COMMITTED, pool_pre_ping, timeout connessione 5 secondi, timezone UTC, echo disabilitato e parametri nascosti negli errori SQLAlchemy. Viene preparato all'import del modulo usando config.DATABASE_URL, senza aprire connessioni; anche gli import da shell richiedono quindi la configurazione completa. core/config.py legge l'ambiente all'import e non espone più load_settings(): riavviare il processo dopo cambiamenti alle variabili.

main.py configura i mapper, costruisce app/CORS e legge config.LOG_LEVEL/config.ALLOWED_ORIGINS con istruzioni in sequenza, senza oggetti Settings o impostazioni in app.state. L'assegnazione ridondante app.state.db_engine e il relativo import sono stati rimossi su conferma del proprietario: get_db usa direttamente l'engine definito in db/session.py. Rimosso il lifespan con asynccontextmanager/thread pool. L'engine dura quanto il processo: non è prevista la pulizia esplicita del pool alla chiusura della sola app mantenendo vivo Python. La terminazione del processo chiude le connessioni; nei comandi manuali resta disponibile engine.dispose(). La chiusura delle Session rimane obbligatoria. Nessuna creazione automatica di tabelle. Avvio HTTP e disponibilità DB restano verifiche distinte.

Le relazioni verso lo storico lasciano applicare RESTRICT al database senza cancellazioni o azzeramenti automatici delle FK. Soltanto Activity.student_links e Document.student_links usano delete-orphan e la cascata DB delle rispettive associazioni. ActivityStudent.activity scrive activity_id/session_id; participation è viewonly e legge session_id/student_id insieme, evitando due relazioni che scrivano session_id. Non vengono soppressi avvisi di sovrapposizione delle FK.

## 7. Transazioni e concorrenza

Il servizio che implementa il caso d'uso possiede l'unica transazione di scrittura: comincia prima dei controlli basati sul database, fa flush quando servono ID/vincoli, effettua commit prima di dichiarare successo, e rollback in caso di errore. Le funzioni ausiliarie non fanno commit. Una dipendenza che chiude la Session non deve effettuare il commit dopo che è già stata preparata/inviata la risposta HTTP.

Per evitare il conflitto tra Session.begin() e una transazione avviata implicitamente da query di autenticazione, l'autenticazione usa una propria Session di lettura breve e restituisce un'identità semplice (ID, ruolo, sessione tecnica), senza oggetti ORM vivi. La Session del caso d'uso nasce pulita e il servizio apre esplicitamente la transazione prima di leggerla. I controlli mutabili richiesti dalle scritture vengono ripetuti dentro la transazione. Eccezione di sola lettura approvata per get_profile: usa l'identità già autenticata e legge User senza blocchi o secondo controllo della sessione; una richiesta già autorizzata può terminare durante un logout. Le successive richieste ripassano dalla dipendenza. Questa separazione è organizzativa, non una transazione distribuita.

Esempio: creazione appuntamento → valida forma → verifica ruolo → apre transazione → blocca educatore e ragazzi nell'ordine concordato → verifica stati e conflitti → inserisce appuntamento e partecipazioni → prepara risposta → commit → risposta 201. Se manca un ragazzo o c'è una sovrapposizione non rimane un appuntamento parziale.

Si mantengono isolamento READ COMMITTED e protocollo di blocchi di 03-database.md. In particolare: appuntamento esistente prima delle sue risorse, utenti per ID, ragazzi per ID, poi cataloghi nel loro ordine. Archiviazione/disattivazione controllano gli appuntamenti con letture coerenti senza introdurre l'ordine inverso di acquisizione dei blocchi. Le scritture di autenticazione rispettano l'ordine users prima di auth_sessions: login blocca l'utente e inserisce la sessione, logout blocca entrambi. get_profile non acquisisce blocchi FOR UPDATE. Nessuna Session condivisa parallelamente.

### Operazioni approvate sulle presenze e sullo storico

- **Esito/presenze:** blocca l'appuntamento, verifica versione e stato, acquisisce le risorse nell'ordine previsto e controlla la fine già raggiunta. Valida l'elenco completo e impedisce present → absent se quel ragazzo ha ancora attività. Se rimane almeno un presente conserva/crea la sessione. Se tutti sono assenti verifica che non esistano attività, rimuove l'eventuale sessione vuota e imposta no_show. Appuntamento e partecipazioni rimangono. Esito, presenze, versione e campi outcome_* hanno lo stesso commit. Eliminare l'ultima attività da solo non rimuove la sessione.
- **Attività:** identifica il padre, lo blocca e rilegge sessione/attività prima di scrivere. Verifica versione del padre e, per modifica/eliminazione, della stessa attività. Blocca risorse e cataloghi nell'ordine previsto, valida presenze e salva contenuto/associazioni, primo utilizzo dei cataloghi, versioni e autori insieme. La creazione non può precedere la registrazione dell'esito. La DELETE non conserva il contenuto eliminato ma aggiorna l'ultima modifica del padre.
- **Rettifica storica:** la distinta rotta PATCH /appointments/{id}/correction ammette solo completed/no_show e solo data/ora/durata/educatore. Blocca appuntamento, vecchio e nuovo educatore per ID, quindi tutti i partecipanti per ID. Controlla versione, ruolo educator, durata, fine già trascorsa e sovrapposizioni per educatore e tutti i partecipanti, inclusi gli assenti. Ammette l'educatore oggi inattivo e ragazzi oggi archiviati già collegati; il richiedente resta attivo. Conserva stato, presenze, sessione e attività, anche compilate. Non cambia i partecipanti né il riferimento anagrafico del ragazzo. Aggiorna versione/autore/data del padre, non outcome_* o autori delle attività.
- **Archiviazione/disattivazione:** dopo i blocchi sulle risorse fissa l'istante di controllo dal server. Blocca l'operazione se esiste status = scheduled e ends_at > tale istante. Un incontro in corso impedisce l'operazione; ends_at uguale o precedente no. Gli esiti passati ancora mancanti si registrano successivamente senza richiedere che le risorse storiche siano oggi attive.

Gli istanti di controllo vengono presi dopo le attese per i blocchi e riutilizzati all'interno del caso d'uso; non si usa l'ora fornita dal client. Le modifiche devono ricontrollare le risorse dopo aver acquisito i blocchi, anche quando una query precedente ne aveva determinato gli ID. Le scritture dei figli non devono aggirare il blocco e l'incremento della versione del padre.

Per classificare un documento esistente si blocca prima documents e si verifica X-Expected-Version, poi le materie vecchia/nuova non nulle per ID. Si controllano esistenza e stato attivo della nuova selezione; mantenere la stessa voce inattiva o rimuoverla è consentito. subject_id, documents.version/updated_at ed eventuale subjects.first_used_at/version/updated_at cambiano nello stesso commit. File, uploaded_by e associazioni dei ragazzi non cambiano. La cancellazione/disattivazione del catalogo blocca la voce ma non acquisisce poi blocchi sui documenti: legge i riferimenti, evitando l'ordine inverso. Anche uso nelle attività e classificazione nei documenti rispettano lo stesso ordine dei cataloghi.

I vincoli PostgreSQL sono la protezione finale per FK, UNIQUE ed esclusione degli intervalli dell'educatore. Gli errori noti sono riconosciuti tramite vincolo/SQLSTATE e convertiti nei 409 previsti, dopo rollback. Non si converte ogni errore database in una falsa sovrapposizione. L'assenza di test automatici non rimuove i controlli applicativi sui conflitti dei ragazzi; le chiamate sequenziali Postman non costituiscono una prova della correttezza sotto concorrenza.

Perimetro rinviato — caso speciale del refresh riutilizzato: la revoca deve essere salvata prima di restituire 401. Il servizio registra la revoca, conclude la transazione e restituisce un esito di rifiuto che il router converte in errore; non solleva un'eccezione dentro la transazione annullando involontariamente la revoca. Cookie e nuovi token vengono inviati solo dopo commit riuscito.

Riferimento: [transazioni SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/session_basics.html).

## 8. Database e file SQL iniziale

Si usa PostgreSQL già installato. Resta necessaria btree_gist per l'esclusione degli intervalli: è un'estensione PostgreSQL, distinta dall'estensione VS Code. Disponibilità e permessi sono stati verificati; btree_gist 1.7 è stata creata in be_arkemis durante il passo 2. Nessuna installazione a ogni richiesta.

Nessuna migrazione o Alembic. Il passo 2 ha realizzato sql/init.sql con sezioni per controllo del database vuoto, estensione, tabelle/vincoli, indici e dati fittizi INSERT. Una sola transazione contiene schema e popolamento; il file rifiuta database di sistema e database con relazioni utente esistenti, senza DROP o reset. Il proprietario può modificare i demo per una futura inizializzazione, non applicare il file come aggiornamento a dati esistenti.

Il file è destinato a un database vuoto del progetto, selezionato esplicitamente. La creazione del contenitore database e la connessione sono spiegate nel README secondo lo strumento usato: CREATE DATABASE/connessione non si mescolano alla transazione che crea tabelle e inserisce dati. Non si aggiungono DROP o reset distruttivi automatici. Rieseguire l'inizializzazione su dati esistenti non è una procedura di aggiornamento.

SQLAlchemy rimane l'ORM per le operazioni dell'API; non serve Alembic per usarlo. I modelli Python devono rispecchiare il file SQL. Non si usa create_all all'avvio e non si mantengono due procedure concorrenti per generare lo schema. Nomi stabili dei vincoli e attenzione a FK composte, indici lower(name) ed esclusione GiST restano necessari.

Se cambierà lo schema, si aggiorneranno documentazione, SQL iniziale e modelli. Modificare il file SQL non modifica un database già creato: l'eventuale adeguamento manuale sarà esplicito e non comporterà perdita automatica dei dati. Il file iniziale può essere versionato in Git senza introdurre un sistema di migrazioni.

Setup del passo 2: database be_arkemis di proprietà amministrativa di stefa; ruolo distinto be_arkemis_app con LOGIN, inizialmente creato senza password, non superuser, senza CREATEDB/CREATEROLE. Ha CONNECT, USAGE dello schema, SELECT/INSERT/UPDATE/DELETE sulle tabelle e USAGE/SELECT sulle sequenze, senza CREATE o proprietà degli oggetti. Il README descrive creazione e concessioni separatamente dal SQL dello schema e il comando interattivo per impostare localmente la password prima del passo 3. Nessuna credenziale PostgreSQL è salvata nel repository; nessun cambiamento a configurazione del server o ad altri database.

## 9. Configurazione e ambiente

Lavoro previsto dentro WSL Ubuntu nella cartella del progetto, già configurato dal proprietario per venv. Non mescolare la virtualenv Windows con quella Linux. Si usa il server PostgreSQL già presente e un database del progetto con dati fittizi; niente container o database dedicato ai test.

| Impostazione | Origine e valore |
|---|---|
| DATABASE_URL | Ambiente, obbligatoria; PostgreSQL con driver psycopg, nessuna credenziale predefinita |
| JWT_ACCESS_SECRET / JWT_REFRESH_SECRET | Ambiente, obbligatori; segreti distinti generati al setup, mai committati |
| JWT_ISSUER | Costante nel codice: be-arkemis |
| ACCESS_TOKEN_TTL_MINUTES | Costante nel codice: 60 |
| REFRESH_TOKEN_TTL_DAYS | Costante nel codice: 7, scadenza assoluta dal login |
| ALLOWED_ORIGINS | Ambiente, obbligatoria; lista esplicita separata da virgole per CORS e futuri controlli Origin |
| COOKIE_SECURE | Ambiente, default true; false solo per lo sviluppo HTTP locale |
| STORAGE_ROOT | Ambiente, obbligatoria; percorso assoluto privato persistente dei PDF |
| MAX_PDF_BYTES | Costante nel codice: 10000000 |
| LOG_LEVEL | Costante nel codice: INFO |

APP_ENV e gli override d'ambiente delle cinque costanti non vengono più letti. Il cookie refresh HttpOnly rimane nel contratto futuro rinviato: la proposta intermedia di refresh nel JSON e CORS wildcard è stata scartata. CORS mantiene allow_credentials=True e le origini esplicite configurate; nessuna emissione di cookie o autenticazione è implementata dalla sola configurazione.

Algoritmo JWT proposto HS256 fissato dal codice/configurazione fidata, mai scelto dal token. Audience distinte access/refresh. Segreti casuali di almeno 32 byte. Durata cookie e controllo token rispettano 04-api.md. Il backend deve fallire all'avvio se mancano segreti o configurazioni indispensabili; nessuna chiave demo usata automaticamente in produzione.

La configurazione usa os.environ in core/config.py. Il README descriverà le variabili con soli placeholder; il caricamento .env è presente in config.py; nessun .env.example è stato aggiunto in questo intervento. .venv, storage e credenziali sono esclusi dal versionamento; anche eventuali file .env locali devono essere esclusi, essendo caricati dall'app e potendo contenere segreti. Le origini locali di API/Swagger e futuro frontend vengono registrate esplicitamente. Il login rimane JSON con HTTPBearer per le rotte protette; in Postman si usa Bearer Token per profilo/logout e nessun cookie nel traguardo essenziale.

CORS consente gli header X-Expected-Version e X-Expected-Appointment-Version ed espone X-Resource-Version e X-Appointment-Version al futuro client. Le versioni vengono inviate soltanto dopo commit, come definito in 04-api.md. Non sono token di autenticazione.

Date UTC nel backend con datetime e zoneinfo della libreria standard; nessuna dipendenza pytz/pendulum o modulo dedicato ai test temporali necessario. I log registrano esiti e identificatori tecnici, non password, token, body contenenti dati personali o contenuto dei PDF.

## 10. PDF e coerenza con PostgreSQL — fuori MVP, progetto futuro

Per l'MVP: filesystem privato persistente su un solo host. Il servizio di storage ha funzioni piccole; nessun backend S3 anticipato o gerarchia astratta di provider. I percorsi sono sotto STORAGE_ROOT, fuori dalle directory pubblicate come statiche e fuori da Git. storage_key è un nome casuale generato dal server; original_filename è solo metadato ripulito per Content-Disposition, mai un percorso.

Il file viene letto a blocchi con limite di 10.000.000 byte, salvato temporaneamente e verificato come PDF tramite firma e parsing strutturale. Non basta estensione o MIME dichiarato. Non si eseguono rendering, OCR o estrazione delle note. La validazione strutturale non è una promessa di scansione antivirus. Il parser e le sue dipendenze saranno bloccati e aggiornati come le altre librerie.

Cartelle interne previste: incoming per upload temporanei, objects per PDF correnti e trash per rimozioni in corso. Devono essere sullo stesso filesystem per le rinomine atomiche. Nessuna di queste cartelle viene creata in questa fase.

Database e filesystem non condividono un commit atomico. Si usano operazioni ordinate, compensazioni e una riconciliazione esplicita; non si promette atomicità distribuita.

- **Upload:** valida/stagia il file prima di acquisire blocchi lunghi; dentro la transazione verifica i ragazzi e poi blocca/verifica l'eventuale materia, promuove il file a objects, scrive metadati e collegamenti e registra il primo utilizzo della materia, anche se il documento non ha ragazzi associati. Su fallimento certo del DB annulla anche il primo utilizzo e rimuove il file appena creato. Materia mancante/inattiva non lascia un documento parziale. Se il processo si interrompe può restare un file senza record, identificabile dalla riconciliazione.
- **Sostituzione:** nuovo storage_key, blocco del documento e confronto della versione attesa, nuova versione fisica completa prima del cambio del riferimento DB. Si conservano materia e ragazzi associati, anche se la materia è oggi inattiva. Il file precedente non viene sovrascritto e si elimina solo dopo commit certo. Incremento documents.version e aggiornamento dei metadati hanno lo stesso commit. Una versione superata lascia il documento invariato e comporta pulizia del solo file temporaneo appena caricato. Un vecchio file residuo è privato e recuperabile dalla manutenzione, non una versione visibile all'utente.
- **Eliminazione:** blocca il documento e controlla la versione attesa prima di spostare il file in trash/<document_id>/<storage_key>, elimina collegamenti e record DB, poi rimuove il file da trash. Su rollback certo ripristina il file. Se la rimozione finale fallisce restituisce 503, mantenendo una traccia sufficiente per ritentare sullo stesso ID; se il record è assente ma esiste quel residuo di cancellazione, una nuova DELETE autenticata può completarlo e restituire 204. Il retry richiede l'header valido originale ma non confronta una versione DB ormai inesistente: pulisce soltanto il residuo. Un documento ancora esistente richiede sempre il confronto. Record assente senza residui: 404.
- **Esito del commit incerto:** si consulta nuovamente il database con una nuova connessione prima di eliminare o ripristinare file; non si presume che ogni errore di connessione significhi rollback.

La procedura di riconciliazione dei residui lavora con API fermata, per non scambiare un upload in corso per un orfano. Può essere inizialmente documentata per l'operatore; non si impone un comando scripts/reconcile_storage.py senza approvazione. Si ripristinano solo file ancora referenziati dal DB e si completano rimozioni già registrate; file senza riferimenti vengono eliminati solo dopo verifica del percorso e della condizione. Nessuna cancellazione di record pedagogici. Download/sostituzione/eliminazione dello stesso documento richiedono coordinamento: il download apre il file mentre il riferimento è protetto e non mantiene una transazione per tutta la trasmissione.

La gestione dei guasti resta una responsabilità del codice, senza introdurre una suite automatica non richiesta. Backup futuro deve comprendere sia PostgreSQL sia storage; l'hosting su più repliche con dischi indipendenti non è supportato da questa prima scelta. Non si pubblica o distribuisce il sistema in questo passaggio.

## 11. Primo pedagogista e dati dimostrativi

Il file SQL iniziale include dati fittizi coerenti: un pedagogista, due educatori attivi e uno disattivato, oltre a ragazzi, cataloghi e incontri dimostrativi. Gli INSERT contengono hash Argon2 generati con pwdlib e verificati anche dopo il salvataggio; nessuna password in chiaro nella colonna password_hash. Le credenziali pubbliche dei soli account demo sono nel README e non sono password PostgreSQL o chiavi JWT. Nessun comando seed separato o cartella scripts.

Gli ID demo sono generati con INSERT ... RETURNING e conservati in variabili locali di un blocco DO, senza ID espliciti e senza riallineare sequenze. Nessuna parte dell'app deve presupporre che un ruolo corrisponda a un ID fisso.

La sezione dei dati fittizi è chiaramente separata dalla definizione delle tabelle nello stesso file, per poterla modificare o omettere. Nessun seed automatico all'avvio, nessun reset implicito del database. Eventuali record documents non devono puntare a PDF inesistenti: si lascerà il caricamento alle API o si forniranno file dimostrativi coerenti quando autorizzati.

Gli INSERT devono includere versioni e autori validi: appuntamenti/attività con updated_by riferito a un account demo, outcome_* valorizzati soltanto per completed/no_show e sessioni soltanto per completed. Gli esempi rispettano durate, cardinalità, descrizioni, presenze e primo utilizzo dei cataloghi. Queste regole non sono tutte garantite dalle sole FK: i dati dimostrativi vanno controllati esplicitamente prima delle prove API.

Se si includono documenti demo con file reali coerenti, subject_id può essere NULL oppure una materia esistente; per una materia usata soltanto da un documento deve essere valorizzato first_used_at. Le prove possono anche creare questi casi via upload nel passo 9, senza anticipare PDF inesistenti nei dati SQL.

## 12. Verifiche manuali con Postman

Scelta esplicita del proprietario: nessuna cartella tests, nessun pytest/httpx come strumenti di test e nessun database di test dedicato. Le chiamate saranno verificate manualmente con Postman sul database del progetto popolato con dati fittizi.

Durante l'implementazione si spiegheranno richieste, risposte e casi principali: accesso con entrambi i ruoli, vincoli delle anagrafiche, appuntamenti sovrapposti/consecutivi, presenze, cataloghi e PDF. Non si genera una suite o una collezione automatizzata senza richiesta. Il codice deve comunque gestire errori, permessi e transazioni; l'assenza di una suite non elimina queste regole.

Nel traguardo essenziale Postman invia login JSON e Authorization Bearer per profilo/logout; non richiede cookie jar o Origin. I controlli Origin/Referer torneranno con il refresh in cookie. Ruff resta escluso.

### Casi manuali di accettazione delle decisioni del 26 novembre

Questi sono controlli da svolgere durante l'implementazione, non prove già eseguite. Usare le versioni restituite nelle letture/header; una risposta rifiutata deve lasciare invariati dati, autori e versioni.

| Caso | Risultato atteso |
|---|---|
| Creazione appuntamento con ragazzi già registrati | Un appuntamento con partecipazioni, versione 1, presenze NULL e nessuna sessione |
| Esito con un presente dopo la fine | Sessione creata automaticamente, attività inseribili subito oppure in seguito |
| Unico presente senza attività corretto in assente | no_show; sola sessione rimossa, appuntamento e presenze conservati; outcome_* aggiornati |
| Marco reso assente mentre Giulia conserva attività | Consentito se Marco non ha attività; sessione e lavoro di Giulia restano |
| Ragazzo con attività reso assente | 409 attendance_has_activities, nessuna modifica; correggere le attività e riprovare con nuova versione |
| Eliminazione ultima attività | Sessione e presenze rimangono finché non viene inviato outcome |
| no_show corretto a presente dopo rimozione della sessione | Sessione ricreata, versione padre mai azzerata; vecchia richiesta di attività rifiutata |
| Rettifica completed/no_show con attività già presenti | Data/ora/durata/educatore corretti senza perdere presenze, ID o attività |
| Rettifica con educatore oggi disattivato e ragazzo archiviato | Consentita per lo storico, mentre una nuova prenotazione con risorse inattive è rifiutata |
| Rettifica con fine futura, sovrapposizione o stato scheduled/cancelled | 409; partecipanti nel body correction: 422 |
| Archiviazione/disattivazione durante un incontro scheduled | 409 pending_appointments; alla fine raggiunta non blocca per quel solo incontro |
| Due operatori modificano la stessa versione in sequenza | Primo salva, secondo riceve 409 stale_version; nessuna sovrascrittura |
| Header di versione assente, malformato o duplicato | 422; non si applica la modifica |
| Ripetizione senza cambiamenti con versione corrente | Nessun incremento/autore/data riscritti per le operazioni che ammettono la ripetizione. Outcome nel BASIC è escluso: 409 anche per ripetizione identica. Una vecchia versione è comunque rifiutata |
| Durate 14/15/17/480/481 minuti | 14 e 481 rifiutate; 15, 17 e 480 ammesse |
| Descrizioni di 5.000/5.001 caratteri dopo trim | Prima ammessa, seconda rifiutata; testo solo spazi rifiutato |
| Appuntamento con 0/1/20/21 ragazzi distinti | 1 e 20 ammessi; 0 e 21 rifiutati |
| PDF con 0/100/101 ID nel caricamento | 0 e 100 ammessi; 101 rifiutati senza residui applicativi; associazione singola successiva oltre 100 ammessa |
| PDF Matematica associato a Marco e Giulia | Un solo PDF; entrambi lo vedono sotto la stessa materia |
| Upload senza materia, anche senza ragazzi | Documento con subject null, visualizzato in «Senza materia» quando associato a un ragazzo |
| PATCH della materia oppure subject_id null | Classificazione aggiornata per tutti i ragazzi o rimossa; file, uploaded_by e associazioni invariati; versione incrementata |
| Rinomina/disattivazione di materia usata nei PDF | Nome aggiornato per tutti; disattivazione conserva lettura, download e sostituzione; nuova attribuzione alla voce inattiva rifiutata |
| Materia usata solo in un documento, poi rimosso o riclassificato | La materia rimane non eliminabile; first_used_at non si azzera |
| Upload fallito dopo selezione di materia mai usata | Nessun documento parziale o primo utilizzo persistente dopo rollback certo |
| Filtri documenti per ragazzo/materia/senza materia, su più pagine | Risultati e total coerenti; subject_id con without_subject=true dà 422; materie inattive già collegate restano visibili |
| Ultima modifica effettuata da Luca su incontro di Anna | educator resta Anna; updated_by è Luca; modifiche alle attività non cancellano l'attribuzione dell'ultimo esito |

Per le gare reali usare due richieste/connessioni coordinate con transazioni sovrapposte, senza presentare due chiamate sequenziali come prova: prenotazione contro prenotazione per lo stesso ragazzo, prenotazione contro archiviazione/disattivazione, inserimento attività contro correzione a tutti assenti e rettifica storica contro un altro appuntamento sovrapposto. L'operazione che attende deve rileggere lo stato dopo il blocco; l'esito finale deve rispettare tutte le invarianti. Non si introduce una suite automatica.

Per i documenti verificare anche classificazione/upload contro disattivazione o eliminazione della materia: se l'uso vince, la cancellazione è rifiutata; se la cancellazione/disattivazione vince, la nuova selezione fallisce senza registrare un utilizzo parziale. Due riclassificazioni o riclassificazione e sostituzione del PDF con la stessa versione non devono sovrascriversi silenziosamente.

## 13. Ordine di realizzazione approvato

Il piano originario del 25 novembre è aggiornato dal MVP FLUSSO BASIC approvato il 1 dicembre 2026. Si riutilizzano i passi completati e si passa direttamente all'agenda. Il metodo file per file resta invariato; approvazione del piano e approvazione del codice sono distinte.

| Priorità | Blocco | Lavoro e criterio di completamento |
|---|---|---|
| Completato | Passi 1–4: base tecnica, SQL/demo, ORM e auth essenziale | Riutilizzare; funzioni auth rinviate restano fuori perimetro |
| Completato | Passo 5: account essenziali e ragazzi | Flussi ragazzi verificati in Postman; riutilizzare lettura educatori e account demo |
| Sufficiente per la demo | Passo 6: cataloghi | GET materie/tipologie e dati precompilati disponibili; scritture esistenti conservate ma escluse dalla demo, sviluppo sospeso |
| 1 | Passo 7: agenda | POST con ragazzi, GET lista/dettaglio e annullamento; limiti, conflitti, versioni e tracciabilità. PATCH, DELETE e correction rinviate |
| 2 | Passo 8a: esito e sessioni | Prima registrazione presenze complete da fine incontro, completed/no_show e sessione automatica; correzioni/rimozione sessione rinviate |
| 3 | Passo 8b: attività svolte | POST, GET lista senza filtri con sola paginazione e DELETE; soli presenti, cataloghi attivi, primo utilizzo, versioni padre/attività e autori. PATCH rinviata |
| Rinviato | Passo 9: PDF | Nessun lavoro per la demo; progettazione conservata |
| 4 | Passo 10: verifica integrata | Demo completa in Postman, due ruoli, errori, conflitti, versioni, storico e concorrenza pertinente; documentazione finale |

Punto corrente: POST e lista appuntamenti completate; prossimo servizio get_appointment per il dettaglio. Non creare in anticipo moduli vuoti. In demo usare un appuntamento già terminato per registrare l'esito, senza allentare il controllo ends_at. Correzioni delle presenze escluse dal percorso demo del 2 dicembre.

### Quattro blocchi essenziali approvati — 30 novembre 2026

1. **Implementato e verificato:** schemi LoginRequest/TokenRead in schemas/auth.py e UserRead in schemas/user.py; unico gestore 422 generico in api/error_handlers.py registrato in main.py. Gli errori dei futuri flussi useranno HTTPException standard.
2. **Implementato e verificato direttamente:** get_current_user, require_educator e require_pedagogist in api/dependencies.py. JWT/claim, utente attivo, token_version, sessione valida e ruolo; due letture esplicite db.get in with Session(engine), senza join. Restituisce identità semplice e chiude la Session prima del caso d'uso. Integrazione HTTP al blocco 4.
3. **Implementato e verificato direttamente:** login, get_profile e logout in services/auth.py, senza helper condiviso. Login/logout conservano transazioni e blocchi; profilo semplificato senza FOR UPDATE o ricontrollo sessione. PermissionError Python per i rifiuti, da tradurre in HTTPException 401 nel router. Sessioni di 60 minuti e ritorno dopo commit; prove con savepoint e rollback esterno.
4. **Implementato e verificato via HTTP:** rotte /auth/login, /auth/me e /auth/logout in api/v1/routers/auth.py, router v1 e collegamento a main.py; PermissionError convertito in 401, no-store sul login e logout 204 senza body. Prova nell’interfaccia Postman ancora da eseguire.

La conferma riguarda il perimetro; il codice si mostra e si modifica solo dopo approvazione. Non è richiesto completare la precedente sequenza di dieci proposte. AppError e schemi ErrorRead già scritti restano inutilizzati. Nessuna modifica automatica a config.py o al database: JWT_REFRESH_SECRET e impostazioni cookie restano per ora richieste dal codice esistente, pur senza refresh operativo. Il cambio password personale va ripreso prima dell'uso reale; le altre funzioni rinviate restano esplicite in 04-api.md.

### Modalità di lavoro approvata per ciascun passo

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.

Prima si spiega l'obiettivo e il ruolo dei file, poi si implementa soltanto il blocco autorizzato, infine si controlla il risultato e si aggiornano i documenti. Preferenza esplicita del 28 novembre 2026: procedere file per file, mostrare prima il codice proposto con spiegazioni adatte al livello del proprietario e modificarlo soltanto dopo la sua approvazione. Privilegiare strutture semplici e familiari; discutere i comportamenti che cambiano. I passi con API hanno verifiche manuali Postman durante il lavoro, non soltanto alla fine. I primi passi si verificano tramite avvio dell'app, ispezione PostgreSQL e letture dei modelli: non si aggiungono endpoint provvisori che espongano il database soltanto per verificarli.

Non si creano anticipatamente tutti i router/schemi/servizi vuoti: vengono aggiunti con il rispettivo modulo. Al passo 3 i modelli completi sono utili a risolvere tutte le relazioni e a interrogare appuntamenti/attività durante i controlli dei moduli precedenti alla loro API. Dati demo con attività già svolte possono verificare la non eliminabilità delle voci di catalogo prima del passo 8.

I dati demo non devono creare sessioni di autenticazione o PDF fittizi privi del relativo file. Le password demo vengono convertite in hash durante la preparazione autorizzata del SQL, senza introdurre una cartella scripts. I controlli di concorrenza restano nel codice e nel database; prove Postman sequenziali non vengono presentate come dimostrazione della correttezza concorrente.

Il piano non assegna tempi stimati senza conoscere la scadenza e la velocità di apprendimento. Si procede per risultati verificabili e spiegabili. Variazioni a schema/contratti aggiornano 03/04; variazioni funzionali aggiornano 01. Nessun passaggio automatico a P1 o frontend.

## 14. Decisioni consolidate e prossimo passaggio

1. schemas confermato per i modelli Pydantic di richiesta/risposta.
2. services confermato per normali funzioni Python con regole e query.
3. scripts escluso; dati dimostrativi nel file SQL iniziale.
4. Configurazione con os.environ centralizzato; pydantic-settings escluso.
5. venv/pip, PostgreSQL esistente e Postman confermati; niente migrazioni, Docker, test automatici o Ruff.
6. Decisioni del 26 novembre: correzione delle presenze fino a tutti assenti con rimozione della sola sessione vuota; rettifica storica anche con attività, educatore oggi inattivo e ragazzi oggi archiviati già associati; partecipanti conclusi immutabili e fine mai futura.
7. Controllo delle versioni, autore/data dell'ultima modifica e attribuzione separata delle presenze; nessuna cronologia completa o motivo obbligatorio.
8. Appuntamenti scheduled con fine ancora futura, compresi quelli in corso, impediscono archiviazione/disattivazione. Durata 15–480 minuti, 20 partecipanti, 5.000 caratteri per descrizione e 100 ragazzi per singolo caricamento PDF.
9. Documenti direttamente associati ai ragazzi, con una materia facoltativa condivisa da tutti gli associati. Raggruppamento virtuale per materia o «Senza materia», senza cartelle né relazioni con sessioni. Materie già usate anche solo in documenti non eliminabili; sostituzione PDF conserva classificazione e collegamenti.

Piano e metodo della sezione 13 sono approvati: non richiederne nuovamente la conferma. I passi 1–3 sono autorizzati e completati; risultati e limiti delle verifiche sono in [05-stato-lavori.md](05-stato-lavori.md), comandi nel README. Python 3.12/PostgreSQL 16 esistenti restano la baseline. Sono presenti SQL/demo, engine condiviso, get_db() con Session diretta e tutti i modelli ORM. Il 28 novembre 2026 è stata applicata la semplificazione approvata di base.py/session.py/main.py; il 30 novembre è stata completata anche la configurazione approvata con variabili di modulo, origini nell'ambiente e COOKIE_SECURE. Non resta una revisione di config.py in sospeso. Il proprietario ha confermato login TCP con password e lettura ORM tramite be_arkemis_app; l'assistente ha verificato mapping, relazioni e transazioni tramite SET LOCAL ROLE. Del passo 4 sono state approvate e implementate hash_password e verify_password con pwdlib/Argon2 e create_access_token con PyJWT/HS256 in app/core/security.py. Quest'ultima restituisce token e durata, limitata a 60 minuti e alla scadenza della sessione tecnica. Il modulo importa config e richiede quindi le variabili d'ambiente obbligatorie. È implementata anche decode_access_token: verifica firma HS256, issuer, audience, date, presenza dei claim e type=access, restituendo il payload o propagando le eccezioni PyJWT. È presente anche AppError in app/core/errors.py, con code, message e details; sono implementati gli schemi ErrorDetail, ErrorBody ed ErrorRead in app/schemas/common.py. AppError e questi schemi restano inutilizzati nel nuovo traguardo ridotto. Il blocco 1 essenziale è implementato: schemi LoginRequest, TokenRead e UserRead e gestore 422 generico registrato nell'app. Anche il blocco 2 è implementato in api/dependencies.py con letture separate di User e AuthSession e controlli E/P. Il blocco 3 è implementato in services/auth.py nella variante semplificata approvata. Il blocco 4 è ora approvato e implementato: router auth, router v1 e collegamento a main.py. Verifiche HTTP reali riuscite; resta la prova nell’interfaccia Postman. Refresh e cambio password personale restano rinviati. Non sono presenti moduli dei domini successivi.
