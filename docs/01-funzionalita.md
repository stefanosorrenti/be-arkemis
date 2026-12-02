# Specifiche funzionali dello studio pedagogico

## MVP FLUSSO BASIC — aggiornato il 2 dicembre 2026

Obiettivo della demo: ragazzo → appuntamento con ragazzi associati → prima registrazione esito/presenze e sessione automatica → inserimento, consultazione ed eliminazione delle attività svolte → consultazione delle attività con i ragazzi associati; storico filtrato del ragazzo rinviato.

Inclusi: gestione ragazzi già completata; agenda con creazione, elenco, dettaglio e annullamento; prima registrazione delle presenze con esito completed/no_show e creazione automatica della sessione se esiste almeno un presente; creazione, elenco completo paginato senza filtri ed eliminazione delle attività svolte. I filtri student_id e session_id e lo storico filtrato del ragazzo sono rinviati. L'annullamento resta distinto dall'archiviazione del ragazzo. Nessun CRUD autonomo delle sessioni. Ulteriore semplificazione approvata: outcome accetta solo la prima registrazione da scheduled; anche le ripetizioni identiche sono rifiutate. Si controlla prima la versione: se superata, 409 stale_version; con versione corrente e stato diverso da scheduled, 409 invalid_appointment_state. Ogni registrazione riuscita restituisce 201, senza risposta alternativa 200. La ripetizione dell'annullamento resta consentita con versione corrente. Per correggere una prenotazione scheduled si può annullarla e ricrearla; per correggere un'attività si può eliminarla e reinserirla.

Materie e tipologie di attività sono cataloghi precompilati nel database, da consultare e selezionare. Le loro scritture sono escluse dalla demo: le POST e la PATCH materie già implementate restano disponibili, senza rimozione o disabilitazione; non si completa la gestione dei cataloghi. Le prove Postman della PATCH materie restano non confermate e non bloccano questo MVP. ActivityType è una voce di catalogo; Activity è un'attività svolta, per cui restano incluse creazione, lettura ed eliminazione, mentre la modifica è rinviata.

Rinviati: modifica degli appuntamenti scheduled, correzioni delle presenze già registrate (incluse transizioni completed/no_show e rimozione della sessione vuota tramite outcome), modifica delle attività, completamento delle scritture dei cataloghi, DELETE appuntamenti e rettifica storica di data/orario/educatore, PDF, ampliamenti account/auth e funzionalità P1. Restano disponibili elenco/creazione educatori e account demo. La progettazione delle funzioni rinviate è conservata, ma non costituisce un obbligo della demo.

Restano obbligatori permessi, revoca auth, versioni, transazioni, limiti, conflitti di orario, coerenza dei partecipanti/presenti, tracciabilità e primo utilizzo dei cataloghi. Si conservano tabelle, modelli, dati, dipendenze e codice esistenti; nessun reset del database o riesecuzione di init.sql. Usare dati fittizi senza legare il codice a ID o nomi demo.

La riduzione approvata il 2 dicembre prevale sui perimetri precedenti e sulle etichette P0 delle funzioni ora rinviate. Activity è un'attività svolta: nel BASIC si implementano creazione, lettura ed eliminazione, non il CRUD completo. Priorità: dettaglio e annullamento appuntamenti → prima registrazione presenze/sessione → attività → verifica integrata. Metodo invariato: codice semplice, proposta e approvazione file per file, piccoli passi con spiegazione.

Stato: requisiti validati con successiva riduzione del passo 4 approvata il 30 novembre 2026: primo traguardo di autenticazione essenziale; refresh, cambio password personale e formato uniforme degli errori rinviati. Il perimetro corrente dei domini è quello del MVP FLUSSO BASIC sopra definito.

## Scopo e riferimento operativo

Il progetto realizza il backend REST di un gestionale per un solo studio pedagogico: anagrafiche dei ragazzi, appuntamenti, registro delle attività e materiali didattici. Le schermate React non rientrano nel lavoro attuale.

Questo documento consolida CANVAS.md e le decisioni successive approvate dal proprietario. CANVAS.md rimane il documento iniziale; questa specifica prevale sulle sue indicazioni superate. Prima di implementare una funzionalità occorre consultare la documentazione pertinente e aggiornarla quando cambiano le decisioni.

