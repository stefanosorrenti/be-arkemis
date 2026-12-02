# API REST: contratti e priorità

## MVP FLUSSO BASIC — aggiornato il 2 dicembre 2026

Obiettivo della demo: ragazzo → appuntamento con ragazzi associati → prima registrazione esito/presenze e sessione automatica → inserimento, consultazione ed eliminazione delle attività svolte → consultazione delle attività con i ragazzi associati; storico filtrato del ragazzo rinviato.

Inclusi: gestione ragazzi già completata; agenda con creazione, elenco, dettaglio e annullamento; prima registrazione delle presenze con esito completed/no_show e creazione automatica della sessione se esiste almeno un presente; creazione, elenco completo paginato senza filtri ed eliminazione delle attività svolte. I filtri student_id e session_id e lo storico filtrato del ragazzo sono rinviati. L'annullamento resta distinto dall'archiviazione del ragazzo. Nessun CRUD autonomo delle sessioni. Ulteriore semplificazione approvata: outcome accetta solo la prima registrazione da scheduled; anche le ripetizioni identiche sono rifiutate. Si controlla prima la versione: se superata, 409 stale_version; con versione corrente e stato diverso da scheduled, 409 invalid_appointment_state. Ogni registrazione riuscita restituisce 201, senza risposta alternativa 200. La ripetizione dell'annullamento resta consentita con versione corrente. Per correggere una prenotazione scheduled si può annullarla e ricrearla; per correggere un'attività si può eliminarla e reinserirla.

Materie e tipologie di attività sono cataloghi precompilati nel database, da consultare e selezionare. Le loro scritture sono escluse dalla demo: le POST e la PATCH materie già implementate restano disponibili, senza rimozione o disabilitazione; non si completa la gestione dei cataloghi. Le prove Postman della PATCH materie restano non confermate e non bloccano questo MVP. ActivityType è una voce di catalogo; Activity è un'attività svolta, per cui restano incluse creazione, lettura ed eliminazione, mentre la modifica è rinviata.

Rinviati: modifica degli appuntamenti scheduled, correzioni delle presenze già registrate (incluse transizioni completed/no_show e rimozione della sessione vuota tramite outcome), modifica delle attività, completamento delle scritture dei cataloghi, DELETE appuntamenti e rettifica storica di data/orario/educatore, PDF, ampliamenti account/auth e funzionalità P1. Restano disponibili elenco/creazione educatori e account demo. La progettazione delle funzioni rinviate è conservata, ma non costituisce un obbligo della demo.

Restano obbligatori permessi, revoca auth, versioni, transazioni, limiti, conflitti di orario, coerenza dei partecipanti/presenti, tracciabilità e primo utilizzo dei cataloghi. Si conservano tabelle, modelli, dati, dipendenze e codice esistenti; nessun reset del database o riesecuzione di init.sql. Usare dati fittizi senza legare il codice a ID o nomi demo.

La riduzione approvata il 2 dicembre prevale sui perimetri precedenti e sulle etichette P0 delle funzioni ora rinviate. Activity è un'attività svolta: nel BASIC si implementano creazione, lettura ed eliminazione, non il CRUD completo. Priorità: dettaglio e annullamento appuntamenti → prima registrazione presenze/sessione → attività → verifica integrata. Metodo invariato: codice semplice, proposta e approvazione file per file, piccoli passi con spiegazione.

Stato: contratti aggiornati al 30 novembre 2026 per il traguardo essenziale del passo 4: login, access JWT 60 minuti, profilo e logout Bearer. Refresh, cambio password personale e formato uniforme degli errori rinviati; rotte login/profilo/logout implementate e verificate via HTTP, prova nell’interfaccia Postman ancora da eseguire.

Riferimenti: [funzionalità](01-funzionalita.md), [database](03-database.md). Questo è un contratto di progettazione, non codice eseguibile. Il primo momento della Fase 4 è documentato nella proposta [02-architettura-tecnica.md](02-architettura-tecnica.md); il 27 novembre 2026 sono stati autorizzati e completati i passi 1 (ambiente e base FastAPI), 2 (SQL iniziale e dati fittizi) e 3 (collegamento e modelli SQLAlchemy). Le tre rotte auth essenziali sono implementate; le altre rotte restano progettate, non implementate; stato in [05-stato-lavori.md](05-stato-lavori.md).

## Priorità e perimetro

- **P0 — MVP:** necessario per completare i flussi concordati. Per il passo 4 si applica il traguardo essenziale descritto sotto; le funzioni auth rinviate non sono cancellate né automaticamente riclassificate P1.
- **P1 — successivo:** modalità aggiuntive di lettura e filtri di comodità. Non necessari al funzionamento dell'MVP.
- P1 non significa che una funzione approvata viene cancellata: il dato è già accessibile in P0 tramite una lista o una risorsa collegata.
- Permessi, validazione, transazioni, protezione dalle sovrapposizioni, limiti PDF e revoca dell'autenticazione non sono opzionali.
- Correzioni di presenze e dati storici, controllo delle versioni, autore/data dell'ultima modifica e nuovi limiti sono P0, approvati il 26 novembre 2026.
- Classificazione facoltativa e unica dei documenti per materia, modifica della classificazione e relativi filtri sono P0; il raggruppamento non introduce cartelle o legami con sessioni.
- Nessuna API CRUD autonoma per le tabelle ponte o per auth_sessions.

## Convenzioni del contratto

Prefisso di tutte le rotte: `/api/v1` (omesso nelle tabelle). E = educator, P = pedagogist, E/P = entrambi. Nel traguardo essenziale tutte le rotte richiedono access token Bearer salvo login; anche logout usa Bearer. Refresh non è esposto. Gli account devono essere attivi.

I path parameter `*_id` sono interi positivi. Eccezione approvata dal proprietario per GET e PATCH /students/{student_id}: le rotte usano il solo student_id: int, senza Path né controlli applicativi di positività o limite BIGINT. Un valore non convertibile in intero dà 422; 0, negativi e altri ID rappresentabili ma inesistenti danno 404. Valori oltre BIGINT non hanno una risposta applicativa garantita e possono produrre un errore database non tradotto in AppError. Questa scelta non modifica la validazione di educator_id nei body. La UUID di auth_sessions è un identificatore interno ai token e non un path pubblico. Date/ore ISO 8601 con offset obbligatorio; risposte UTC con suffisso Z. I numeri identificativi e le durate nel JSON devono essere interi, non stringhe o booleani.

JSON per i body ordinari; multipart/form-data per i file. Nessun body nelle GET o DELETE. Nessun body nei PUT di cancellazione dell'appuntamento e associazione documento-ragazzo. POST di logout e refresh senza body.

