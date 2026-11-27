# Presentazione del progetto

Promemoria personale del progetto previsto, aggiornato al 26 novembre 2026. Serve per comprenderlo e presentarlo: non sostituisce le specifiche tecniche e non è un documento necessario alla consegna finale.

## Che cosa fa e chi lo usa

Il progetto è il **backend di un gestionale per uno studio pedagogico**: riunisce anagrafiche dei ragazzi, agenda, presenze, attività svolte e materiali PDF, rendendo consultabile lo storico di ciascun ragazzo.

- **Educatori:** gestiscono i dati operativi di tutti i ragazzi, anche quelli seguiti da colleghi.
- **Pedagogisti:** consultano i contenuti e amministrano gli account degli educatori, senza modificare i dati operativi.

Ogni ragazzo ha un educatore di riferimento, ma un appuntamento può essere condotto da un sostituto. Ragazzi e genitori non hanno account.

Il backend espone API REST con FastAPI; SQLAlchemy collega l'applicazione a PostgreSQL. L'interfaccia React è futura e non fa parte del lavoro attuale.

## Il flusso d'utilizzo

1. **Accesso e anagrafica.** Il pedagogista crea l'account dell'educatore. L'educatore registra il ragazzo con nome, cognome, indirizzo di studi, classe e riferimento educativo.
2. **Prenotazione.** Seleziona ragazzi già registrati, educatore, giorno, ora e durata. Il programma salva appuntamento e partecipanti insieme, dopo aver verificato le disponibilità. Un incontro dura **15–480 minuti** e comprende **1–20 ragazzi**.
3. **Registrazione dell'esito.** Dalla fine dell'appuntamento l'educatore registra tutte le presenze. Almeno un presente crea automaticamente la sessione e rende l'appuntamento svolto; tutti assenti non creano una sessione. Il trascorrere dell'orario non chiude automaticamente l'incontro.
4. **Registro del lavoro.** Subito dopo o successivamente, l'educatore aggiunge attività alla stessa sessione: materia, tipologia, descrizione fino a **5.000 caratteri** e ragazzi presenti coinvolti. Una singola attività può riguardare più ragazzi.
5. **Consultazione e materiali.** I PDF si associano direttamente ai ragazzi, senza sessioni. Si può scegliere una materia: la raccolta li raggruppa in Matematica, Italiano, ecc. oppure «Senza materia», senza vere cartelle. Quando un ragazzo lascia lo studio, viene archiviato conservando i dati.

La distinzione centrale è: **appuntamento = incontro programmato; sessione = incontro svolto; attività = lavoro svolto durante quell'incontro.**

## Casi pratici e comportamento dell'app

| Caso | Come viene gestito |
|---|---|
| Anna prenota Marco mentre Luca lo ha già in agenda | La sovrapposizione viene rifiutata, anche con richieste contemporanee. Incontri consecutivi sono ammessi. |
| Marco è presente, Giulia assente | Si crea una sessione; le attività possono essere attribuite a Marco, non a Giulia. |
| Marco è stato segnato presente per errore | Può diventare assente quando non ha attività associate: prima si correggono o eliminano quelle errate. Se resta l'ultimo presente, la sessione deve essere vuota e viene rimossa; l'appuntamento rimane come “tutti assenti”. |
| Era stato registrato “tutti assenti”, ma Marco c'era | Correggere la presenza crea la sessione e permette di aggiungere attività. |
| L'incontro concluso ha data, orario o educatore sbagliati | Si rettificano conservando sessione e attività, senza sovrapposizioni e con fine già trascorsa. Per lo storico è ammesso un educatore oggi disattivato; i partecipanti conclusi non si sostituiscono. |
| Una famiglia disdice | L'appuntamento viene annullato, conservato nello storico e libera l'agenda. Un inserimento errato si può invece eliminare solo se ancora programmato e senza sessione. |
| Anna e Luca modificano dati letti nella stessa versione | Il secondo salvataggio basato su dati superati viene rifiutato: occorre ricaricare, evitando sovrascritture involontarie. |
| Frazioni.pdf è associato a Marco e Giulia | Entrambi lo vedono sotto Matematica. La materia è unica e facoltativa sul PDF: correggerla o rimuoverla cambia il raggruppamento per entrambi, senza duplicare il file. |
| Marco lascia lo studio o Anna smette di lavorarci | Si archivia il ragazzo o si disattiva l'account. Prima vanno risolti gli appuntamenti programmati futuri o in corso. |

