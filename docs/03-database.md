# Database: modello concettuale e tecnico

## MVP FLUSSO BASIC — aggiornato il 2 dicembre 2026

Obiettivo della demo: ragazzo → appuntamento con ragazzi associati → prima registrazione esito/presenze e sessione automatica → inserimento, consultazione ed eliminazione delle attività svolte → consultazione delle attività con i ragazzi associati; storico filtrato del ragazzo rinviato.

Inclusi: gestione ragazzi già completata; agenda con creazione, elenco, dettaglio e annullamento; prima registrazione delle presenze con esito completed/no_show e creazione automatica della sessione se esiste almeno un presente; creazione, elenco completo paginato senza filtri ed eliminazione delle attività svolte. I filtri student_id e session_id e lo storico filtrato del ragazzo sono rinviati. L'annullamento resta distinto dall'archiviazione del ragazzo. Nessun CRUD autonomo delle sessioni. Ulteriore semplificazione approvata: outcome accetta solo la prima registrazione da scheduled; anche le ripetizioni identiche sono rifiutate. Si controlla prima la versione: se superata, 409 stale_version; con versione corrente e stato diverso da scheduled, 409 invalid_appointment_state. Ogni registrazione riuscita restituisce 201, senza risposta alternativa 200. La ripetizione dell'annullamento resta consentita con versione corrente. Per correggere una prenotazione scheduled si può annullarla e ricrearla; per correggere un'attività si può eliminarla e reinserirla.

Materie e tipologie di attività sono cataloghi precompilati nel database, da consultare e selezionare. Le loro scritture sono escluse dalla demo: le POST e la PATCH materie già implementate restano disponibili, senza rimozione o disabilitazione; non si completa la gestione dei cataloghi. Le prove Postman della PATCH materie restano non confermate e non bloccano questo MVP. ActivityType è una voce di catalogo; Activity è un'attività svolta, per cui restano incluse creazione, lettura ed eliminazione, mentre la modifica è rinviata.

Rinviati: modifica degli appuntamenti scheduled, correzioni delle presenze già registrate (incluse transizioni completed/no_show e rimozione della sessione vuota tramite outcome), modifica delle attività, completamento delle scritture dei cataloghi, DELETE appuntamenti e rettifica storica di data/orario/educatore, PDF, ampliamenti account/auth e funzionalità P1. Restano disponibili elenco/creazione educatori e account demo. La progettazione delle funzioni rinviate è conservata, ma non costituisce un obbligo della demo.

Restano obbligatori permessi, revoca auth, versioni, transazioni, limiti, conflitti di orario, coerenza dei partecipanti/presenti, tracciabilità e primo utilizzo dei cataloghi. Si conservano tabelle, modelli, dati, dipendenze e codice esistenti; nessun reset del database o riesecuzione di init.sql. Usare dati fittizi senza legare il codice a ID o nomi demo.

La riduzione approvata il 2 dicembre prevale sui perimetri precedenti e sulle etichette P0 delle funzioni ora rinviate. Activity è un'attività svolta: nel BASIC si implementano creazione, lettura ed eliminazione, non il CRUD completo. Priorità: dettaglio e annullamento appuntamenti → prima registrazione presenze/sessione → attività → verifica integrata. Metodo invariato: codice semplice, proposta e approvazione file per file, piccoli passi con spiegazione.

Stato: modello consolidato, integrato con autenticazione, correzioni storiche, versioni e tracciabilità minima approvate. Ultimo aggiornamento: 30 novembre 2026 (traguardo auth essenziale senza refresh; schema invariato).

Riferimento funzionale: [01-funzionalita.md](01-funzionalita.md). Contratti e priorità: [04-api.md](04-api.md). La progettazione tecnica e il piano approvato della Fase 4 sono in [02-architettura-tecnica.md](02-architettura-tecnica.md). Il 27 novembre 2026 sono stati completati i passi 1–3 con Python 3.12/PostgreSQL 16: le 12 tabelle sono implementate in sql/init.sql, inizializzate con dati fittizi in be_arkemis e mappate in app/models. Engine e Session sono presenti; API e regole dei servizi restano da implementare. Il traguardo ridotto del passo 4 è approvato; codice da proporre e approvare blocco per blocco. Stato effettivo in [05-stato-lavori.md](05-stato-lavori.md).

## Scelte generali

Per il BASIC ridotto il 2 dicembre, nessuna tabella, relazione o vincolo viene eliminato. I paragrafi su modifica appuntamenti/attività, correzioni delle presenze e rimozione della sessione descrivono funzionalità future. Il percorso corrente crea la sessione soltanto al primo esito con presenti; la cancellazione dell'ultima attività conserva sessione ed esito. Le versioni e la tracciabilità restano applicate alle scritture incluse.

Il modello contiene 12 tabelle: le 11 già definite (incluse tre tabelle ponte), più auth_sessions per revoca dell'autenticazione e futuro refresh. Un solo studio non richiede una tabella multi-studio. I gruppi sono i partecipanti degli appuntamenti, senza identità autonoma. Educatore di riferimento ed educatore incaricato dell'appuntamento sono distinti: sostituzioni e riassegnazioni non riscrivono lo storico.

