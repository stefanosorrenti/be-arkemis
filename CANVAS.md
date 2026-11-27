# Il canvas: la tua app in una pagina

> Documento iniziale dell'idea. Aggiornamento di raccordo: 26 novembre 2026. Le regole operative approvate sono in [docs/01-funzionalita.md](docs/01-funzionalita.md); schema, contratti e implementazione futura sono descritti negli altri documenti di docs. Le schermate sotto sono indicative: il lavoro attuale riguarda il backend.

Prima del codice, un foglio. Otto riquadri, otto domande. Se riesci a rispondere a tutte, hai un progetto.

Scrivi poco: due o tre righe per riquadro bastano. Copia questo file, oppure usa il canvas su Mural.

## I primi quattro: l'idea

### 1 · La frase
Cosa fa la tua app, in una frase sola?
> ___ aiuta ___ a ___ ()

`Risposta: Mi aiuta a gestire gli appuntamenti e i dati di uno studio pedagogico
(Per dati si intende:Dati personali di ogni ragazzo (Nome, Cognome ecc), documenti amministrativi e mappe concettuali)`

### 2 · Per chi
Chi la usa? Uno o due tipi di persone, mai «tutti». Pensa a una persona vera.

`Risposta: Per chi lavoro nello studio, educatori e pedagogisti.`

### 3 · Il problema
Cosa fanno oggi, senza la tua app? Cosa non funziona?

`Risposta: Oggi si prendono gli appuntamenti su carta e i dati non vengono salvati`

### 4 · Le funzioni
- Le **3 cose** che deve saper fare, senza le quali l'app non ha senso.
- **2 cose** «se avanza tempo».
- Cosa **NON** fa. Scriverlo ti aiuta a finire in tempo.

`Risposta:`
- 3 cose che deve fare: Gestione degli appuntamenti - Raccoglie e salva i dati - Registro delle attività svolte
- Se avanza tempo: Scheda valutativa sessione
- Non fare: pagamento
## Gli altri quattro: com'è fatta

### 5 · Le schermate
Quali pagine vede chi la usa? Da 3 a 5. Disegnale anche a mano: bastano dei rettangoli.

`Risposta: Schermate:`
- Home page
- Calendario appuntamenti 
- Lista Ragazzi
- Explorer Mappe e Documenti
- Dettaglio  ragazzo



### 6 · I dati
Quali «cose» deve ricordare l'app? Per ognuna: cosa sai di lei?
Sono le tue future tabelle, e quello che sai di ognuna diventerà le colonne.

`Risposta: L’app deve ricordare: `
- Il ragazzo: Nome, Cognome, Indirizzo Studi, Classe, documenti
- L’appuntamento: data, ora, durata da 15 a 480 minuti, educatore e da 1 a 20 ragazzi associati.
- La sessione: nasce automaticamente dopo la fine dell'appuntamento quando viene registrato almeno un presente; può inizialmente non avere attività.
- Attività: materia, tipologia, descrizione fino a 5.000 caratteri e uno o più ragazzi presenti nella sessione.


### 7 · Le azioni
Per ogni funzione del riquadro 4: cosa **legge** e cosa **scrive**?
Leggere è mostrare qualcosa che c'è già. Scrivere è salvare qualcosa di nuovo, o cambiarlo.

`Risposta:` 
- Gestione appuntamenti: Leggo e scrivo
- Raccogliere e salvare dati: Leggo e scrivo
- Registro delle attività svolte: Leggo e scrivo

### 8 · Chi può fare cosa
Chi vede cosa? Chi può modificare? Chi conferma? Servirà per il login.

`Risposta aggiornata: Educatori e pedagogisti consultano i dati. Tutti gli educatori possono modificare i dati operativi di tutti i ragazzi; il pedagogista gestisce gli account degli educatori e supervisiona senza modificare i contenuti.`

### Flusso e correzioni approvati il 26 novembre 2026

Si registra il ragazzo, poi si salva l'appuntamento insieme ai partecipanti. Dalla fine dell'incontro si registrano tutte le presenze: almeno un presente crea la sessione, tutti assenti non la creano. Le attività si aggiungono subito dopo oppure in un secondo momento nella stessa sessione.

Una presenza può diventare assenza quando quel ragazzo non ha attività associate all'incontro. Se si rende assente l'ultimo presente, la sessione deve essere vuota e viene rimossa; l'appuntamento rimane nello storico come tutti assenti. Le attività errate possono essere prima corrette o eliminate.

Per incontri conclusi si possono correggere esplicitamente data, orario, durata ed educatore, conservando presenze, sessione e attività. Restano obbligatori i controlli di sovrapposizione e una fine già trascorsa. Per rettificare lo storico è ammesso un educatore oggi disattivato; i partecipanti conclusi non si sostituiscono. Un appuntamento concluso non si sposta nel futuro.

Il programma rifiuta modifiche basate su dati superati e chiede di ricaricare. Presenze e attività conservano autore e data dell'ultima modifica, senza una cronologia completa. Gli incontri programmati futuri o in corso impediscono archiviazione/disattivazione. I PDF restano di massimo 10 MB, con al massimo 100 ragazzi associati nel singolo caricamento, senza un tetto totale di associazioni nel tempo.

I documenti sono associati direttamente ai ragazzi, indipendentemente dalle sessioni. Ogni PDF può avere una sola materia facoltativa, uguale per tutti i ragazzi associati. La raccolta del ragazzo li raggruppa per materia o in «Senza materia»: sono sezioni automatiche, non cartelle. Correggere la materia aggiorna il raggruppamento per tutti; sostituire il PDF conserva materia e associazioni. Il catalogo delle materie è condiviso con le attività e una materia già usata anche soltanto in un documento non è eliminabile.

---

## Un esempio: la Banca del tempo

| Riquadro | Banca del tempo |
|---|---|
| 1 · La frase | Banca del tempo aiuta i vicini di casa a scambiarsi ore di aiuto, senza soldi |
| 2 · Per chi | Chi offre un'ora (insegna, aiuta) e chi la chiede. Spesso è la stessa persona |
| 3 · Il problema | Oggi si scrive nel gruppo WhatsApp del palazzo: i messaggi si perdono e nessuno sa chi ha dato quante ore |
| 4 · Le funzioni | Pubblico cosa so fare · chiedo un'ora · vedo il mio saldo. Se avanza tempo: recensioni. Non fa: pagamenti |
| 5 · Le schermate | Elenco delle competenze · profilo · chiedi un'ora · saldo · login |
| 6 · I dati | Persone: nome, email · Competenze: chitarra, inglese… · Scambi: chi dà, chi riceve, ore, data |
| 7 · Le azioni | Pubblico una competenza: scrivo · Cerco chi insegna: leggo · Chiedo un'ora: scrivo uno scambio · Saldo: leggo e sommo |
| 8 · Chi può fare cosa | Tutti vedono le competenze · il mio profilo lo modifico solo io · lo scambio lo conferma chi riceve l'ora |

---