## Come sono organizzate le 12 tabelle

**1:N** significa “uno a molti”; **N:M** significa “molti a molti”. Le tabelle ponte collegano due insiemi senza duplicarne i dati.

| Tabella | Che cosa conserva e come si collega |
|---|---|
| `users` | Account, ruoli e credenziali protette. Un educatore segue molti ragazzi e conduce molti appuntamenti (1:N). Identifica anche gli autori delle modifiche. |
| `students` | Anagrafica, educatore di riferimento attuale e archiviazione. |
| `appointments` | Data, orari, educatore e stato: programmato, svolto, annullato o tutti assenti. |
| `appointment_students` | Ponte appuntamenti–ragazzi (N:M), con la presenza di ciascun partecipante; non registrata è diversa da assente. |
| `sessions` | Al massimo una sessione per appuntamento, con lo stesso identificatore. Può contenere zero o più attività. |
| `activities` | Lavoro svolto in una sola sessione, con descrizione, materia e tipologia. Sessione–attività è 1:N. |
| `activity_students` | Ponte attività–ragazzi (N:M): collega soltanto partecipanti dello stesso incontro, verificati come presenti. |
| `subjects` | Catalogo condiviso: una materia classifica molte attività e molti documenti (1:N). |
| `activity_types` | Catalogo delle tipologie, per esempio esercizi o lettura; una tipologia può classificare molte attività (1:N). |
| `documents` | Metadati del PDF, autore del caricamento e zero o una materia tramite subject_id; i byte sono conservati separatamente. |
| `document_students` | Ponte documenti–ragazzi (N:M). Un PDF può servire a più ragazzi o restare senza associazioni. |
| `auth_sessions` | Sessioni di accesso degli utenti, rinnovo e revoca dei token. Sono distinte dalle sessioni pedagogiche. |

## Conservazione e protezione dei dati

- **Integrità:** chiavi e vincoli collegano i record; transazioni e controlli applicativi impediscono salvataggi parziali, partecipazioni duplicate e associazioni incoerenti.
- **Accesso:** account personali, password salvate come hash, token con rinnovo e revoca; dati e file sono consultabili soltanto dagli utenti autorizzati.
- **Modifiche:** le versioni proteggono dalle sovrascritture. Appuntamenti, presenze e attività conservano autore e data dell'ultima modifica, senza una cronologia completa.
- **PDF:** massimo **10 MB**, su filesystem privato; fino a **100 ragazzi associati nel singolo caricamento**, senza un tetto totale nel tempo. Sostituire il file conserva materia e collegamenti; scollegarlo da un ragazzo non lo elimina, mentre eliminarlo lo rende indisponibile per tutti.
- **Storico e cataloghi:** archiviazione e disattivazione conservano i riferimenti. Una materia usata in attività o documenti non è eliminabile; per le tipologie conta l'uso nelle attività. Rinominare una materia aggiorna anche i gruppi dei documenti; disattivarla conserva i PDF già classificati ma impedisce nuove attribuzioni. Cambiare il riferimento attuale di un ragazzo non riscrive gli incontri passati.

Il progetto di corso parte con dati fittizi. Sono esclusi pagamenti, ricorrenze, gestione delle stanze, account delle famiglie ed editor di mappe; la scheda valutativa è un'eventuale estensione. L'impiego con dati reali richiederà anche di definire conservazione ed eliminazione definitiva dei dati personali.

Riferimenti di dettaglio: [funzionalità](docs/01-funzionalita.md), [database](docs/03-database.md), [API](docs/04-api.md) e [architettura](docs/02-architettura-tecnica.md).