Gli schemi Pydantic rifiutano campi aggiuntivi. PATCH modifica solo i campi esplicitamente inviati; un payload vuoto è rifiutato. Omissione significa lasciare invariato, non impostare NULL. L'unica eccezione ai campi modificabili non nulli è subject_id nel PATCH del documento: NULL rimuove la classificazione. Campi del server (ID, ruolo assegnato, timestamp, autori, stato appuntamento, primo utilizzo, version e versione token) non sono scrivibili nel body. La versione attesa viene dichiarata negli header, non è un nuovo valore da salvare.

Testi di nome/cognome, cataloghi, scuola e descrizione vengono ripuliti degli spazi esterni e non possono risultare vuoti. Lunghezze massime come in 03-database.md. Email normalizzate in minuscolo e validate. Password: 12–128 caratteri, senza trim o alterazioni; nessun obbligo artificiale di categorie di caratteri. I payload di password non vengono registrati nei log né riportati negli errori.

### Limiti dei payload — P0

| Campo/operazione | Limite inclusivo |
|---|---|
| duration_minutes, creazione/modifica/rettifica | Intero 15–480; non stringa o booleano; nessun passo obbligatorio di 15 minuti |
| student_ids dell'appuntamento | 1–20 ID distinti |
| description dell'attività | 1–5.000 caratteri dopo trim, contando spazi interni e ritorni a capo |
| student_ids dell'attività | 1–20 ID distinti e sottoinsieme dei presenti della sessione |
| attendances | 1–20 elementi e corrispondenza esatta con i partecipanti |
| student_ids nel POST multipart di un PDF | 0–100 ID distinti per caricamento |
| PDF | 1–10.000.000 byte, contenuto validato |

Limiti superati di durata/testo/liste: 422; byte del PDF oltre il massimo: 413. Nessuna troncatura silenziosa. I 100 ID non sono il totale massimo di associazioni di un documento. Non si introducono tetti al numero complessivo di appuntamenti, attività per sessione o documenti per ragazzo. Date finite e calcolo di ends_at rappresentabile vengono validati prima del salvataggio.

### Versioni e salvataggi da dati superati — P0

Scelta tecnica del contratto per attuare l'approvazione: header `X-Expected-Version` con un singolo intero decimale positivo, per esempio `X-Expected-Version: 3`. Non si usa un ETag dell'intera rappresentazione annidata. UserRead, StudentRead, AppointmentRead, ActivityRead, CatalogRead e DocumentRead includono `version`, generata dal server, anche negli elementi delle liste: le GET singole P1 non servono per ottenere la versione.

| Scrittura | Versione richiesta |
|---|---|
| PATCH /users/{id}, PUT /users/{id}/password | X-Expected-Version dell'account interessato |
| PATCH /students/{id} | X-Expected-Version del ragazzo |
| PATCH/DELETE /subjects/{id}, equivalenti activity-types | X-Expected-Version della voce |
| PATCH /appointments/{id}, PATCH /appointments/{id}/correction, PUT cancellation/outcome, DELETE appuntamento | X-Expected-Version dell'appuntamento |
| POST /sessions/{id}/activities | X-Expected-Appointment-Version dell'appuntamento/sessione |
| PATCH/DELETE /activities/{id} | X-Expected-Version dell'attività e X-Expected-Appointment-Version del suo appuntamento |
| PATCH documento, PUT file, PUT/DELETE associazione ragazzo, DELETE documento | X-Expected-Version del documento |

`X-Expected-Appointment-Version` usa lo stesso formato. Header obbligatorio mancante, ripetuto o malformato: 422 validation_error. Risorsa autorizzata esistente ma versione diversa: 409 stale_version, senza modifiche. Il servizio verifica le versioni sotto blocco nella stessa transazione della scrittura; non basta una verifica preliminare nel router. Restano validi permessi, controlli di stato, conflitti d'agenda e i consueti 401/403/404.

Creazione: versione 1. Una modifica effettiva la incrementa una volta per risorsa. Richiesta identica con versione corrente: nessuna modifica di versione, autori o date. Una versione superata restituisce comunque 409. Idempotenza degli effetti non significa riaccettare una vecchia precondizione. Dopo 409 il client ricarica e fa riesaminare la modifica all'operatore, senza nuovo invio automatico.

L'appuntamento cambia versione anche per presenze, creazione/rimozione della sessione e creazione/modifica/eliminazione di attività. ActivityRead e OutcomeRead includono `appointment_version`. Le risposte riuscite alle scritture di attività espongono `X-Appointment-Version` dopo commit, anche nella DELETE 204. Le risposte di scrittura su risorse ancora esistenti espongono `X-Resource-Version` della risorsa modificata; vale anche per reset password e PUT/DELETE associazioni documenti con risposta 204. Per outcome è la versione dell'appuntamento. Nessuna versione della risorsa eliminata viene restituita. CORS ammette i due header di richiesta ed espone i due header di risposta.

Creazioni autonome, GET, login, refresh, logout e cambio password personale non richiedono versione attesa. Il cambio personale verifica la password corrente sotto il controllo transazionale previsto e incrementa comunque users.version, così una modifica amministrativa basata su dati precedenti viene rifiutata. Login/refresh/logout non incrementano users.version.

Esempio: Anna e Luca leggono l'appuntamento alla versione 3. Anna aggiunge Paolo e ottiene la versione 4. Luca invia il proprio elenco con X-Expected-Version: 3 e riceve 409 stale_version: Paolo non viene rimosso. Luca deve ricaricare e decidere nuovamente cosa salvare.

### Autore e data dell'ultima modifica — P0

ActorRead contiene id, first_name, last_name, senza email o dati di autenticazione. AppointmentRead e ActivityRead espongono updated_by (ActorRead) e updated_at. L'autore è inizializzato alla creazione e aggiornato sulle modifiche effettive; è ricavato dall'account autenticato, distinto da educator.

AppointmentRead espone anche outcome_updated_by (ActorRead o null) e outcome_updated_at (datetime o null), entrambi null prima del primo esito. OutcomeRead li espone non nulli. Identificano l'ultima modifica effettiva delle presenze/esito e sopravvivono alla rimozione della sessione vuota. Correzioni di data/educatore o attività non li cambiano.

Non è prevista una cronologia né un motivo obbligatorio. Eliminare un'attività aggiorna autore/data dell'appuntamento ma non conserva il contenuto eliminato. Rettificare il contesto dell'incontro non riscrive updated_by/updated_at delle attività: appointment_version segnala il cambiamento del contesto.

### Liste e paginazione — P0

Tutte le liste usano limit (default 20, intervallo 1–100) e offset (default 0, >= 0). Risposta `Page[T]`: items (lista T), total (conteggio filtrato), limit, offset. Lista vuota: 200, non 404.

```json
{"items": [], "total": 0, "limit": 20, "offset": 0}
```

Ordinamento fisso: utenti/educatori/ragazzi per last_name, first_name, id; cataloghi per name, id; appuntamenti per starts_at, id crescenti; attività per data appuntamento decrescente e id decrescente; documenti per created_at, id decrescenti. Non è previsto un parametro sort nell'MVP.

