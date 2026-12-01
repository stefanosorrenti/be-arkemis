# Specifiche funzionali dello studio pedagogico

## Perimetro MVP aggiornato — 1 dicembre 2026

Decisione del proprietario per ridurre i tempi: account educatori limitati a elenco e creazione, con GET /educators per la selezione. Modifica, disattivazione/riattivazione e reset password degli account sono fuori MVP. L'intera area documenti PDF è fuori MVP: upload, download, sostituzione, eliminazione, associazioni, classificazione, filtri, storage e relative prove.

Restano invariati ragazzi (incluse archiviazione/riattivazione e assegnazioni), materie e tipologie, agenda, presenze e attività, con permessi, versioni, vincoli e verifica finale. Le precedenti decisioni sulle funzioni auth rinviate restano valide. I dettagli delle funzioni escluse sono conservati come progetto futuro: le precedenti etichette P0 e i casi di accettazione riferiti a esse non sono requisiti dell'MVP corrente. Questa decisione prevale sui riepiloghi precedenti.

Nessuna rimozione di tabelle, modelli, dati, configurazione o dipendenze già presenti. Restano i controlli sugli account inattivi e le eccezioni storiche; non si aggiunge una procedura alternativa di amministrazione account. I cataloghi conservano i vincoli sui riferimenti esistenti, anche documentali, senza implementare flussi PDF. Il prossimo lavoro è l'anagrafica ragazzi, con proposta del codice file per file e approvazione prima delle modifiche.

Stato: requisiti validati con successiva riduzione del passo 4 approvata il 30 novembre 2026: primo traguardo di autenticazione essenziale; refresh, cambio password personale e formato uniforme degli errori rinviati. I requisiti degli altri domini restano invariati.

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

Un appuntamento rappresenta un incontro programmato con data, orario di inizio, durata, un solo educatore incaricato e da 1 a 20 ragazzi distinti. La durata è un numero intero di minuti compreso fra 15 e 480 inclusi, senza obbligo di multipli di 15 o di un'ora: sono validi anche 17, 35 e 50 minuti.

Non sono ammesse sovrapposizioni tra appuntamenti per lo stesso educatore o per uno qualsiasi dei ragazzi coinvolti. Sono ammessi appuntamenti consecutivi: fine alle 16:00 e inizio del successivo alle 16:00. Incontri contemporanei con educatori e ragazzi distinti sono consentiti.

Un incontro di gruppo è un unico appuntamento con più partecipanti, non una sovrapposizione di appuntamenti dell'educatore. Non sono previsti stanze, capienza giornaliera o ricorrenze.

Gli appuntamenti annullati vengono conservati nello storico: non rappresentano lavoro svolto e non impegnano l'agenda.

L'annullamento è l'operazione ordinaria per le disdette. L'eliminazione definitiva è disponibile agli educatori per correggere un inserimento errato, esclusivamente se l'appuntamento è ancora nello stato `scheduled` e non ha una sessione collegata. La cancellazione rimuove anche le sue partecipazioni e non conserva lo storico dell'inserimento errato. Non è consentita per appuntamenti `cancelled`, `completed` o `no_show`; non è una forma alternativa di gestione delle disdette. Non è prevista una funzione di ripristino di appuntamenti annullati.

Gli stati sono `scheduled` (programmato), `completed` (svolto), `cancelled` (annullato) e `no_show` (tutti assenti). La condizione per eliminare riguarda lo stato, non il fatto che la data sia futura.

La modifica ordinaria di orario, durata, educatore e partecipanti è consentita nello stato scheduled. Per completed e no_show esiste la correzione esplicita dei dati storici descritta sotto; i partecipanti non sono modificabili dopo la conclusione. Il semplice trascorrere del tempo non modifica lo stato: l'esito o l'annullamento vengono registrati esplicitamente dall'educatore.

Prima di archiviare un ragazzo o disattivare un educatore occorre risolvere gli appuntamenti scheduled futuri o in corso, annullandoli, riassegnandoli o modificandone i partecipanti senza lasciare appuntamenti vuoti. Il criterio preciso è status = scheduled e ends_at > istante del controllo, preso dal server dopo i blocchi necessari. Anche un incontro già iniziato impedisce l'operazione. A ends_at uguale o precedente a tale istante non la impedisce; gli esiti passati ancora da registrare possono essere completati successivamente da un educatore attivo. Le operazioni vanno coordinate con le nuove prenotazioni per evitare conflitti simultanei.

### Correzione di data, orario o educatore di incontri conclusi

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

## Flussi principali