- Nomi di tabelle e colonne in inglese, snake_case.
- Tutti i campi sono `NOT NULL`, salvo esplicita indicazione nullable.
- Gli identificatori autonomi sono `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`, eccetto auth_sessions.id, UUID casuale generato dal backend.
- Le tabelle ponte hanno chiavi primarie composte; non richiedono ID aggiuntivi.
- I testi obbligatori devono soddisfare un controllo di non vuoto dopo trim.
- Tutti gli istanti usano `TIMESTAMPTZ`; applicazione con date consapevoli del fuso e visualizzazione locale `Europe/Rome`.
- `users`, `students`, `appointments`, `sessions`, `activities`, `documents`, `subjects` e `activity_types` includono `created_at` e `updated_at`, entrambi `TIMESTAMPTZ NOT NULL DEFAULT now()`. Il backend aggiorna `updated_at` a ogni modifica; il default agisce solo all'inserimento.
- I campi senza default esplicito devono essere forniti dall'operazione di inserimento, salvo identificatori generati.
- `users`, `students`, `appointments`, `activities`, `documents`, `subjects` e `activity_types` includono `version INTEGER NOT NULL DEFAULT 1 CHECK (version >= 1)`. È una versione delle scritture, distinta da users.token_version e dalla generazione del refresh. È assegnata/incrementata dal server; il client può soltanto dichiarare la versione attesa secondo 04-api.md.
- Le PK tecniche sono immutabili; le FK usano ON UPDATE NO ACTION. Le nuove FK verso gli autori delle modifiche sono ON DELETE RESTRICT. Non si aggiungono tabelle: restano 12.

## Modello ER

```mermaid
erDiagram
    USERS ||--o{ AUTH_SESSIONS : autentica
    USERS ||--o{ STUDENTS : segue
    USERS ||--o{ APPOINTMENTS : conduce
    USERS ||--o{ APPOINTMENTS : ultima_modifica
    USERS |o--o{ APPOINTMENTS : ultimo_esito
    APPOINTMENTS ||--|{ APPOINTMENT_STUDENTS : comprende
    STUDENTS ||--o{ APPOINTMENT_STUDENTS : partecipa
    APPOINTMENTS ||--o| SESSIONS : produce
    SESSIONS ||--o{ ACTIVITIES : contiene
    USERS ||--o{ ACTIVITIES : ultima_modifica
    SUBJECTS ||--o{ ACTIVITIES : classifica
    SUBJECTS |o--o{ DOCUMENTS : classifica
    ACTIVITY_TYPES ||--o{ ACTIVITIES : classifica
    ACTIVITIES ||--|{ ACTIVITY_STUDENTS : riguarda
    APPOINTMENT_STUDENTS ||--o{ ACTIVITY_STUDENTS : svolge
    USERS ||--o{ DOCUMENTS : carica
    DOCUMENTS ||--o{ DOCUMENT_STUDENTS : associato
    STUDENTS ||--o{ DOCUMENT_STUDENTS : possiede
```

Il diagramma esprime anche cardinalità funzionali, come almeno un partecipante per appuntamento: tali minimi richiedono controlli applicativi e non sono automaticamente garantiti dalle sole FK.

## 1. users

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | BIGINT | PK generata |
| first_name | VARCHAR(100) | Non vuoto |
| last_name | VARCHAR(100) | Non vuoto |
| email | VARCHAR(254) | UNIQUE, non vuota, normalizzata in minuscolo e senza spazi esterni |
| password_hash | TEXT | Non vuoto; mai password in chiaro |
| role | VARCHAR(20) | CHECK IN ('educator', 'pedagogist') |
| is_active | BOOLEAN | DEFAULT true |
| token_version | INTEGER | DEFAULT 0, CHECK >= 0; revoca globale dei token |

Vincolo sull'email: `email = lower(btrim(email))`; il backend normalizza prima del salvataggio. Questo rende l'unicità coerente con il login senza distinzione di maiuscole.

Account disattivati anziché eliminati. Nessun cambio ordinario di ruolo per account già usati nello storico. Il ruolo pedagogist consente gestione degli account, non modifica dei dati operativi. Il file SQL iniziale include un pedagogista dimostrativo con password_hash Argon2 compatibile con pwdlib; è stato inserito nel passo 2 insieme agli altri account demo.

Cambio/reset password e disattivazione incrementano token_version nella stessa transazione. Access e refresh token con versione precedente sono rifiutati; la riattivazione non ripristina la validità dei token. Login e refresh si coordinano con queste operazioni bloccando prima users e poi auth_sessions.

## 2. students

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | BIGINT | PK generata |
| first_name | VARCHAR(100) | Non vuoto |
| last_name | VARCHAR(100) | Non vuoto |
| study_track | VARCHAR(150) | Non vuoto |
| school_class | VARCHAR(30) | Non vuoto, ammette valori come 3A |
| educator_id | BIGINT | FK users.id, ON DELETE RESTRICT |
| archived_at | TIMESTAMPTZ | Nullable, DEFAULT NULL |

Sono ammessi omonimi. `archived_at IS NULL` indica un ragazzo attivo. L'educatore di riferimento deve essere attivo e avere ruolo educator quando viene assegnato: controllo applicativo, non garantito dalla sola FK. Un ragazzo ha un solo riferimento alla volta; un educatore può seguire molti ragazzi (1:N). La riassegnazione non cambia l'operatore degli appuntamenti esistenti.

archived_at cambia esclusivamente in risposta a un comando esplicito is_archived dell'educatore. Nessuna procedura automatica archivia ragazzi. La riattivazione azzera archived_at dopo la verifica dell'educatore di riferimento attivo.

## 3. appointments

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | BIGINT | PK generata |
| educator_id | BIGINT | FK users.id, ON DELETE RESTRICT |
| starts_at | TIMESTAMPTZ | Inizio dell'appuntamento, rettificabile secondo stato |
| ends_at | TIMESTAMPTZ | Fine dell'appuntamento, calcolata da inizio e durata |
| status | VARCHAR(20) | DEFAULT 'scheduled'; CHECK IN ('scheduled', 'completed', 'cancelled', 'no_show') |
| cancelled_at | TIMESTAMPTZ | Nullable, DEFAULT NULL |
| updated_by | BIGINT | FK users.id, ON DELETE RESTRICT; autore dell'ultima modifica dell'incontro |
| outcome_updated_by | BIGINT | Nullable, DEFAULT NULL; FK users.id, ON DELETE RESTRICT; autore dell'ultima registrazione/correzione delle presenze |
| outcome_updated_at | TIMESTAMPTZ | Nullable, DEFAULT NULL; istante dell'ultima registrazione/correzione delle presenze |