I filtri presenti insieme si combinano con AND. Gli identificatori inesistenti usati come filtro restituiscono lista vuota; identificatori inesistenti nel path o nei riferimenti di scrittura restituiscono 404. I parametri non implementati, compresi quelli P1 inviati all'MVP, devono essere rifiutati con 422 e non ignorati silenziosamente. La documentazione OpenAPI dell'MVP espone soltanto i filtri implementati.

## Filtri: necessari e rinviabili

I filtri sono facoltativi nelle richieste salvo specifica indicazione; P0 significa che la capacità di filtrarli va implementata nell'MVP, non che il client debba sempre passarli.

| Lista | P0 | P1 | Motivo del P0 |
|---|---|---|---|
| GET /users | is_active | q, role | Gestire account attivi e disattivati |
| GET /educators | is_active | q | Selezionare operatori assegnabili |
| GET /students | q, state | educator_id | Trovare un ragazzo e distinguere attivi/archiviati |
| GET /appointments | Nessuno; solo limit e offset | from, to, student_id, educator_id, status | Elenco completo paginato, senza filtri nel BASIC |
| GET /activities | Nessuno; solo limit e offset | student_id, session_id, subject_id, activity_type_id, educator_id, from, to | Elenco completo paginato |
| GET /subjects | state | q | Selezione delle voci attive e gestione delle disattivate |
| GET /activity-types | state | q | Come per le materie |
| GET /documents | student_id, subject_id, without_subject | q, uploaded_by, unassigned | Materiali del ragazzo raggruppabili per materia, inclusi quelli senza materia |

is_active: booleano, omesso include entrambi gli stati. students.state: active (default), archived, all. cataloghi.state: active (default), inactive, all. q: ricerca case-insensitive di sottostringa, 1–100 caratteri dopo trim; per ragazzi cerca nome, cognome o nome completo. La ricerca per educatore, ruolo, autore del documento ecc. non viene implementata nella prima versione.

Decisione approvata il 1 dicembre 2026: GET /appointments accetta soltanto limit e offset. I filtri student_id, from e to sono rinviati insieme a educator_id e status; inviarli nel BASIC dà 422. L'elenco include tutti gli appuntamenti, anche annullati, ordinati per starts_at e id crescenti. Il client deve paginare, senza presumere che una pagina contenga tutti gli incontri. Lo storico filtrato del ragazzo tramite GET /activities?student_id=... è stato successivamente rinviato: la GET attività accetta soltanto limit e offset.

Contratto futuro conservato per from/to degli appuntamenti: datetime con offset, estremi facoltativi, from < to se entrambi presenti. Seleziona intervalli che intersecano [from, to): ends_at > from e starts_at < to per gli estremi presenti. Questi filtri non sono implementati nel BASIC.

Documenti: subject_id è un ID positivo di materia; without_subject è booleano facoltativo (true: subject_id del documento NULL; false: non NULL; omesso: entrambi). subject_id insieme a without_subject=true dà 422 per filtri incompatibili. Con without_subject=false resta valido il filtro della materia specifica. Materia inesistente come filtro: lista vuota. Non si nascondono documenti classificati con materie oggi inattive. Gli esempi sono GET /documents?student_id=12&subject_id=2 e GET /documents?student_id=12&without_subject=true.

GET /documents restituisce sempre Page[DocumentRead], nell'ordine created_at/id decrescente, non un albero di cartelle. Ogni elemento include la materia: il futuro client raggruppa per ID (non per nome), con un gruppo NULL «Senza materia». Una singola pagina non è l'intera raccolta: il client deve caricare le pagine necessarie o paginare la sezione filtrata, senza considerare assenti materie/documenti solo perché non sono nella prima pagina. Per il riepilogo completo delle sezioni può leggere tutte le pagine dei documenti del ragazzo; non si introduce un endpoint di cartelle o un conteggio per gruppo nell'MVP.

## Autenticazione — traguardo essenziale del passo 4

Perimetro ridotto approvato il 30 novembre 2026. Questo traguardo precede il completamento del perimetro originario del passo 4. Schemi, dipendenze, servizi e tre rotte sono implementati. Integrazione HTTP verificata con PostgreSQL; prova nell’interfaccia Postman ancora da eseguire.

| Metodo e percorso | Accesso | Richiesta | Risposta |
|---|---|---|---|
| POST /auth/login | Credenziali | LoginRequest | 200 TokenRead, senza cookie |
| GET /auth/me | E/P, Bearer | Nessun body | 200 UserRead |
| POST /auth/logout | E/P, Bearer | Nessun body | 204; revoca della sessione corrente |

LoginRequest: email valida, normalizzata in minuscolo e senza spazi esterni; password di 12–128 caratteri senza trim. Campi aggiuntivi rifiutati. Gli errori di credenziali sono generici per non distinguere account inesistenti, disattivati e password errate.

TokenRead: access_token (stringa), token_type (letterale bearer), expires_in (secondi). Login con Cache-Control: no-store. Nessun token in URL o log; nessun refresh o cookie emesso.

```json
{"access_token": "<access-jwt>", "token_type": "bearer", "expires_in": 3600}
```

### Durata, verifica e revoca

Access JWT valido al massimo 60 minuti, con scadenza limitata da expires_at della sessione tecnica. Il login crea una sessione auth_sessions con durata di 60 minuti nel traguardo essenziale; non viene rinnovata. Scaduto il token, il client richiede un nuovo login. Nessun refresh o retry automatico.

Sono già implementate create_access_token e decode_access_token in core/security.py con PyJWT, HS256 e JWT_ACCESS_SECRET. Claim sub (ID utente come stringa), sid (UUID come stringa), token_version, iss, aud="access", type="access", iat ed exp. Algoritmo atteso fissato nel codice, mai scelto dal token. La dipendenza get_current_user è ora implementata in api/dependencies.py: valida gli identificativi e token_version e legge User/AuthSession per verificare gli stati correnti. Sono presenti require_educator e require_pedagogist. get_current_user è collegata a profilo e logout e verificata via HTTP. Le dipendenze di ruolo saranno collegate alle rotte riservate dei prossimi domini.

Ogni richiesta protetta verifica firma, finalità, scadenza, formato degli identificativi e della versione, utente attivo, token_version corrente, appartenenza e validità della sessione. Errori di autenticazione restituiscono un 401 generico con WWW-Authenticate: Bearer; ruolo insufficiente restituisce 403. Non è richiesta per ora la distinzione tramite codici applicativi tra token scaduto e revocato, poiché non esiste rinnovo automatico.