Database, API e architettura sono documentati nei file 03, 04 e 02. Piano e aggiornamenti funzionali descritti sono approvati; il 27 novembre 2026 sono stati autorizzati e completati i passi 1 (ambiente e base FastAPI) e 2 (SQL iniziale e dati fittizi). Lo stato effettivo è in [05-stato-lavori.md](05-stato-lavori.md).

## Utenti e permessi

Ogni operatore dispone di un account personale. Non sono previsti account per ragazzi o genitori.

| Operazione | Educatore | Pedagogista |
|---|---|---|
| Consultare tutti i ragazzi e i dati operativi | Sì | Sì |
| Inserire e modificare anagrafiche, appuntamenti e attività | Sì | No |
| Correggere presenze e data/orario/durata/educatore di incontri conclusi, con i vincoli sotto descritti | Sì | No |
| Archiviare ragazzi, annullare appuntamenti, eliminare attività errate | Sì | No |
| Eliminare appuntamenti inseriti per errore, se programmati e senza sessione | Sì | No |
| Creare, rinominare e disattivare materie e tipologie di attività | Sì | No |
| Eliminare definitivamente materie e tipologie mai utilizzate | Sì | No |
| Consultare e scaricare documenti | Sì | Sì |
| Caricare, sostituire, classificare per materia, associare ed eliminare documenti | Sì | No |
| Gestire gli account degli educatori | No | Sì |

Ogni educatore può modificare i dati di tutti i ragazzi e gestire i file caricati dagli altri educatori. L'assegnazione di un ragazzo descrive chi lo segue e non limita i permessi di modifica.

Il pedagogista amministra gli account e supervisiona i contenuti senza modificare i dati operativi. Gli account degli educatori che lasciano lo studio vengono disattivati conservando i riferimenti storici.

### Autenticazione

Decisione del 30 novembre 2026: realizzare prima un traguardo essenziale con login email/password, access JWT valido al massimo 60 minuti, consultazione del proprio profilo e logout con revoca nel database. Dopo la scadenza occorre rifare il login; nessun rinnovo automatico. Questo traguardo ridotto non equivale al completamento di tutto il perimetro originario del passo 4.

Restano necessari controllo dell'utente attivo, ruolo, token_version, appartenenza e validità della sessione tecnica auth_sessions, distinta dalle sessioni pedagogiche. Il logout usa il token Bearer e revoca solo la sessione corrente. Una lettura del profilo già autorizzata può completarsi durante il logout; le richieste successive con quella sessione sono rifiutate. Non si introducono cookie di autenticazione nel traguardo essenziale.

Sono rinviati refresh JWT rotante, cookie HttpOnly e relativi controlli Origin/Referer; il progetto futuro conserva la scadenza assoluta di 7 giorni senza prolungamento. È rinviato anche il cambio password personale, da riprendere prima dell'uso reale con gli operatori. Gli errori usano inizialmente il formato standard FastAPI; resta obbligatorio non esporre password, token o dati interni.

Cambio/reset password e disattivazione, quando implementati nei rispettivi passi, invalideranno i token precedenti tramite token_version. La riattivazione non ripristina vecchi token. La gestione degli account degli educatori resta al pedagogista nel passo 5. Il rinvio del cambio personale non autorizza a usare account demo in un'installazione reale.

## Ragazzi e assegnazioni

L'anagrafica comprende nome, cognome, indirizzo di studi e classe. Non sono previsti data di nascita, contatti dei tutori o nome della scuola come campo distinto. Si conservano solo i dati scolastici attuali. Nome e cognome non identificano univocamente un ragazzo: possono esistere omonimi.

Tutti e quattro i campi anagrafici sono obbligatori e non vuoti.

Ogni ragazzo ha un solo educatore di riferimento alla volta; un educatore può seguire più ragazzi. È possibile riassegnare un ragazzo senza alterare gli appuntamenti passati. Un appuntamento può essere condotto da un sostituto.

Un ragazzo che non frequenta più viene archiviato, conservandone lo storico e distinguendolo dai ragazzi attivi. Archiviazione ed eliminazione definitiva sono operazioni diverse.