CHECK `ends_at > starts_at`; CHECK sulla differenza compresa fra INTERVAL '15 minutes' e INTERVAL '480 minutes'; CHECK `mod(extract(epoch FROM (ends_at - starts_at)), 60) = 0` per la durata in minuti interi. Durata derivata, senza colonna duplicata: l'API riceve duration_minutes e calcola ends_at. CHECK `isfinite(starts_at) AND isfinite(ends_at)` per gli istanti finiti. Nessun obbligo di multipli di 15 minuti.

CHECK: cancelled_at è non nullo se e solo se status = cancelled. CHECK: outcome_updated_by e outcome_updated_at sono entrambi non nulli per completed/no_show ed entrambi nulli per scheduled/cancelled. La coerenza con le presenze e la sessione rimane transazionale/applicativa. Include i timestamp comuni e version. updated_by è inizializzato all'autore della creazione; updated_at indica l'ultima modifica effettiva anche delle partecipazioni o delle attività figlie. I campi outcome_* cambiano soltanto quando cambiano l'esito o le presenze, non quando si rettificano orari o si modificano attività.

L'educatore incaricato può essere diverso dal riferimento dei ragazzi. Il backend controlla ruolo e stato attivo alla nuova assegnazione ordinaria; per le rettifiche di completed/no_show è ammesso un educator oggi disattivato. L'autore della richiesta deve essere un educatore attivo. Un appuntamento ha esattamente un educatore, un educatore molti appuntamenti (1:N).

Stati e coerenza applicativa:

- scheduled: programmato, nessuna sessione;
- completed: almeno un presente e una sessione collegata;
- cancelled: disdetto, nessuna sessione o presenza registrata, conserva lo storico e libera l'intervallo;
- no_show: tutti assenti, nessuna sessione.

La chiusura registra tutte le presenze e l'esito nella stessa transazione. Non si annulla un incontro già svolto. Non è prevista una funzione di ripristino degli annullati.

La modifica ordinaria di orario, durata, operatore e partecipanti è riservata a scheduled. La registrazione dell'esito è consentita da ends_at in poi e richiede tutte le presenze. no_show può diventare completed creando la sessione. completed può diventare no_show se tutti risultano assenti e non esistono attività nella sessione: la sessione vuota viene eliminata nello stesso commit dell'esito. Una presenza non può diventare assenza finché rimangono attività di quel ragazzo nell'incontro. Se rimangono altri presenti, la sessione può conservare le loro attività. Il trascorrere del tempo non aggiorna automaticamente lo stato.

### Rettifica di un incontro concluso

Per completed/no_show una distinta operazione applicativa consente di correggere starts_at, durata ed educator_id anche in presenza di attività. Conserva partecipanti, presenze, stato, PK dell'appuntamento, sessione esistente e attività. Non modifica l'educatore di riferimento degli studenti e non sposta un'attività in un'altra sessione. cancelled non ammette rettifiche; i partecipanti conclusi non sono modificabili.

Si blocca l'appuntamento e si verifica la versione attesa, poi si bloccano vecchio e nuovo educatore in ordine di ID e tutti i ragazzi in ordine di ID. Si verifica il ruolo educator anche se l'account è oggi inattivo; sono ammessi partecipanti oggi archiviati già appartenenti all'incontro. Non si pretende di ricostruire lo stato attivo nel passato. Dopo i blocchi si fissa un istante di controllo server: la nuova ends_at deve essere <= tale istante. Si verificano durata e conflitti per tutti i partecipanti, anche assenti, ignorando soltanto l'appuntamento stesso e quelli cancelled.

La scrittura aggiorna insieme intervallo/operatore, version, updated_by e updated_at. Il vincolo GiST continua a proteggere l'educatore; il protocollo dei ragazzi continua a proteggere le loro sovrapposizioni. In caso di rifiuto non cambia alcun dato. Le attività riflettono la data e l'educatore corretti tramite join, senza copiarli nelle righe activities e senza cambiarne l'autore dell'ultima modifica diretta.

### Eliminazione di un inserimento errato

Consentita solo agli educatori quando `status = 'scheduled'` e non esiste una sessione. La condizione dipende dallo stato, non dal fatto che la data sia futura. Gli appuntamenti cancelled, completed e no_show non sono eliminabili tramite questa funzione.

L'operazione blocca la riga dell'appuntamento, verifica nuovamente stato e assenza di sessione, elimina le righe appointment_students e infine l'appuntamento nella stessa transazione. Tutte le operazioni concorrenti sul ciclo di vita dell'appuntamento, inclusa la conclusione, devono bloccare la stessa riga. Le FK RESTRICT rimangono una protezione contro cancellazioni accidentali dello storico; non si introduce CASCADE verso sessioni o attività.

La cancellazione non conserva lo storico dell'inserimento errato. Per una disdetta si usa invece l'annullamento.

## 4. appointment_students

| Campo | Tipo | Vincoli/default |
|---|---|---|
| appointment_id | BIGINT | FK appointments.id, ON DELETE RESTRICT |
| student_id | BIGINT | FK students.id, ON DELETE RESTRICT |
| attendance | VARCHAR(10) | Nullable, DEFAULT NULL; CHECK IN ('present', 'absent') |

PK `(appointment_id, student_id)`. Relazione N:M tra appuntamenti e ragazzi. La PK impedisce doppie partecipazioni. NULL significa presenza non ancora registrata, non assenza.