Logout richiede un access token valido e una sessione attiva; revoca solo quella sessione con commit prima del 204. I suoi token diventano inutilizzabili. Una richiesta successiva con la sessione già revocata riceve 401: è superato per questo traguardo il precedente logout idempotente via cookie refresh. Logout non modifica users.version o token_version. Il servizio get_profile usa l'identità già autenticata e legge User senza FOR UPDATE o secondo controllo della sessione: una lettura già autorizzata può completarsi mentre viene eseguito un logout; le richieste successive sono rifiutate. Questa semplificazione non si applica ai controlli prima delle scritture. Cambio/reset password e disattivazione, quando implementati, incrementano token_version; la riattivazione non ripristina vecchi token.

CORS conserva le origini esplicite. Il traguardo usa Authorization Bearer, non cookie di autenticazione: i controlli Origin/Referer legati al cookie sono rinviati insieme al refresh. La configurazione esistente, compresi JWT_REFRESH_SECRET, COOKIE_SECURE e allow_credentials, resta invariata e non attiva da sola cookie o refresh.

### Funzioni rinviate del perimetro originario

- POST /auth/refresh: refresh JWT con segreto/audience/finalità separati, scadenza assoluta a 7 giorni, rotazione atomica e revoca per riutilizzo. Blocchi users prima di auth_sessions; revoca salvata anche prima della risposta 401.
- Cookie host-only refresh_token, HttpOnly, Secure in HTTPS, SameSite=Lax, Path=/api/v1/auth; durata allineata alla scadenza assoluta. Controllo esatto Origin/Referer su login/refresh/logout da ripristinare insieme al flusso cookie; serializzazione dei refresh nel futuro client. Il passaggio dal logout Bearer al logout cookie richiederà una proposta esplicita.
- PUT /auth/password: current_password e new_password; revoca globale tramite token_version e aggiornamento users.version. Da riprendere prima dell'uso reale con gli operatori.
- Formato uniforme ErrorRead, codici applicativi auth e relativa gestione centralizzata. Restano progettati, non richiesti dal traguardo essenziale.

Nessuna di queste funzioni è autorizzata all'implementazione automatica dal solo piano ridotto.

## Account e selezione educatori

| Priorità | Metodo e percorso | Permesso | Richiesta → risposta |
|---|---|---|---|
| P0 | GET /users | P | Filtri → 200 Page[UserRead] |
| P0 | POST /users | P | EducatorCreate → 201 UserRead |
| Fuori MVP | PATCH /users/{user_id} | P | EducatorUpdate → 200 UserRead |
| Fuori MVP | PUT /users/{user_id}/password | P | PasswordReset → 204 |
| P0 | GET /educators | E/P | Filtri → 200 Page[EducatorRead] |
| P1 | GET /users/{user_id} | P | — → 200 UserRead |

EducatorCreate: first_name, last_name, email, password. Il server assegna role=educator e is_active=true. Non è possibile creare pedagogisti attraverso questa rotta. Un pedagogista dimostrativo è stato incluso nel SQL iniziale del passo 2, con hash password compatibile con pwdlib; la rotta di creazione utenti non è ancora implementata.

EducatorUpdate: almeno uno tra first_name, last_name, email, is_active. PasswordReset: new_password. Le rotte amministrative di modifica/reset possono agire solo su account educator; tentare di gestire un pedagogista restituisce 403. Nessun cambio di ruolo, nessun DELETE utenti.

Disattivazione: 409 pending_appointments se esistono appuntamenti scheduled con ends_at > istante del controllo server dopo i blocchi, inclusi quelli in corso. A fine uguale o precedente non bloccano. Riattivazione esplicita tramite is_active=true. Le vecchie assegnazioni restano visibili; un account inattivo non riceve nuovi incarichi ordinari, ma può essere selezionato nella rettifica di completed/no_show. GET /educators?is_active=false permette la selezione storica; is_active=true serve per nuove assegnazioni. Email duplicata: 409. Reset password invalida i token e incrementa users.version dell'educatore; non modifica la sessione del pedagogista.

UserRead: id, first_name, last_name, email, role, is_active, created_at, updated_at, version. EducatorRead: id, first_name, last_name, is_active. Password, hash e token_version non compaiono nelle risposte. Il dettaglio account P1 è rinviabile perché la lista P0 contiene già tutti i dati necessari alla gestione.

## Ragazzi — P0

| Metodo e percorso | Permesso | Richiesta → risposta |
|---|---|---|
| GET /students | E/P | Filtri → 200 Page[StudentRead] |
| GET /students/{student_id} | E/P | — → 200 StudentRead |
| POST /students | E | StudentCreate → 201 StudentRead |
| PATCH /students/{student_id} | E | StudentUpdate → 200 StudentRead |

StudentCreate: first_name, last_name, study_track, school_class, educator_id, tutti obbligatori. StudentUpdate: gli stessi campi facoltativi, più is_archived booleano. Nessun DELETE.

```json
{"first_name":"Marco","last_name":"Rossi","study_track":"Liceo scientifico","school_class":"3A","educator_id":4}
```

StudentRead: id, first_name, last_name, study_track, school_class, educator (EducatorRead), is_archived (derivato), archived_at (datetime o null), created_at, updated_at, version.

Archiviazione solo esplicita tramite `{"is_archived":true}`. Il server registra la data solo in risposta a questo comando; ripetere true non riscrive la data originaria. `false` riattiva dopo verifica del riferimento attivo. Mai archiviazione automatica per tempo trascorso, assenze o inattività. Omettere is_archived non cambia lo stato. Il client non può impostare archived_at direttamente.

409 per riferimento non assegnabile, versione superata o appuntamenti scheduled futuri/in corso che impediscono l'archiviazione (ends_at > istante del controllo dopo i blocchi); 404 per riferimenti mancanti. La riassegnazione è possibile nello stesso PATCH della riattivazione. L'anagrafica archiviata rimane consultabile e correggibile; non è selezionabile per nuovi appuntamenti, ma resta nei propri incontri passati durante rettifiche storiche e registrazione tardiva delle presenze.

## Appuntamenti — MVP FLUSSO BASIC

Nel BASIC sono inclusi GET lista/dettaglio, POST, cancellation e prima registrazione outcome. PATCH scheduled, correction e DELETE della matrice seguente sono rinviate, così come le correzioni delle presenze già registrate. Le descrizioni di queste operazioni sono conservate come contratto futuro.

| Metodo e percorso | Permesso | Richiesta → risposta |
|---|---|---|
| GET /appointments | E/P | Solo limit e offset → 200 Page[AppointmentRead] |
| GET /appointments/{appointment_id} | E/P | — → 200 AppointmentRead |
| POST /appointments | E | AppointmentCreate → 201 AppointmentRead |
| PATCH /appointments/{appointment_id} (rinviata) | E | AppointmentUpdate → 200 AppointmentRead |
| PATCH /appointments/{appointment_id}/correction | E | AppointmentCorrection → 200 AppointmentRead |
| PUT /appointments/{appointment_id}/cancellation | E | — → 201 AppointmentRead; 200 se già annullato |
| DELETE /appointments/{appointment_id} | E | — → 204 |
| PUT /appointments/{appointment_id}/outcome | E | OutcomeWrite → 201 OutcomeRead; solo scheduled, ripetizioni rifiutate con 409 |