Archiviazione e ritorno allo stato attivo avvengono esclusivamente su richiesta esplicita di un educatore, tramite is_archived true/false. Alla creazione il ragazzo è attivo. Nessuna assenza, scadenza, inattività o processo automatico può archiviarlo. Il timestamp archived_at è calcolato dal server solo dopo tale comando. Per riattivare il ragazzo serve un educatore di riferimento attivo, eventualmente riassegnato nella stessa richiesta.

## Appuntamenti

Decisione approvata il 1 dicembre 2026: nel BASIC l'elenco appuntamenti ha soltanto paginazione, senza filtri per ragazzo, intervallo temporale, educatore o stato. Include anche gli annullati, ordinati per inizio e ID crescenti. I filtri sono rinviati; lo storico del ragazzo tramite attività svolte rimane incluso.

Un appuntamento rappresenta un incontro programmato con data, orario di inizio, durata, un solo educatore incaricato e da 1 a 20 ragazzi distinti. La durata è un numero intero di minuti compreso fra 15 e 480 inclusi, senza obbligo di multipli di 15 o di un'ora: sono validi anche 17, 35 e 50 minuti.

Non sono ammesse sovrapposizioni tra appuntamenti per lo stesso educatore o per uno qualsiasi dei ragazzi coinvolti. Sono ammessi appuntamenti consecutivi: fine alle 16:00 e inizio del successivo alle 16:00. Incontri contemporanei con educatori e ragazzi distinti sono consentiti.

Un incontro di gruppo è un unico appuntamento con più partecipanti, non una sovrapposizione di appuntamenti dell'educatore. Non sono previsti stanze, capienza giornaliera o ricorrenze.

Gli appuntamenti annullati vengono conservati nello storico: non rappresentano lavoro svolto e non impegnano l'agenda.

L'annullamento è l'operazione ordinaria per le disdette. L'eliminazione definitiva è disponibile agli educatori per correggere un inserimento errato, esclusivamente se l'appuntamento è ancora nello stato `scheduled` e non ha una sessione collegata. La cancellazione rimuove anche le sue partecipazioni e non conserva lo storico dell'inserimento errato. Non è consentita per appuntamenti `cancelled`, `completed` o `no_show`; non è una forma alternativa di gestione delle disdette. Non è prevista una funzione di ripristino di appuntamenti annullati.

Gli stati sono `scheduled` (programmato), `completed` (svolto), `cancelled` (annullato) e `no_show` (tutti assenti). La condizione per eliminare riguarda lo stato, non il fatto che la data sia futura.

La modifica ordinaria di orario, durata, educatore e partecipanti è consentita nello stato scheduled. Per completed e no_show esiste la correzione esplicita dei dati storici descritta sotto; i partecipanti non sono modificabili dopo la conclusione. Il semplice trascorrere del tempo non modifica lo stato: l'esito o l'annullamento vengono registrati esplicitamente dall'educatore.

Prima di archiviare un ragazzo o disattivare un educatore occorre risolvere gli appuntamenti scheduled futuri o in corso, annullandoli, riassegnandoli o modificandone i partecipanti senza lasciare appuntamenti vuoti. Il criterio preciso è status = scheduled e ends_at > istante del controllo, preso dal server dopo i blocchi necessari. Anche un incontro già iniziato impedisce l'operazione. A ends_at uguale o precedente a tale istante non la impedisce; gli esiti passati ancora da registrare possono essere completati successivamente da un educatore attivo. Le operazioni vanno coordinate con le nuove prenotazioni per evitare conflitti simultanei.

### Correzione di data, orario o educatore di incontri conclusi — rinviata oltre il BASIC

Un educatore attivo può rettificare esplicitamente starts_at (data e ora), durata ed educatore di un appuntamento completed o no_show. La correzione è distinta dalla riprogrammazione ordinaria; non richiede che la sessione sia vuota e non elimina le attività. Partecipanti, presenze, stato, identità dell'appuntamento e della sessione esistente rimangono invariati. Gli appuntamenti cancelled non ammettono questa operazione.

La nuova durata deve restare fra 15 e 480 minuti e la nuova fine deve essere già trascorsa o coincidere con l'istante del controllo. Tutte le sovrapposizioni vengono ricontrollate per il nuovo educatore e per tutti i partecipanti, anche quelli assenti, considerando ogni altro appuntamento non annullato. Non si sposta nel futuro un incontro concluso: un nuovo incontro futuro richiede un nuovo appuntamento.