Il backend garantisce da 1 a 20 partecipanti distinti per appuntamento, inclusa la sostituzione dell'elenco in modifica. La cardinalità non è garantita da un CHECK sulla singola riga ponte: viene controllata nel servizio sotto blocco dell'appuntamento. Le presenze appartengono alla singola partecipazione, consentendo assenze parziali nei gruppi. I ragazzi devono essere attivi quando vengono aggiunti a nuovi appuntamenti. Correzioni storiche e registrazione tardiva dell'esito possono conservare ragazzi oggi archiviati; non aggiungono nuovi partecipanti a incontri conclusi.

## 5. sessions

| Campo | Tipo | Vincoli/default |
|---|---|---|
| appointment_id | BIGINT | PK e FK appointments.id, ON DELETE RESTRICT; non generato autonomamente |

Include i timestamp comuni. La PK condivisa garantisce un massimo di una sessione per appuntamento: relazione 1:0..1. Nessuna duplicazione di educatore, orari o partecipanti; non sono richiesti orari effettivi separati. La registrazione dell'esito da ends_at in poi crea la sessione solo con almeno un presente. Le attività si aggiungono subito dopo oppure successivamente. La sessione non ha titolo o note generali autonome.

Non esiste DELETE pubblico delle sessioni. È consentita la rimozione interna della sola sessione vuota quando la correzione dell'esito rende tutti assenti. Le FK RESTRICT da activities restano la protezione finale: nessuna cascata elimina attività. Eliminare l'ultima attività non rimuove la sessione automaticamente. Se l'esito torna successivamente completed, viene creata di nuovo la riga con la stessa PK dell'appuntamento e nuovi timestamp di creazione. La versione dell'appuntamento non riparte da 1: richieste di una precedente esistenza della sessione restano superate.

sessions.updated_at viene aggiornato alle modifiche effettive di presenze, dati storici dell'incontro o attività mentre la sessione esiste. Non ha un proprio contatore di versione: usa quello dell'appuntamento. L'ultima attribuzione delle presenze è conservata sull'appuntamento anche dopo la rimozione della sessione.

## 6. subjects e 7. activity_types

Le due tabelle hanno la stessa struttura ma cataloghi indipendenti: materie scolastiche e tipologie di attività. Nel BASIC sono precompilate: nessuna modifica a schema o dati iniziali. Le regole di primo utilizzo, blocco e selezione delle sole voci attive restano applicate al CRUD delle attività, anche se la gestione dei cataloghi è esclusa dalla demo. I vincoli documentali restano conservati.

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | BIGINT | PK generata |
| name | VARCHAR(100) | Non vuoto, senza spazi esterni |
| is_active | BOOLEAN | DEFAULT true |
| first_used_at | TIMESTAMPTZ | Nullable, DEFAULT NULL; per subjects primo utilizzo in attività o documento, per activity_types solo in attività |

Timestamp comuni. CHECK `name = btrim(name)` e controllo di non vuoto. Indice UNIQUE su `lower(name)` per ciascuna tabella, anche sulle voci disattivate. Nessuna duplicazione tra Matematica e matematica nello stesso catalogo.

Ogni materia e ogni tipologia possono essere usate in molte attività (due relazioni 1:N). Una materia può anche classificare molti documenti; ciascun documento ha zero o una materia. Gli educatori gestiscono i cataloghi, i pedagogisti li consultano. Solo voci attive sono selezionabili per nuove attribuzioni. La disattivazione conserva i riferimenti: si può correggere un'attività o sostituire/associare un PDF mantenendo la stessa voce inattiva. Una rinomina modifica il nome visualizzato nello storico e nei raggruppamenti dei documenti: un nuovo significato richiede una nuova voce.

Gli educatori possono eliminare definitivamente solo voci mai utilizzate, attive o disattivate. Per subjects la condizione è `first_used_at IS NULL` e assenza di riferimenti sia da activities sia da documents; per activity_types si controllano le sole activities. Una voce già utilizzata resta non eliminabile anche dopo cancellazione o riclassificazione di tutti i record che la usavano; resta disponibile la disattivazione.

Il backend imposta first_used_at soltanto al primo collegamento: a un'attività per entrambi i cataloghi, oppure a un documento per subjects. Lo fa nella stessa transazione dell'inserimento/modifica del record utilizzatore e non lo azzera successivamente. Conta anche un documento senza ragazzi associati. Un upload fallito e annullato non registra un utilizzo persistente. La prima impostazione aggiorna anche versione e updated_at della voce; gli utilizzi successivi non li cambiano. Non è un campo modificabile dal client.

Uso, disattivazione ed eliminazione delle voci devono bloccare le righe di catalogo coinvolte prima di verificarne lo stato. Per operazioni con più voci l'ordine è sempre subjects per ID e poi activity_types per ID, dopo i blocchi dell'appuntamento/documento e delle risorse eventualmente necessari. La cancellazione ricontrolla primo utilizzo e riferimenti dopo il blocco senza bloccare a ritroso appuntamenti/documenti. Le FK ON DELETE RESTRICT da activities e da documents.subject_id sono una protezione aggiuntiva: nessuna cascata elimina attività o documenti.

## 8. activities

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | BIGINT | PK generata |
| session_id | BIGINT | FK sessions.appointment_id, ON DELETE RESTRICT |
| activity_type_id | BIGINT | FK activity_types.id, ON DELETE RESTRICT |
| subject_id | BIGINT | FK subjects.id, ON DELETE RESTRICT |
| description | TEXT | CHECK char_length(description) BETWEEN 1 AND 5000; non vuota dopo trim |
| updated_by | BIGINT | FK users.id, ON DELETE RESTRICT; autore dell'ultima modifica diretta dell'attività |

UNIQUE `(id, session_id)`, necessario come destinazione della FK composta della tabella seguente. Una sessione contiene molte attività (1:N). Materia e tipologia sostituiscono i testi liberi del primo modello; la descrizione resta specifica della sessione. Il backend elimina gli spazi esterni prima di verificare la lunghezza; spazi interni e ritorni a capo contano come caratteri. Nessun orario specifico per attività. Le attività errate possono essere corrette o eliminate.