AppointmentCreate: educator_id, starts_at, duration_minutes (intero 15–480), student_ids (da 1 a 20 ID positivi distinti). Stato iniziale scheduled, presenze NULL. Educatore e ragazzi devono essere attivi. Appuntamenti di gruppo hanno un solo operatore. Appuntamento e partecipazioni sono salvati insieme; non si crea una sessione alla prenotazione.

```json
{"educator_id":4,"starts_at":"2026-11-25T15:00:00+01:00","duration_minutes":45,"student_ids":[12,18]}
```

AppointmentUpdate: almeno uno degli stessi campi, senza NULL. Consentito solo per scheduled; per un esito già registrato si usa correction. student_ids sostituisce l'intero elenco in transazione e deve contenere da 1 a 20 ragazzi. Modificare solo l'inizio conserva la durata; modificare la durata ricalcola la fine. ends_at e status non sono scrivibili. Tutte le modifiche ricontrollano i conflitti e richiedono X-Expected-Version dell'appuntamento.

AppointmentRead: id, educator (EducatorRead), starts_at, ends_at, duration_minutes, status, cancelled_at (nullable), session_id (nullable), participants (lista di ParticipantRead), created_at, updated_at, updated_by (ActorRead), outcome_updated_by (nullable ActorRead), outcome_updated_at (nullable datetime), version. ParticipantRead: student_id, first_name, last_name, attendance (present/absent/null).

```json
{"id":30,"educator":{"id":4,"first_name":"Anna","last_name":"Bianchi","is_active":true},"starts_at":"2026-11-25T14:00:00Z","ends_at":"2026-11-25T14:45:00Z","duration_minutes":45,"status":"scheduled","cancelled_at":null,"session_id":null,"participants":[{"student_id":12,"first_name":"Marco","last_name":"Rossi","attendance":null},{"student_id":18,"first_name":"Giulia","last_name":"Verdi","attendance":null}],"created_at":"2026-11-25T09:00:00Z","updated_at":"2026-11-25T09:00:00Z","updated_by":{"id":4,"first_name":"Anna","last_name":"Bianchi"},"outcome_updated_by":null,"outcome_updated_at":null,"version":1}
```

Annullamento consentito da scheduled; ripeterlo su cancelled con versione corrente è idempotente e conserva cancelled_at originale. Con una vecchia versione dà 409 stale_version. completed/no_show: 409 invalid_appointment_state. Nessun ripristino.

DELETE appuntamento rinviata oltre il BASIC. Contratto futuro: eliminazione solo scheduled senza sessione, per inserimento errato. Verifica X-Expected-Version, elimina prima le partecipazioni e poi l'appuntamento nella stessa transazione con blocco e ricontrollo. Nessuna cancellazione dei ragazzi. Gli altri stati danno 409. Una seconda DELETE su una risorsa già eliminata dà 404.

### Rettifica storica — rinviata oltre il BASIC

PATCH /appointments/{appointment_id}/correction richiede X-Expected-Version e AppointmentCorrection: almeno uno fra starts_at, duration_minutes (15–480) ed educator_id. Nessun NULL; student_ids, status, ends_at e autori non sono accettati (422). Consentita solo per completed/no_show; scheduled/cancelled danno 409 invalid_appointment_state. È una correzione esplicita, non una riapertura o riprogrammazione.

Modificare solo starts_at conserva la durata; duration_minutes ricalcola ends_at a partire dall'inizio risultante. La nuova fine deve essere <= istante del controllo server dopo i blocchi; altrimenti 409 appointment_not_finished. Anche gli incontri no_show rispettano questo limite. Le sovrapposizioni si verificano per il nuovo educatore e tutti i partecipanti, inclusi gli assenti, rispetto agli altri appuntamenti non cancelled.

L'educatore scelto deve esistere e avere ruolo educator, ma può essere oggi disattivato. ID inesistente: 404; ruolo non assegnabile: 409 invalid_educator. I ragazzi già associati possono essere oggi archiviati. Non si aggiungono/sostituiscono partecipanti, non si modifica il riferimento anagrafico dei ragazzi e non si verifica uno storico di attivazioni che il sistema non conserva. Il richiedente deve sempre essere un educatore attivo.

Sessione e attività possono essere già compilate: rimangono identiche per ID e associazioni. La correzione cambia il contesto mostrato nello storico e la versione/autore/data dell'appuntamento, non l'autore dell'ultima modifica diretta delle attività né outcome_updated_*. Non è richiesta l'eliminazione di attività.

Esempio di body, dopo la fine del nuovo intervallo e senza conflitti:

```json
{"starts_at":"2026-11-25T16:00:00+01:00","duration_minutes":60,"educator_id":7}
```

Con la versione corrente, risposta 200 AppointmentRead aggiornato; la versione aumenta soltanto se i valori cambiano. Un errore annulla tutta la correzione.

### Esito e presenze — P0

Perimetro corrente del 2 dicembre: prima registrazione da scheduled, solo da ends_at in poi, con elenco completo delle presenze. Almeno un presente produce completed e crea la sessione; tutti assenti produce no_show senza sessione. Una ripetizione anche identica con versione corrente dà 409 invalid_appointment_state; una versione superata dà prima 409 stale_version. Si accetta soltanto scheduled. Cambiare presenze già registrate o passare fra completed e no_show è rinviato: richiesta di modifica su incontro concluso dà 409 invalid_appointment_state. Non si rimuove la sessione nel BASIC, neppure eliminando l'ultima attività. Le regole di correzione nei paragrafi seguenti sono soltanto progettazione futura.

OutcomeWrite: attendances, lista da 1 a 20 elementi con esattamente tutti i partecipanti, una volta ciascuno. Ogni elemento contiene student_id e status (present oppure absent). Richiede X-Expected-Version dell'appuntamento, ricavata da AppointmentRead o dalla precedente risposta di esito/attività.

```json
{"attendances":[{"student_id":12,"status":"present"},{"student_id":18,"status":"absent"}]}
```

Da ends_at in poi l'educatore registra il primo esito da scheduled. Almeno un presente: crea la sessione e imposta completed; tutti assenti: no_show senza sessione. L'operazione è atomica e restituisce 201. Non sono ammesse ripetizioni o correzioni, nemmeno identiche; nessuna sessione viene rimossa. Nessuna chiusura automatica al trascorrere dell'orario. Si possono registrare esiti passati anche se l'educatore incaricato è oggi inattivo o i ragazzi sono archiviati; la richiesta deve provenire da un educatore attivo.