Per correggere lo storico si può selezionare un account con ruolo educator oggi disattivato e conservare ragazzi oggi archiviati. Questa eccezione non autorizza creazione o nuova assegnazione ordinaria a risorse inattive. Non si ricostruisce lo stato dell'account alla data dell'incontro, perché non esiste uno storico dei periodi di attivazione. L'autore della correzione deve invece essere autenticato e attivo. Cambiare l'educatore dell'incontro non cambia il riferimento anagrafico dei ragazzi.

Esempi: correggere 15:00–16:00 in 16:00–17:00 dopo le 17:00; attribuire a Luca un incontro condotto da lui al posto di Anna anche se oggi Luca ha lasciato lo studio. Le attività rimangono nella stessa sessione e nello storico riflettono la data e l'educatore corretti. Una sovrapposizione rifiuta l'intera modifica.

Interpretazione di perimetro dichiarata in analisi: il gruppo coincide con i partecipanti all'appuntamento; non si introduce una gestione autonoma di gruppi permanenti.

## Sessioni, presenze e attività

- Appuntamento: ciò che è programmato.
- Sessione: l'incontro effettivamente svolto.
- Attività: il lavoro svolto da uno o più partecipanti durante la sessione.

Questa distinzione evita di confondere incontri pianificati o annullati con lavoro effettivamente svolto. Non si registrano attività senza aver prima inserito l'appuntamento e senza collegarle alla relativa sessione.

La presenza o assenza si registra per ciascun partecipante: in un gruppo alcuni ragazzi possono essere presenti e altri assenti. L'annullamento riguarda invece l'intero appuntamento.

Una presenza non ancora registrata non equivale a un'assenza. Alla conclusione tutte le presenze sono registrate: se almeno un ragazzo è presente si crea una sessione e l'appuntamento diventa `completed`; se tutti sono assenti diventa `no_show`, senza sessione. Gli appuntamenti annullati non hanno presenze registrate. Una sessione può inizialmente non avere attività, che saranno aggiunte successivamente. Le attività possono essere attribuite solo a partecipanti presenti.

La conclusione è registrabile dalla fine dell'appuntamento in poi. Tutte le presenze sono inviate insieme. Ripetere lo stesso esito con una versione corrente non duplica la sessione. Si possono correggere le presenze di un no_show creando una sessione se almeno un ragazzo risulta presente. Per rendere assente un ragazzo, quel ragazzo non deve avere attività associate nell'incontro: non occorre che tutta la sessione sia vuota se rimangono altri presenti. Prima si correggono le attribuzioni delle attività o si eliminano quelle errate, senza lasciare un'attività senza ragazzi.

Se la correzione rende tutti assenti, la sessione deve essere priva di attività: il programma la rimuove e imposta no_show nella stessa operazione, conservando appuntamento e partecipazioni. Non vengono eliminate attività automaticamente. Eliminare l'ultima attività, da solo, non rimuove la sessione e non cambia le presenze. Una successiva correzione a presente ricrea la sessione sullo stesso appuntamento. Non esiste un comando autonomo di eliminazione della sessione. L'annullamento resta non reversibile.

Ogni sessione può comprendere più attività. Ogni attività riguarda uno o più partecipanti presenti della sessione e comprende tipologia, materia scolastica e descrizione libera non vuota, fino a 5.000 caratteri dopo la rimozione degli spazi esterni (spazi interni inclusi). Non si richiede un orario specifico per l'attività: il collegamento alla sessione identifica l'incontro in cui si è svolta. Il numero di ragazzi dell'attività è limitato dai presenti dell'appuntamento, quindi al massimo 20. Non si fissa un massimo complessivo di attività per sessione.

La sessione si crea automaticamente registrando l'esito, non con un comando manuale. Le attività si inseriscono subito dopo oppure in un secondo momento, anche il giorno successivo. Si possono correggere materia, tipologia, descrizione e attribuzioni di un'attività esistente; non si sposta un'attività in una sessione diversa. La sessione non ha una scheda autonoma con titolo o note generali.

### Modifiche condivise e tracciabilità minima