Include i timestamp comuni e version. updated_by è inizializzato all'autore dell'inserimento e aggiornato con updated_at quando cambiano descrizione, materia, tipologia o ragazzi associati. Una correzione di data/educatore dell'appuntamento non riscrive questi campi: il contesto deriva dall'appuntamento e la sua versione viene esposta separatamente nelle API. Non si impone un massimo di attività per sessione.

## 9. activity_students

| Campo | Tipo | Vincoli/default |
|---|---|---|
| activity_id | BIGINT | Parte della PK |
| session_id | BIGINT | Usato nelle due FK composte |
| student_id | BIGINT | Parte della PK |

PK `(activity_id, student_id)`.

- FK `(activity_id, session_id)` verso activities `(id, session_id)`, ON DELETE CASCADE.
- FK `(session_id, student_id)` verso appointment_students `(appointment_id, student_id)`, ON DELETE RESTRICT.

Relazione N:M tra attività e ragazzi partecipanti. `session_id` serve a garantire nel database che il ragazzo appartenga proprio all'appuntamento dell'attività. Il backend controlla che sia presente e che ogni attività abbia da 1 a 20 ragazzi, sottoinsieme dei presenti. Non è consentito correggere una presenza in assenza lasciando attività attribuite al ragazzo: prima si correggono/eliminano le attività tramite le relative operazioni, poi si invia l'esito con la versione aggiornata dell'appuntamento. Ogni richiesta è atomica e ricontrolla le condizioni, senza lasciare attività prive di ragazzi.

## 10. documents

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | BIGINT | PK generata |
| original_filename | VARCHAR(255) | Non vuoto |
| storage_key | TEXT | UNIQUE, non vuota, riferimento interno al file |
| content_type | VARCHAR(50) | DEFAULT 'application/pdf'; CHECK = 'application/pdf' |
| size_bytes | BIGINT | CHECK > 0 AND <= 10000000 |
| uploaded_by | BIGINT | FK users.id, ON DELETE RESTRICT |
| subject_id | BIGINT | Nullable, DEFAULT NULL; FK subjects.id, ON DELETE RESTRICT, ON UPDATE NO ACTION |

Il database conserva metadati, non i byte del PDF. Lo spazio file sarà privato; storage_key non rappresenta un URL pubblico. Il backend verifica contenuto e dimensione effettivi: il tipo dichiarato non dimostra che il file sia un PDF.

Sostituire il file mantiene ID, subject_id e associazioni ai ragazzi, aggiornando metadati e uploaded_by, che identifica l'educatore della versione corrente del PDF. Nessuno storico delle versioni del file. Il contatore documents.version protegge dalle sovrascritture e comprende anche materia e associazioni. Il servizio coordina database e spazio file in caso di sostituzione o eliminazione: una cancellazione SQL non rimuove da sola il file fisico. La strategia di gestione dei guasti è descritta nella sezione 10 di 02-architettura-tecnica.md.

La materia appartiene al documento, non a document_students: è unica e condivisa per tutti i ragazzi associati. NULL indica «Senza materia», senza record fittizi in subjects. Il raggruppamento è una vista dei documenti del ragazzo per subject_id, non una cartella né un collegamento a sessions. Restano 12 tabelle. Il nome e lo stato della materia sono letti da subjects, senza duplicarli sul documento.

Un cambio effettivo di subject_id, inclusa la rimozione a NULL, aggiorna documents.version e updated_at senza toccare file, uploaded_by o ragazzi associati. La rinomina di una materia cambia il nome visualizzato senza incrementare tutte le versioni dei documenti. Attribuire una materia diversa richiede una voce attiva; mantenere la stessa voce oggi inattiva è consentito, come rimuoverla.

Per riclassificare si blocca il documento, si confronta la versione attesa, poi si bloccano vecchia/nuova materia non nulle per ID. Si verifica la nuova selezione e si imposta l'eventuale first_used_at nella stessa transazione. In creazione, dopo lo staging del PDF, si verificano i ragazzi e si blocca la materia prima di controllarne lo stato; la promozione del file e i metadati seguono il protocollo di storage. La cancellazione di una materia blocca la voce e legge i riferimenti senza acquisire blocchi sui documenti, evitando l'ordine inverso. Rimozione o cambio di classificazione non azzerano mai il primo utilizzo precedente.

## 11. document_students

| Campo | Tipo | Vincoli/default |
|---|---|---|
| document_id | BIGINT | FK documents.id, ON DELETE CASCADE |
| student_id | BIGINT | FK students.id, ON DELETE RESTRICT |

PK `(document_id, student_id)`. Relazione N:M. Ragazzi senza documenti e documenti senza associazioni sono ammessi. Eliminare una singola associazione non elimina il file. Eliminare il documento rimuove le associazioni ma non i ragazzi. Il limite di 100 ragazzi riguarda soltanto il payload del caricamento: non è un vincolo sul numero totale di righe della tabella ponte per documento. Le associazioni successive possono superare 100. Ogni modifica effettiva delle associazioni incrementa documents.version e aggiorna documents.updated_at.

## 12. auth_sessions

Sessioni tecniche di autenticazione, distinte da sessions (incontri pedagogici). Un utente può avere più sessioni di autenticazione (1:N). Questa tabella rende possibili refresh rotante e logout con revoca senza introdurre Redis o servizi esterni.

| Campo | Tipo | Vincoli/default |
|---|---|---|
| id | UUID | PK, generata casualmente dal backend |
| user_id | BIGINT | FK users.id, ON DELETE RESTRICT |
| refresh_generation | INTEGER | DEFAULT 0, CHECK >= 0 |
| expires_at | TIMESTAMPTZ | Scadenza assoluta impostata al login |
| revoked_at | TIMESTAMPTZ | Nullable, DEFAULT NULL |
| created_at | TIMESTAMPTZ | DEFAULT now() |
| updated_at | TIMESTAMPTZ | DEFAULT now(), aggiornato dal backend |