1. Il pedagogista gestisce l'account dell'educatore.
2. Un educatore registra un ragazzo e ne indica l'educatore di riferimento.
3. Un educatore prepara un appuntamento individuale o di gruppo selezionando ragazzi già registrati, operatore, data e durata. Salva appuntamento e partecipazioni insieme; il sistema verifica i conflitti. Presenze inizialmente non registrate, nessuna sessione o attività.
4. Se l'incontro viene annullato, rimane nello storico senza sessione. Dalla fine dell'incontro l'educatore invia tutte le presenze: almeno un presente crea automaticamente la sessione e completed; tutti assenti produce no_show senza sessione.
5. Subito dopo o in un secondo momento si apre lo stesso incontro e si aggiungono attività per i presenti. Esempio: Marco presente e Giulia assente; gli esercizi di matematica possono essere attribuiti a Marco, non a Giulia. Se entrambi fossero presenti, una sola attività potrebbe riguardarli entrambi.
6. Eventuali errori si correggono con le regole di presenza e di rettifica storica sopra descritte. Una versione superata blocca il salvataggio; autore e data dell'ultima modifica sono visibili.
7. Un educatore carica materiali, sceglie facoltativamente una materia e li associa ai ragazzi. Educatori e pedagogisti li consultano raggruppati per materia, inclusa la sezione «Senza materia», e possono scaricarli.
8. Il personale consulta appuntamenti e storico dei ragazzi. Quando un ragazzo lascia lo studio, un educatore lo archivia dopo aver risolto gli appuntamenti scheduled futuri o in corso.

### Esempi di correzione delle presenze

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

La prima versione include anagrafiche, assegnazioni, account e permessi, agenda, presenze, registro attività, documenti e archiviazione. Mira a rendere rapidamente reperibili appuntamenti, materiali e storico senza introdurre complessità non necessarie al progetto di corso.

Sono esclusi pagamenti, importazione di dati pregressi, account delle famiglie, gestione delle stanze, ricorrenze, editor di mappe e valutazioni specialistiche. La scheda valutativa è facoltativa e futura.

La conservazione degli appuntamenti annullati e l'archiviazione dei ragazzi preservano lo storico. La separazione tra amministrazione degli account e modifica dei contenuti rispecchia il lavoro distinto di pedagogisti ed educatori.

Lo sviluppo e la dimostrazione iniziano con dati fittizi. Le funzionalità non devono dipendere da specifici dati dimostrativi, per consentire in futuro l'utilizzo di dati reali. Non è prevista importazione da carta o altri strumenti.

Le regole per un eventuale impiego reale, comprese durata di conservazione ed eliminazione definitiva dei dati personali, richiederanno un approfondimento dedicato. L'archiviazione funzionale non stabilisce una durata di conservazione.

## Priorità di realizzazione

P0 identifica l'MVP necessario ai flussi concordati; P1 identifica comodità implementabili successivamente. La classificazione completa delle rotte e dei filtri è in 04-api.md e sostituisce la precedente proposta di implementare subito tutti i filtri.

Il primo traguardo del passo 4 comprende autenticazione essenziale senza refresh. Il perimetro originario completo resta da riprendere per le parti rinviate. Gli altri requisiti P0 comprendono gestione account, anagrafiche e archiviazione esplicita, agenda con conflitti, presenze e correzioni consentite, rettifica di data/orario/durata/educatore degli incontri conclusi, attività e storico per ragazzo, cataloghi, PDF, loro associazioni e classificazione/raggruppamento per materia. Controllo delle versioni, tracciabilità minima, limiti approvati, permessi e vincoli di integrità restano obbligatori.

P1 comprende principalmente endpoint di sola lettura duplicati da altre risposte e filtri aggiuntivi (materia e tipologia delle attività, operatore, autore del documento, ricerche accessorie). I filtri per materia e senza materia dei documenti sono invece P0, a supporto del raggruppamento approvato. Le funzionalità concordate non vengono eliminate: si rinviano solo modalità aggiuntive di consultazione. La scheda valutativa rimane un'estensione fuori MVP.

## Documentazione e fasi successive

- Fase 2: modello ER, campi tecnici, vincoli, relazioni e politiche di cancellazione consolidati in [03-database.md](03-database.md).
- Fase 3: endpoint, payload, risposte, errori, autorizzazioni e priorità consolidati in [04-api.md](04-api.md).
- Fase 4, primo momento completato: scelte su stack e cartelle consolidate in [02-architettura-tecnica.md](02-architettura-tecnica.md). Schemas e services confermati; scripts e pydantic-settings esclusi; configurazione con os.environ. Si useranno venv, PostgreSQL esistente, un file SQL iniziale con dati fittizi e verifiche manuali Postman; niente migrazioni, Docker o test automatici. Ordine di realizzazione e metodo per ciascun passo approvati dal proprietario il 25 novembre 2026, nella sezione 13 del documento tecnico. Secondo momento: passi 1–3 autorizzati e completati il 27 novembre 2026, usando Python 3.12 e PostgreSQL 16 esistenti. Schema/demo e mapping SQLAlchemy sono presenti; API e regole applicative restano da implementare. Il nuovo perimetro essenziale del passo 4 è approvato; ogni blocco di codice richiede proposta e approvazione preventiva.

I documenti 01–04 includono la riduzione dell'autenticazione approvata il 30 novembre 2026. Ambiente, SQL e modelli ORM sono implementati; i flussi HTTP restano da realizzare. Ogni ulteriore cambiamento funzionale deve aggiornare anche questo documento.