Quando due operatori leggono gli stessi dati, il secondo non può sovrascrivere senza avviso le modifiche già salvate dal primo. Le risorse modificabili condivise espongono una versione: una scrittura basata su una versione superata viene rifiutata senza effetti e il client invita a ricaricare e riesaminare le modifiche. Non effettua un nuovo invio automatico con la versione aggiornata. La protezione comprende appuntamenti, presenze, attività, anagrafiche, cataloghi, documenti e gestione degli account; il contratto preciso è in 04-api.md.

Appuntamenti e attività conservano autore e data dell'ultima modifica; le presenze conservano anche autore e data dell'ultima registrazione/correzione dell'esito, separati da eventuali modifiche successive a orari o attività. L'educatore che ha condotto l'incontro e l'utente che ne modifica i dati sono informazioni distinte. Questi dati sono assegnati dal server. Anche le modifiche alle associazioni contano come modifiche effettive.

È approvata soltanto la tracciabilità dell'ultima modifica: non una cronologia completa, un registro dei valori precedenti o un motivo obbligatorio di rettifica. Eliminare un'attività rimuove il record; sull'appuntamento rimangono autore e data dell'ultima operazione, ma non il contenuto eliminato. La rimozione della sessione vuota non perde l'ultima correzione delle presenze, conservata sull'appuntamento.

Il registro permette di consultare lo storico delle attività di ciascun ragazzo. Le attività inserite per errore possono essere corrette o eliminate. Il registro funziona senza scheda valutativa, rinviata a un'eventuale estensione.

## Cataloghi di materie e tipologie

Nel BASIC entrambi i cataloghi sono precompilati e selezionabili; la loro gestione descritta sotto resta progetto futuro o codice già disponibile fuori demo. Il primo utilizzo continua a essere registrato dalle operazioni sulle attività.

Materie scolastiche e tipologie di attività sono due cataloghi condivisi. Le materie classificano sia attività sia documenti; le tipologie riguardano soltanto le attività. L'educatore seleziona una voce esistente oppure ne crea una nuova, disponibile anche nelle sessioni successive e agli altri educatori. La descrizione dell'attività resta un testo libero specifico dell'incontro. Si riutilizzano le voci di catalogo, non le attività svolte in precedenza.

Gli educatori possono creare, rinominare e disattivare le voci; i pedagogisti possono solo consultarle. I nomi non possono essere vuoti o duplicati senza distinzione tra maiuscole e minuscole. La disattivazione impedisce nuove selezioni, ma conserva i collegamenti storici. Una rinomina si riflette anche nelle attività precedenti: se cambia il significato occorre creare una nuova voce.

Gli educatori possono eliminare definitivamente una materia soltanto se non è mai stata utilizzata né in un'attività né in un documento; per le tipologie conta soltanto l'utilizzo nelle attività. La regola vale anche per voci disattivate. Una voce già utilizzata può essere disattivata, ma non eliminata. Eliminare o riclassificare tutte le attività e tutti i documenti che la usavano non la rende nuovamente eliminabile: il primo utilizzo rimane registrato. Anche classificare un documento senza ragazzi associati costituisce utilizzo della materia. La cancellazione di una voce non deve mai cancellare attività, sessioni o documenti.

Le voci possono essere riattivate esplicitamente dagli educatori. Disattivazione e riattivazione non sono automatiche.

## Documenti e mappe — fuori MVP, progetto futuro

Mappe concettuali e appunti sono file caricati, trattati come documenti generici. Non sono previsti editor di mappe, note testuali separate, diagnosi o valutazioni specialistiche.

Sono ammessi solo PDF, massimo 10 MB per file, pari a 10.000.000 byte. Sono previsti caricamento, consultazione, download, sostituzione e cancellazione secondo i permessi descritti sopra. I file sono accessibili solo agli utenti autenticati autorizzati.

Un documento può essere associato a più ragazzi. Nel singolo caricamento si possono indicare da 0 a 100 ragazzi distinti. È un limite del payload, non del totale delle associazioni del documento: altri ragazzi possono essere associati successivamente. I documenti sono facoltativi: un ragazzo può non averne nessuno. Non si fissa un massimo complessivo di documenti per ragazzo.

Un documento può anche rimanere senza ragazzi associati fino alla sua eliminazione esplicita. La sostituzione del PDF conserva l'identità del documento, la materia e tutte le associazioni ai ragazzi; non è previsto uno storico delle versioni del file.