CHECK expires_at > created_at. Nel traguardo essenziale del 30 novembre la sessione scade dopo 60 minuti dal login, senza rinnovo; refresh_generation resta al default 0. Il logout Bearer valorizza revoked_at dopo i controlli e salva prima del 204. Non cambiano schema, modelli o SQL iniziale. Nel futuro flusso refresh, rinviato, la scadenza assoluta sarà a 7 giorni e la rotazione non la sposterà. I token non sono salvati in chiaro nel database; il refresh è un JWT firmato con finalità distinta da quello di accesso. Contiene identificatore della sessione, utente, versione account e generazione. La firma autentica tali dati prima di consultarli o usarli per revocare una sessione.

**Solo progettato per il refresh rinviato:** il refresh verifica firma, algoritmo atteso, issuer/audience, tipo refresh, scadenza, account attivo, token_version e sessione non revocata/scaduta. Blocca users e auth_sessions nell'ordine indicato, ricontrolla e incrementa atomicamente refresh_generation. Emette un nuovo refresh e un access token. Una generazione precedente, presentata con firma e altri dati validi, indica riutilizzo: revoca la sessione tecnica e richiede nuovo login. Una firma non valida non deve provocare revoche basate su claim non affidabili. Il client deve serializzare i refresh, anche tra schede dello stesso browser.

L'access token dura 60 minuti, con scadenza limitata anche da expires_at della sessione. Include sub, sid e token_version; ogni richiesta verifica firma, finalità access, scadenza, corrispondenza tra utente e sessione, stato attivo, versione corrente e sessione non revocata/scaduta. Il logout revoca solo la sessione corrente; cambio password e disattivazione invalidano tutte le sessioni tramite token_version. L'eliminazione successiva di righe tecniche scadute/revocate può essere manutenzione futura; non archivia dati pedagogici.

Indici: user_id per i riferimenti all'account; expires_at per la futura pulizia. Non è prevista un'API CRUD generica per auth_sessions, né una schermata di gestione dispositivi nell'MVP.

## Sovrapposizioni e concorrenza

### Educatore

Vincolo di esclusione GiST su educator_id (uguaglianza) e `tstzrange(starts_at, ends_at, '[)')` (sovrapposizione), con predicato `status <> 'cancelled'`. Richiede l'estensione PostgreSQL btree_gist. Gli estremi [inizio, fine) consentono incontri consecutivi. Completed e no_show conservano l'occupazione storica dell'intervallo; solo cancelled ne è escluso.

### Ragazzi

Gli orari sono nell'appuntamento e i ragazzi nella tabella ponte. Per evitare duplicazione degli orari, il backend esegue controllo e scrittura in una transazione READ COMMITTED, bloccando prima con SELECT FOR UPDATE le righe dei ragazzi coinvolti. Dopo l'acquisizione dei blocchi rilegge i conflitti e salva. In modifica considera sia i partecipanti precedenti sia quelli nuovi e ignora l'appuntamento stesso nel confronto.

Tutti i percorsi che modificano orari, partecipanti o stato devono rispettare il protocollo, comprese cancellazioni e conclusioni. Per appuntamenti esistenti si blocca prima l'appuntamento; le risorse condivise vengono poi bloccate sempre nello stesso ordine (utenti per ID, quindi ragazzi per ID). Il dettaglio implementativo e la gestione dei deadlock saranno verificati nella Fase 4. Non basta bloccare i soli appuntamenti in conflitto: se non esistono ancora, non ci sarebbe alcuna riga da bloccare.

Archiviazione, disattivazione e nuove prenotazioni devono coordinarsi tramite i medesimi blocchi sulle risorse e controlli sullo stato attivo. Archiviazione/disattivazione viene rifiutata se esiste un appuntamento con status = scheduled e ends_at > istante del controllo server, acquisito dopo i blocchi. Include gli incontri in corso; ends_at uguale o precedente non blocca, anche se manca ancora l'esito. La registrazione tardiva resta possibile da parte di un educatore attivo. Una vecchia assegnazione a un educatore disattivato resta leggibile; non gli si assegnano nuovi incontri ordinari. Le sole rettifiche storiche completed/no_show ammettono l'educatore oggi inattivo e i partecipanti oggi archiviati.

Il vincolo sugli educatori opera nel database; la protezione delle sovrapposizioni dei ragazzi richiede che tutte le scritture passino per il protocollo applicativo. SQL manuale che lo aggira non offre la stessa garanzia.