Contratto futuro delle correzioni, escluso dal BASIC: no_show può diventare completed; completed può correggere presenze e può diventare no_show. Rendere assente un ragazzo con attività nell'incontro dà 409 attendance_has_activities: prima correggere/eliminare le attribuzioni attraverso le API attività, poi rileggere la versione del padre. Se altri ragazzi restano presenti, le loro attività non impediscono la correzione. Se tutti diventano assenti, si verifica che non esista alcuna attività e si elimina la sessione vuota nello stesso commit di stato e presenze, senza cancellare appuntamento o partecipazioni. Non si eliminano attività automaticamente. cancelled non ammette esito. La composizione dei partecipanti non cambia attraverso questa rotta.

Eliminare l'ultima attività non cambia l'esito e non elimina la sessione: serve il comando outcome esplicito. Un successivo ritorno a completed ricrea la sessione con la stessa PK dell'appuntamento, ma la versione del padre continua ad aumentare. La tracciabilità dell'esito sopravvive alla rimozione della sessione perché appartiene all'appuntamento.

OutcomeRead: appointment_id, status (completed/no_show), session_id (intero o null), attendances (come nel body), appointment_version, outcome_updated_by (ActorRead), outcome_updated_at. Per questa rotta l'esito è registrato, quindi autore e data non sono nulli.

```json
{"appointment_id":30,"status":"completed","session_id":30,"attendances":[{"student_id":12,"status":"present"},{"student_id":18,"status":"absent"}],"appointment_version":2,"outcome_updated_by":{"id":4,"first_name":"Anna","last_name":"Bianchi"},"outcome_updated_at":"2026-11-25T15:00:00Z"}
```

Errori: 422 per struttura, durata, duplicati, header o elenco presenze incompleto; 404 per riferimenti inesistenti; 409 per versione superata, sovrapposizioni, stato incompatibile, attività che impediscono la correzione o conclusione anticipata. Il rifiuto per risorse inattive riguarda creazione/nuove assegnazioni ordinarie, non le eccezioni storiche sopra definite. Appuntamenti cancellati non occupano l'intervallo. I conflitti sono verificati anche con richieste concorrenti, secondo 03-database.md.

## Cataloghi — sole liste nel MVP FLUSSO BASIC

Per la demo si usano GET /subjects e GET /activity-types e dati precompilati. POST/PATCH già implementate restano disponibili ma sono escluse dal percorso richiesto; non si completano PATCH tipologie o DELETE. La matrice sotto conserva il contratto originario: le etichette P0 delle scritture non sono obblighi del BASIC.

La stessa matrice vale per `/subjects` e `/activity-types`. L'ID nel path identifica una voce del rispettivo catalogo.

| Priorità | Metodo e percorso (esempio materie) | Permesso | Richiesta → risposta |
|---|---|---|---|
| P0 | GET /subjects | E/P | Filtri → 200 Page[CatalogRead] |
| P0 | POST /subjects | E | CatalogCreate → 201 CatalogRead |
| P0 | PATCH /subjects/{subject_id} | E | CatalogUpdate → 200 CatalogRead |
| P0 | DELETE /subjects/{subject_id} | E | — → 204 |
| P1 | GET /subjects/{subject_id} | E/P | — → 200 CatalogRead |

Per activity-types si sostituisce il percorso e si usa activity_type_id. CatalogCreate: name. CatalogUpdate: name e/o is_active. CatalogRead: id, name, is_active, first_used_at (nullable), can_delete (booleano derivato), created_at, updated_at, version. PATCH e DELETE richiedono X-Expected-Version. L'impostazione del primo utilizzo incrementa la versione della voce: per subjects può provenire da un'attività o un documento, per activity_types soltanto da un'attività.

Esempi: creazione `{"name":"Matematica"}`; disattivazione `{"is_active":false}`; riattivazione `{"is_active":true}`. Nessuna disattivazione automatica. Il nome è univoco senza distinzione maiuscole, anche tra voci inattive. La rinomina vale anche nello storico e nei raggruppamenti dei documenti classificati con quella materia.

Eliminazione solo se first_used_at è NULL e non esistono riferimenti: per subjects da attività e documenti, per activity_types dalle sole attività. Altrimenti 409 catalog_already_used, dopo la verifica della versione attesa. can_delete è un suggerimento per il client, non sostituisce il controllo transazionale. Cancellare o riclassificare tutti i documenti/attività non azzera first_used_at. Anche un documento non associato a ragazzi rende utilizzata la materia. 409 anche per nome duplicato.

## Attività svolte e storico — creazione, lettura ed eliminazione nel BASIC

Sono richieste POST, GET senza filtri con sola paginazione limit/offset e DELETE. I filtri student_id e session_id sono rinviati: inviarli restituisce 422. PATCH attività è rinviata; ActivityUpdate e le sue regole restano progettazione futura. Per correggere un'attività si può eliminarla e reinserirla. Il dettaglio singolo P1 resta rinviato. Queste attività sono distinte dalle tipologie precompilate.

| Priorità | Metodo e percorso | Permesso | Richiesta → risposta |
|---|---|---|---|
| P0 | GET /activities | E/P | limit/offset → 200 Page[ActivityRead] |
| P0 | POST /sessions/{session_id}/activities | E | ActivityCreate → 201 ActivityRead |
| Rinviata | PATCH /activities/{activity_id} | E | ActivityUpdate → 200 ActivityRead |
| P0 | DELETE /activities/{activity_id} | E | — → 204 |
| P1 | GET /activities/{activity_id} | E/P | — → 200 ActivityRead |

ActivityCreate: subject_id, activity_type_id, description (1–5.000 caratteri dopo trim), student_ids (1–20 ID distinti appartenenti ai presenti). ActivityUpdate: almeno uno degli stessi campi; session_id non è modificabile. session_id del path è la PK condivisa con l'appuntamento. La sessione deve già esistere: le attività si aggiungono subito dopo la registrazione dell'esito o in un secondo momento, senza creare manualmente altre sessioni.

POST richiede X-Expected-Appointment-Version; PATCH/DELETE richiedono anche X-Expected-Version dell'attività. Il servizio blocca prima l'appuntamento e ricontrolla sessione, versioni e presenze. Se la sessione è stata rimossa: 404; se è stata ricreata e si usa una vecchia versione del padre: 409 stale_version. Dopo una modifica effettiva cambia la versione dell'appuntamento e, per PATCH, quella dell'attività. Le versioni correnti sono restituite come sopra specificato.

```json
{"subject_id":2,"activity_type_id":5,"description":"Esercizi sulle frazioni e correzione guidata.","student_ids":[12]}
```

Tutti i ragazzi devono essere presenti nello stesso incontro. I cataloghi selezionati devono essere attivi. Se un'attività storica conserva lo stesso riferimento a una voce ormai inattiva, è consentito correggere descrizione/partecipanti senza selezionare nuovamente una voce. Cambiare riferimento richiede una voce attiva. Primo utilizzo registrato nella stessa transazione.