### Raggruppamento per materia

Decisione approvata il 26 novembre 2026: ogni documento può avere una sola materia facoltativa, scelta dal catalogo condiviso delle materie. La materia appartiene al documento e vale per tutti i ragazzi associati. Non appartiene al collegamento documento-ragazzo e non collega il PDF a una sessione o attività.

Nella raccolta del ragazzo i documenti vengono mostrati per materia (Matematica, Italiano, Inglese, ecc.); quelli non classificati compaiono in «Senza materia». Le sezioni derivano dai documenti presenti, senza creare cartelle, sottocartelle o percorsi sul filesystem. «Senza materia» significa assenza di classificazione, non una voce da creare nel catalogo.

Esempio: Anna carica Frazioni.pdf, seleziona Matematica e lo associa a Marco e Giulia. Entrambi lo vedono sotto Matematica, ma il PDF è uno solo. Se Anna corregge la materia in Italiano, lo spostamento di raggruppamento vale per entrambi. L'educatore può anche rimuovere la materia, riportando il documento in «Senza materia», senza perdere PDF o associazioni.

La classificazione si imposta al caricamento oppure si modifica separatamente senza ricaricare il PDF, con la protezione dalle versioni superate. Il cambio di materia non modifica l'autore del caricamento della versione corrente del file. Sostituire il PDF o aggiungere/rimuovere un ragazzo conserva la materia.

Solo materie attive possono essere attribuite ex novo. Una materia disattivata rimane sui documenti esistenti: questi sono ancora consultabili, scaricabili, sostituibili e associabili ad altri ragazzi senza doverla cambiare. Si può sempre rimuovere la classificazione; per sceglierne una diversa occorre una materia attiva. Rinominare una materia aggiorna il nome del raggruppamento per tutti i documenti collegati, anche già caricati; un nuovo significato richiede una nuova voce.

- Rimuovere l'associazione a un ragazzo lascia disponibili le altre associazioni.
- Eliminare definitivamente il documento lo rende indisponibile per tutti i ragazzi associati.
- Eliminare anche l'ultimo documento non elimina né invalida anagrafiche, appuntamenti, sessioni o attività.

Tutti gli educatori possono modificare ed eliminare i file condivisi, coerentemente con la gestione condivisa dei dati dei ragazzi.

## Flusso della demo BASIC

1. Accedere come educatore con un account demo; registrare un ragazzo e assegnargli l'educatore di riferimento.
2. Creare un appuntamento individuale o di gruppo scegliendo ragazzi, educatore, data e durata. Appuntamento e partecipazioni vengono salvati insieme, con controllo dei conflitti.
3. Consultare elenco e dettaglio dell'appuntamento; mostrare l'annullamento su un appuntamento separato, conservandolo nello storico. La modifica è rinviata.
4. Per un incontro già terminato, registrare tutte le presenze: almeno un presente crea la sessione e completed; tutti assenti produce no_show senza sessione. Nessuna sessione manuale o chiusura automatica.
5. Aggiungere attività ai presenti, selezionando materia e tipologia precompilate e inserendo una descrizione. Eliminare un'attività di prova; per correggerla si può reinserirla.
6. Le presenze già registrate restano invariate: correzioni dell'esito e rimozione della sessione sono rinviate. Eliminare l'ultima attività conserva sessione ed esito.
7. Consultare le attività per sessione e lo storico del ragazzo, anche come pedagogista in sola lettura. Mostrare rifiuto delle versioni superate e dei permessi insufficienti.
8. Mostrare archiviazione/riattivazione del ragazzo già implementate, rispettando il blocco se esistono appuntamenti scheduled futuri o in corso.

### Esempi di correzione delle presenze — rinviati oltre il BASIC

| Situazione | Operazione consentita e risultato |
|---|---|
| Marco unico presente per errore, sessione senza attività | Marco diventa assente; sessione rimossa, appuntamento no_show |
| Marco e Giulia presenti, attività soltanto di Giulia | Marco può diventare assente; sessione e attività di Giulia restano |
| Marco presente con attività attribuite | Prima correggere/eliminare le sue attribuzioni; la sola modifica di presenza viene rifiutata |
| Tutti assenti, poi si scopre che Marco era presente | Esito completed e sessione creata; attività inseribili subito o dopo |