Riferimenti tecnici consultati durante la progettazione: [range ed esclusione](https://www.postgresql.org/docs/15/rangetypes.html), [blocchi espliciti](https://www.postgresql.org/docs/current/explicit-locking.html).

### Versioni delle risorse e aggiornamenti da schermate superate

Il blocco transazionale evita conflitti simultanei, ma non riconosce da solo un elenco letto minuti prima. Per le sette tabelle con version, la scrittura confronta la versione dichiarata dal client con quella corrente dopo il blocco; in caso di differenza restituisce 409 stale_version senza effetti. Le versioni non sono impostabili dal client e non rappresentano una cronologia dei contenuti.

- Una modifica effettiva incrementa la versione una volta per risorsa nella transazione e aggiorna updated_at. Creazione: versione 1. Richiesta semanticamente identica con versione corrente: nessun incremento né modifica degli autori/date per le operazioni che ammettono la ripetizione. Eccezione outcome nel BASIC: solo prima registrazione da scheduled; ogni ripetizione è rifiutata senza effetti. Una versione superata è rifiutata anche se il payload coinciderebbe con i dati correnti.
- appointments.version copre dati dell'incontro, partecipanti, presenze, creazione/rimozione della sessione e inserimento/modifica/eliminazione di attività. Queste operazioni aggiornano anche appointments.updated_by e updated_at. Una sola richiesta incrementa il padre una volta, anche se tocca più partecipazioni.
- Le attività hanno anche una propria version. Le loro scritture controllano la versione del padre; modifica/eliminazione controllano inoltre quella dell'attività. Così una correzione di orario/educatore o la rimozione e ricreazione della sessione invalida una vecchia schermata di inserimento attività.
- documents.version copre file, materia e associazioni, inclusi PATCH della classificazione e PUT/DELETE dei singoli collegamenti. users.version copre modifiche del profilo, stato e password (anche cambio personale); login/refresh/logout non la incrementano. token_version mantiene separatamente la revoca dell'autenticazione.
- I cataloghi incrementano la versione anche quando first_used_at viene impostato per la prima volta. L'uso successivo di una voce già utilizzata non la modifica. La modifica del nome di una risorsa collegata non incrementa in cascata tutte le versioni delle risorse che la mostrano: queste sono versioni delle scritture, non hash dell'intera risposta annidata.

La lettura dei dati modificabili e della relativa versione deve essere coerente. Controlli, modifica, aggiornamento delle versioni e attribuzione dell'autore hanno un unico commit. Nessun successo viene comunicato prima del commit.

## Cancellazioni e storico

| Oggetto | Operazione ordinaria | Effetto sulle relazioni |
|---|---|---|
| Utente | Disattivazione | Storico preservato, FK RESTRICT |
| Sessione di autenticazione | Revoca al logout; invalidazione per versione account | Nessun effetto su incontri, ragazzi o attività |
| Ragazzo | Archiviazione | Storico preservato, FK RESTRICT |
| Appuntamento disdetto | Annullamento | Partecipanti conservati, orario liberato |
| Appuntamento inserito per errore | Eliminazione solo scheduled e senza sessione | Partecipazioni eliminate esplicitamente nella stessa transazione, poi appuntamento |
| Sessione | Rimozione interna solo per correzione a tutti assenti e senza attività | Appuntamento e partecipazioni conservati; FK RESTRICT da activities |
| Attività errata | Eliminazione | CASCADE solo su activity_students |
| Materia mai utilizzata | Eliminazione definitiva consentita agli educatori | first_used_at NULL e nessun riferimento da attività o documenti; FK RESTRICT |
| Tipologia mai utilizzata | Eliminazione definitiva consentita agli educatori | first_used_at NULL e nessuna attività referenziante; FK RESTRICT |
| Materia/tipologia già utilizzata | Disattivazione | Primo utilizzo e riferimenti storici preservati, FK RESTRICT |
| Documento | Eliminazione | CASCADE solo su document_students; rimozione file coordinata dal servizio |
| Associazione documento-ragazzo | Eliminazione della riga ponte | Documento e ragazzo conservati |

Non si usa un soft delete generalizzato. Archiviazione, disattivazione, annullamento e cancellazione hanno significati distinti. Nessuna cascata può cancellare ragazzi o attività a partire da un documento, un utente o un appuntamento.

La tracciabilità approvata conserva soltanto l'ultima modifica, non revisioni precedenti né motivi obbligatori. appointments.updated_by/updated_at documentano anche l'ultima operazione sulle attività, inclusa un'eliminazione; non conservano il contenuto di un'attività eliminata. outcome_updated_by/outcome_updated_at restano dopo la rimozione della sessione. Autori ricavati esclusivamente dall'identità autenticata, con riferimenti agli account conservati anche dopo disattivazione.

## Indici

Oltre agli indici impliciti di PK, UNIQUE ed esclusione:

| Tabella | Colonne/espressione | Scopo |
|---|---|---|
| students | last_name, first_name | Elenco alfabetico |
| students | educator_id | Ragazzi dell'educatore |
| appointments | starts_at | Calendario |
| appointments | educator_id, starts_at | Agenda dell'educatore |
| appointment_students | student_id, appointment_id | Appuntamenti del ragazzo |
| activities | session_id | Attività della sessione |
| activities | subject_id | Collegamenti alla materia |
| activities | activity_type_id | Collegamenti alla tipologia |
| activity_students | session_id, student_id | FK verso partecipazioni |
| activity_students | student_id, activity_id | Storico del ragazzo |
| document_students | student_id, document_id | Documenti del ragazzo |
| documents | uploaded_by | Riferimenti all'autore |
| documents | subject_id | FK, filtri per materia e controllo riferimenti del catalogo |
| subjects | lower(name), UNIQUE | Nome univoco senza distinzione maiuscole |
| activity_types | lower(name), UNIQUE | Nome univoco senza distinzione maiuscole |

Nessuna duplicazione degli indici già forniti dalle chiavi. Ulteriori indici richiedono query concrete e misurazioni.

## Confine tra database e logica applicativa

Il database garantisce tipi, obbligatorietà, unicità, riferimenti, intervalli finiti e durata 15–480 minuti interi, descrizione fino a 5.000 caratteri, valori degli stati, coerenza locale dei campi di attribuzione dell'esito, versioni positive, massimo una sessione per appuntamento, appartenenza dei ragazzi all'appuntamento dell'attività e conflitti dell'educatore.

Il backend garantisce autorizzazioni, ruolo e stato degli utenti assegnati con l'eccezione storica approvata, transizioni degli appuntamenti, corrispondenza tra esito e sessione, rimozione della sola sessione vuota per tutti assenti, presenze complete, 1–20 partecipanti per appuntamento e sottoinsieme presente non vuoto per attività, selezione di voci attive, conflitti dei ragazzi mediante transazioni, rettifiche concluse con fine già trascorsa, condizioni dell'eliminazione degli appuntamenti, archiviazione/disattivazione e validazione dei PDF. Controlla anche i 100 ragazzi nel payload di upload, la versione attesa e l'aggiornamento di autori/date/versioni. Le modifiche concorrenti alle presenze e alle attività dello stesso incontro devono essere serializzate bloccando l'appuntamento.

## File SQL iniziale e stato di implementazione

Per scelta esplicita del proprietario non si usano migrazioni o Alembic. Si useranno PostgreSQL 16 già installato (16.15 verificato in WSL) e SQLAlchemy 2.0 sincrono. La baseline 16 è stata approvata il 27 novembre 2026; il modello resta invariato. Il passo 2 autorizzato ha prodotto ed eseguito sql/init.sql per creare tabelle, vincoli, indici e dati fittizi modificabili. Il modello mantiene le 12 tabelle e i vincoli già definiti; nessuna modifica ai contratti funzionali.

Dipendenze dello schema SQL, non piano di realizzazione: users e cataloghi; auth_sessions dopo users; students e appointments; appointment_students e sessions; activities; activity_students; documents e document_students dopo le rispettive tabelle referenziate. L'estensione PostgreSQL btree_gist deve essere disponibile prima di creare il vincolo di esclusione. Schema e INSERT dimostrativi saranno in sezioni distinte dello stesso file SQL. Eventuali ID espliciti richiedono riallineamento delle sequenze; i dati demo non condizionano gli ID usati dall'applicazione.

L'inizializzazione si eseguirà esplicitamente su un database vuoto del progetto. Non conterrà reset distruttivi automatici e non sarà lanciata all'avvio dell'API. Modificare il file SQL non aggiorna il database già inizializzato: eventuali adeguamenti manuali saranno espliciti. Modelli ORM, SQL e documentazione devono rimanere coerenti. Nessun create_all alternativo, nessun database dedicato ai test automatici.

Il piano approvato il 25 novembre 2026 nella sezione 13 di 02-architettura-tecnica.md colloca il file SQL completo e i dati demo al passo 2, seguito dai modelli ORM al passo 3, prima delle API di dominio. Questo consente ai primi moduli di applicare già i controlli che interrogano appuntamenti e attività. Anche il metodo di lavoro è approvato. Le successive autorizzazioni esplicite hanno consentito scrittura/esecuzione del SQL al passo 2 e collegamento/modelli ORM al passo 3, entrambi completati.

La Fase 3 è documentata in 04-api.md con distinzione P0/P1. DATABASE_URL sarà letto tramite os.environ nella configurazione centralizzata; non si usa pydantic-settings. Il file SQL include l'inizializzazione dimostrativa senza cartella scripts. Queste scelte non cambiano le 12 tabelle. Il rinvio di un filtro non elimina la relazione o il vincolo sottostante. Ogni variazione approvata aggiorna questo documento e, se funzionale, anche 01-funzionalita.md.

## Dettagli implementati nel passo 2

sql/init.sql usa nomi stabili pk_/fk_/ck_/uq_/ix_ e ex_appointments_educator_time. Le identity sono GENERATED ALWAYS; gli INSERT recuperano gli ID con RETURNING dentro un blocco DO separato e facoltativo. Il file comprende una sola transazione e rifiuta database di sistema o relazioni utente già presenti. Nessun reset o aggiornamento implicito.

I demo comprendono tutti gli stati degli appuntamenti, una sessione vuota, attività condivise/individuali, risorse inattive e un ragazzo archiviato. Le date sono relative all'inizializzazione in Europe/Rome; nessun job le aggiorna. Documents, document_students e auth_sessions restano vuote. Hash Argon2 e credenziali pubbliche demo sono descritti nel README. I controlli applicativi non sono sostituiti da trigger: le invarianti dei demo sono state verificate tramite query, mentre servizi e concorrenza applicativa arriveranno nei rispettivi passi.

Setup del passo 2: database be_arkemis di proprietà amministrativa di stefa; ruolo distinto be_arkemis_app con LOGIN, inizialmente creato senza password, non superuser, senza CREATEDB/CREATEROLE. Ha CONNECT, USAGE dello schema, SELECT/INSERT/UPDATE/DELETE sulle tabelle e USAGE/SELECT sulle sequenze, senza CREATE o proprietà degli oggetti. Il README descrive creazione e concessioni separatamente dal SQL dello schema e il comando interattivo per impostare localmente la password prima del passo 3. Nessuna credenziale PostgreSQL è salvata nel repository; nessun cambiamento a configurazione del server o ad altri database.

Aggiornamento del 27 novembre 2026: il proprietario ha impostato la password locale di be_arkemis_app e confermato una connessione TCP tramite SQLAlchemy/psycopg, con current_user=be_arkemis_app e 4 utenti letti. Il valore non è stato condiviso con l'assistente. Le prove dell'assistente hanno usato SET LOCAL ROLE sulla connessione amministrativa locale; non equivalgono a una sua prova diretta della password.

## Mapping implementato nel passo 3

Le 12 classi in app/models mappano le 84 colonne, i vincoli e gli indici dello schema esistente; le tabelle ponte sono nei rispettivi moduli. StudySession rappresenta sessions, distinta dalla Session SQLAlchemy. La FK composta di ActivityStudent viene gestita tramite activity per la scrittura di session_id e participation di sola lettura per il riferimento al partecipante. Le cancellazioni in cascata ORM riguardano soltanto i collegamenti eliminabili insieme ad attività/documenti; lo storico resta protetto da RESTRICT. Versioni, autori, primo utilizzo e regole di dominio non sono automatismi del mapping: verranno gestiti nei servizi. Dettagli di connessione/transazioni nella sezione 6–7 dell'architettura; verifiche e limiti nello stato lavori. sql/init.sql e i contratti del database sono invariati.