ActivityRead: id, session_id, appointment_starts_at, educator (EducatorRead), subject e activity_type (ciascuno id/name/is_active), description, students (lista id/first_name/last_name), created_at, updated_at, updated_by (ActorRead), version, appointment_version. Data e operatore sono quelli correnti dell'appuntamento, comprese eventuali rettifiche storiche.

GET /activities restituisce tutte le attività paginate con i ragazzi associati. Storico filtrato per ragazzo e filtro per incontro rinviati; student_id e session_id non sono ammessi nel BASIC. La lista contiene già i dettagli necessari a visualizzazione e modifica; GET singola è rinviabile. Nessuna duplicazione dell'attività condivisa: activity_students associa i partecipanti.

Eliminazione rimuove solo attività e associazioni, non sessione o cataloghi. Semplificazione approvata del servizio DELETE: non ricontrolla status completed, garantito dal flusso BASIC senza modifiche esito, né verifica esplicitamente la sessione mancante, impedita dalla FK di Activity. Conserva autenticazione/ruolo, blocchi e controllo delle versioni; ammette ragazzi archiviati e cataloghi inattivi senza ricontrollarne lo stato. La garanzia applicativa su completed va riesaminata quando si introducono correzioni esito. Aggiorna autore/data/versione dell'appuntamento, senza conservare il contenuto eliminato; risposta 204 con X-Appointment-Version. Errori: 404 risorse inesistenti; 409 versione superata, ragazzo non presente/non appartenente all'incontro o catalogo non selezionabile; 422 body/header non valido. I filtri temporali P1, quando implementati, useranno starts_at dell'appuntamento, anche rettificato, e non created_at dell'attività.

## Documenti — interamente fuori MVP, progetto futuro

| Priorità | Metodo e percorso | Permesso | Richiesta → risposta |
|---|---|---|---|
| Fuori MVP | GET /documents | E/P | Filtri → 200 Page[DocumentRead] |
| Fuori MVP | POST /documents | E | Multipart → 201 DocumentRead |
| Fuori MVP | PATCH /documents/{document_id} | E | DocumentUpdate → 200 DocumentRead |
| Fuori MVP | GET /documents/{document_id}/file | E/P | disposition → 200 PDF |
| Fuori MVP | PUT /documents/{document_id}/file | E | Multipart nuovo file → 200 DocumentRead |
| Fuori MVP | PUT /documents/{document_id}/students/{student_id} | E | — → 204 |
| Fuori MVP | DELETE /documents/{document_id}/students/{student_id} | E | — → 204 |
| Fuori MVP | DELETE /documents/{document_id} | E | — → 204 |
| Fuori MVP | GET /documents/{document_id} | E/P | — → 200 DocumentRead |

POST: multipart con file obbligatorio, student_ids facoltativo ripetibile e subject_id facoltativo singolo, es. file=<PDF>, student_ids=12, student_ids=18, subject_id=2. I campi numerici multipart sono stringhe decimali convertite e validate come ID positivi; subject_id ripetuto, vuoto o letterale "null" dà 422. Omettere subject_id crea un documento senza materia. Massimo 100 ID distinti di ragazzi nel singolo caricamento; duplicati o limite superato danno 422 senza creare documento/associazioni. Omettere i ragazzi crea un documento non associato, anche se classificato per materia. La materia deve esistere ed essere attiva; il suo primo utilizzo è registrato nello stesso commit del documento. Il rollback annulla anche il primo utilizzo; un esito di commit incerto segue la riconciliazione prevista in 02-architettura-tecnica.md, senza presumere che il documento non sia stato salvato.

PUT file accetta solo file, conserva ID, subject_id e associazioni ai ragazzi e richiede X-Expected-Version del documento. I singoli collegamenti successivi possono portare il totale dei ragazzi oltre 100 e non modificano la classificazione.

DocumentRead: id, original_filename, content_type (application/pdf), size_bytes, uploaded_by (id/first_name/last_name), subject (oggetto id/name/is_active oppure null), students (lista id/first_name/last_name), created_at, updated_at, version. storage_key non esposto. Autore della versione corrente del PDF ricavato dall'account autenticato, non dal body; un cambio di materia o di associazioni non cambia uploaded_by. Il nome del gruppo deriva dalla materia corrente; NULL è visualizzato come «Senza materia».

### Modifica della materia del documento — P0

DocumentUpdate accetta soltanto subject_id: un intero JSON positivo per assegnare la materia oppure null per rimuoverla. Il campo deve essere presente; {} o campi aggiuntivi danno 422. Non sono ammessi modifica del file, dei ragazzi associati, del nome originale o dell'autore tramite questa rotta. Richiede X-Expected-Version del documento e restituisce 200 DocumentRead con X-Resource-Version.

Esempi di body distinti:

```json
{"subject_id":2}
```

```json
{"subject_id":null}
```

Una materia diversa deve essere attiva: ID inesistente dà 404, nuova selezione inattiva dà 409 inactive_resource. Inviare la stessa materia già collegata, anche se oggi inattiva, è consentito come richiesta senza cambiamenti con versione corrente. Rimuovere la materia è sempre consentito nei limiti dei permessi/versioni. Disattivare una materia non impedisce download, sostituzione del file o modifiche dei ragazzi associati mantenendo quella classificazione.

La correzione riguarda il documento condiviso: aggiorna il raggruppamento per tutti i ragazzi associati. Modifica effettiva: incremento documents.version e updated_at, verifica della nuova materia e primo utilizzo nello stesso commit; nessuna modifica fisica del PDF, di uploaded_by o delle associazioni. Il primo utilizzo della vecchia materia non viene azzerato. Le versioni superate danno 409 stale_version senza effetti.

### File e associazioni ai ragazzi

GET file: disposition=inline (default) o attachment; P0 perché visualizzazione e download sono entrambi richiesti. Risposta binaria application/pdf, con Content-Disposition coerente. Accesso Bearer autenticato anche per il PDF: il futuro client potrà recuperare il file via fetch e visualizzare un Blob, senza inserire token nell'URL e senza esporre percorsi statici pubblici.

PUT/DELETE associazione richiedono X-Expected-Version del documento. Con versione corrente PUT è idempotente e DELETE dà 204 anche se il collegamento è già assente, purché documento e ragazzo esistano. Un collegamento effettivamente aggiunto/rimosso incrementa documents.version e aggiorna updated_at; una ripetizione senza cambiamenti no. La risposta 204 include X-Resource-Version. Non elimina il file quando rimane senza associazioni. Gli educatori possono associare materiali anche ad anagrafiche archiviate, che restano correggibili.