### Limiti approvati

| Dato | Limite |
|---|---|
| Durata appuntamento | 15–480 minuti interi inclusi |
| Partecipanti appuntamento | 1–20 ragazzi distinti |
| Descrizione attività | 1–5.000 caratteri dopo trim |
| Partecipanti attività | Sottoinsieme non vuoto dei presenti, massimo 20 |
| Associazioni nel caricamento di un PDF | 0–100 ragazzi distinti per richiesta |
| Dimensione PDF | 1–10.000.000 byte; solo PDF valido |

Restano i limiti già stabiliti per nome/cognome (100 caratteri ciascuno), indirizzo di studi (150), classe (30), nomi dei cataloghi (100), nome originale file (255), email (254) e password (12–128). Non si introducono tetti complessivi ad appuntamenti, attività o documenti conservati.

## Perimetro e motivazioni

La demo BASIC include ragazzi, assegnazioni, autenticazione e permessi, agenda essenziale, presenze/sessioni e CRUD delle attività svolte. Cataloghi precompilati; nessun flusso PDF.

Sono esclusi pagamenti, importazione di dati pregressi, account delle famiglie, gestione delle stanze, ricorrenze, editor di mappe e valutazioni specialistiche. La scheda valutativa è facoltativa e futura.

La conservazione degli appuntamenti annullati e l'archiviazione dei ragazzi preservano lo storico. La separazione tra amministrazione degli account e modifica dei contenuti rispecchia il lavoro distinto di pedagogisti ed educatori.

Lo sviluppo e la dimostrazione iniziano con dati fittizi. Le funzionalità non devono dipendere da specifici dati dimostrativi, per consentire in futuro l'utilizzo di dati reali. Non è prevista importazione da carta o altri strumenti.

Le regole per un eventuale impiego reale, comprese durata di conservazione ed eliminazione definitiva dei dati personali, richiederanno un approfondimento dedicato. L'archiviazione funzionale non stabilisce una durata di conservazione.

## Priorità di realizzazione

1. Agenda: creazione con partecipanti, elenco/dettaglio e annullamento.
2. Prima registrazione esito/presenze e sessione automatica; correzioni rinviate.
3. Attività svolte: creazione, consultazione/storico ed eliminazione; modifica rinviata.
4. Verifica integrata del flusso completo e dei vincoli.

Ragazzi e letture dei cataloghi sono già pronti. Le scritture dei cataloghi restano fuori demo; le operazioni già realizzate non vengono rimosse. PDF, DELETE appuntamenti, rettifiche storiche dell'orario/educatore, ampliamenti account/auth e P1 sono rinviati. Permessi, versioni, tracciabilità, transazioni e limiti restano necessari per ogni operazione inclusa.

## Documentazione e fasi successive

- Fase 2: modello ER, campi tecnici, vincoli, relazioni e politiche di cancellazione consolidati in [03-database.md](03-database.md).
- Fase 3: endpoint, payload, risposte, errori, autorizzazioni e priorità consolidati in [04-api.md](04-api.md).
- Fase 4, primo momento completato: scelte su stack e cartelle consolidate in [02-architettura-tecnica.md](02-architettura-tecnica.md). Schemas e services confermati; scripts e pydantic-settings esclusi; configurazione con os.environ. Si useranno venv, PostgreSQL esistente, un file SQL iniziale con dati fittizi e verifiche manuali Postman; niente migrazioni, Docker o test automatici. Ordine di realizzazione e metodo per ciascun passo approvati dal proprietario il 25 novembre 2026, nella sezione 13 del documento tecnico. Secondo momento: passi 1–3 autorizzati e completati il 27 novembre 2026, usando Python 3.12 e PostgreSQL 16 esistenti. Schema/demo e mapping SQLAlchemy sono presenti; API e regole applicative restano da implementare. Il nuovo perimetro essenziale del passo 4 è approvato; ogni blocco di codice richiede proposta e approvazione preventiva.

I documenti 01–04 includono la riduzione dell'autenticazione approvata il 30 novembre 2026. Ambiente, SQL e modelli ORM sono implementati; i flussi HTTP restano da realizzare. Ogni ulteriore cambiamento funzionale deve aggiornare anche questo documento.