DELETE documento controlla X-Expected-Version prima di rimuovere collegamenti e PDF tramite il servizio di storage. Non elimina ragazzi o attività. Il servizio coordina scritture e recupero da guasti secondo 02-architettura-tecnica.md: 204 solo quando l'operazione è completata; se la rimozione fisica finale fallisce restituisce 503 e mantiene una possibilità di ritentare. Se il record è già stato rimosso e resta soltanto il residuo privato di quella cancellazione, il retry autenticato può completarne la pulizia senza confrontare una versione DB ormai inesistente; richiede comunque l'header valido della richiesta originale. Non è un modo di ignorare la versione di un documento esistente. Record assente senza residui: 404. Nessun documento parziale deve rimanere dopo un caricamento con riferimenti non validi.

Errori specifici: 413 oltre 10.000.000 byte; 415 contenuto non PDF; 422 file vuoto/body o filtri errati; 404 documento/ragazzo/materia mancante; 409 versione superata o nuova materia inattiva; 503 storage temporaneamente indisponibile. Non basta verificare estensione o MIME dichiarato. Il limite riguarda i byte del file: il limite del body multipart deve considerare separatamente l'overhead.

## Rotte P1 e alternativa già disponibile in P0

| Rotta P1 | Alternativa nell'MVP |
|---|---|
| GET /users/{user_id} | GET /users include UserRead |
| GET /subjects/{subject_id} | GET /subjects include CatalogRead |
| GET /activity-types/{activity_type_id} | GET /activity-types include CatalogRead |
| GET /activities/{activity_id} | GET /activities filtrato per sessione/ragazzo include ActivityRead |
| GET /documents/{document_id} | GET /documents include DocumentRead; il file ha già una rotta P0 |
| GET /appointments/{appointment_id}/outcome | GET /appointments/{appointment_id} include stato, session_id e presenze |
| GET /sessions | GET /appointments + attività; nessuna vista autonoma sessioni necessaria all'MVP |
| GET /sessions/{session_id} | GET /appointments/{session_id} per il contesto; filtro attività per session_id rinviato |

GET outcome richiederà E/P e risponderà 200 OutcomeRead oppure 404 se non ancora registrato. GET sessions richiederà E/P e risponderà Page[SessionRead]; filtri from, to, educator_id, student_id (quest'ultimo solo presenze effettive). GET session singola risponderà SessionRead o 404, anche quando la sessione è stata rimossa per tutti assenti. SessionRead: appointment_id, educator, starts_at, ends_at, participants, activities_count, created_at, updated_at, appointment_version, outcome_updated_by, outcome_updated_at. Il count riguarda tutte le attività della sessione; i partecipanti mantengono presenze/assenze. Le liste sessioni saranno ordinate per starts_at e appointment_id decrescenti; gli orari riflettono eventuali rettifiche.

Non introdurre nel frattempo POST/PATCH/DELETE generici sulle sessioni pedagogiche: creazione, presenze e rimozione della sessione vuota passano sempre da outcome. La correzione di data/orario/educatore passa da appointments/{id}/correction. L'assenza della lettura autonoma P1 non impedisce di creare attività tramite la rotta P0 sotto sessions.

## Errori comuni e validazione

**Traguardo essenziale approvato:** errori HTTP tramite HTTPException, con risposta standard `{"detail": "messaggio"}`. È implementato e registrato in main.py un unico gestore RequestValidationError che restituisce 422 e {"detail": "I dati inviati non sono validi."}, senza body, valori ricevuti o contesto di validazione. Verificato anche tramite la rotta HTTP di login nel blocco 4. Nessuna mappa generale codice/status. AppError e gli schemi già presenti restano inutilizzati; non vengono eliminati. I codici dei domini successivi sotto elencati restano riferimenti di progettazione, non un obbligo di implementarli ora.

**Formato uniforme rinviato:** ErrorRead: error con code (stringa stabile inglese), message (testo leggibile italiano), details (lista, eventualmente vuota, di field/reason). Non riportare password, token, percorsi interni o query SQL. Nella futura gestione uniforme gli errori Pydantic saranno adattati a questo formato senza includere il valore di input riservato.

```json
{"error":{"code":"appointment_overlap","message":"L'educatore ha già un appuntamento in questo intervallo.","details":[{"field":"educator_id","reason":"time_conflict"}]}}
```

| HTTP | Quando |
|---|---|
| 200 | Lettura/modifica riuscita |
| 201 | Creazione; Location per la risorsa creata dove applicabile |
| 204 | Successo senza body |
| 401 | Login non valido, access/refresh assente, scaduto, revocato o non valido |
| 403 | Ruolo insufficiente oppure controllo origine/CSRF fallito |
| 404 | Risorsa path/riferimento di scrittura inesistente |
| 409 | Conflitto di stato, versione superata, sovrapposizione, duplicato o cancellazione non consentita |
| 413 | File troppo grande |
| 415 | File non PDF |
| 422 | Tipi, campi, formati, query, header di versione o limiti del payload non validi |
| 503 | Storage temporaneamente indisponibile |

Codici applicativi del contratto completo (auth e formato uniforme rinviati): invalid_credentials, access_token_expired, invalid_access_token, invalid_refresh_token, refresh_reuse_detected, forbidden, untrusted_origin, not_found, validation_error, stale_version, duplicate_email, duplicate_catalog_name, appointment_overlap, invalid_appointment_state, appointment_not_finished, pending_appointments, inactive_resource, invalid_educator, catalog_already_used, invalid_activity_participant, attendance_has_activities, file_too_large, unsupported_file_type, storage_unavailable.

stale_version identifica un conflitto di modifica, distinto dalla revoca token: non provoca refresh dell'autenticazione. Esempio di messaggio: «I dati sono stati modificati da un altro operatore. Ricarica e verifica le modifiche prima di salvare.» Nessun retry automatico con una nuova versione.

Nel futuro flusso con refresh, token/token_version/sessione di autenticazione non validi non dovranno diventare access_token_expired: il client non deve tentare rinnovi automatici su revoche. 403 non provoca refresh. Le risposte 401 delle rotte Bearer includono WWW-Authenticate: Bearer. La versione di una risorsa modificabile usa invece il distinto errore 409 stale_version.

## Stato della Fase 4

Passi 1–3 completati: ambiente, SQL e modelli ORM. I quattro blocchi auth essenziali sono approvati e implementati, incluse rotte, collegamento a main.py, conversione di PermissionError in 401 e no-store sul login. Verificate richieste HTTP reali con PostgreSQL; resta la prova nell’interfaccia Postman. Il perimetro originario resta aperto per le funzionalità rinviate. Stato effettivo in 05-stato-lavori.md.



Setup con venv/pip, PostgreSQL esistente e SQL iniziale; nessuna migrazione, Docker o suite automatica. Schemas e services restano confermati, scripts escluso, configurazione os.environ. I domini successivi e le priorità P0/P1 restano invariati. Non si aggiungono endpoint per la sola verifica tecnica.
