# Stato dei lavori e istruzioni di ripresa

Aggiornato: 27 novembre 2026. Questo file permette di riprendere in una nuova chat senza conoscere la conversazione precedente. Riassume stato e accordi; non sostituisce le specifiche.

## Punto esatto di ripresa

**Fase 4 — implementazione incrementale. Passi 1 e 2 completati e verificati il 27 novembre 2026.** Nessun lavoro incompleto sul passo 2; prossimo passo 3, non autorizzato. Il piano e il metodo della sezione 13 dell'architettura sono già approvati: non richiederne nuovamente l'approvazione.

La richiesta di aggiornare questo file o di spiegare il prossimo passo non autorizza a implementarlo. Il passo 2 è stato esplicitamente autorizzato e concluso. Il passo 3 richiede una nuova conferma del proprietario.

## Contesto e riferimenti autorevoli

be-arkemis è il backend REST di un gestionale per un solo studio pedagogico: ragazzi, appuntamenti, presenze, attività e PDF condivisi. Educatori e pedagogisti hanno permessi distinti. Solo backend MVP/P0; frontend React e P1 sono rinviati.

| Documento | Uso |
|---|---|
| [CANVAS.md](../CANVAS.md) | Contesto iniziale del progetto |
| [01-funzionalita.md](01-funzionalita.md) | Requisiti e regole operative autorevoli |
| [02-architettura-tecnica.md](02-architettura-tecnica.md) | Stack, responsabilità e piano approvato; sezione 13 per i passi |
| [03-database.md](03-database.md) | Modello delle 12 tabelle, vincoli e concorrenza |
| [04-api.md](04-api.md) | Contratti HTTP, permessi e priorità P0/P1 |
| [README.md](../README.md) | Comandi WSL, configurazione e avvio |

Presentazione.md è soltanto un riepilogo personale e non prevale sulle specifiche. Nelle nuove chat leggere prima questo stato, poi i documenti pertinenti al passo, e controllare sempre i file effettivi: quanto progettato non è automaticamente implementato.

## Metodo obbligatorio per ogni passo

1. Verificare stato, specifiche, codice presente e autorizzazione. Se il passo è già completato, segnalarlo senza ripeterlo né avviare automaticamente il successivo.
2. Prima delle modifiche spiegare brevemente obiettivo, file da creare/modificare e loro ruolo. Comunicare in italiano, scrivere codice in inglese. Il proprietario è principiante in Python/FastAPI ma conosce Laravel ed Express: usare spiegazioni semplici e confronti quando utili.
3. Implementare soltanto il passo autorizzato. Discutere prima nuove librerie o cambiamenti architetturali; segnalare contraddizioni bloccanti prima di implementare la parte interessata.
4. Verificare manualmente: Postman per le API; avvio, ispezione PostgreSQL e letture ORM per i passi iniziali. Non aggiungere endpoint provvisori di verifica.
5. Aggiornare questo file alla fine del passo o quando si interrompe un lavoro incompleto: realizzato, verifiche effettive/esiti, problemi, attività residue, prossimo passo e autorizzazione. Distinguere progettato, implementato e verificato; non dichiarare superate prove non eseguite.
6. Riportare cambiamenti di decisioni anche nelle specifiche pertinenti (01 funzionalità, 02 architettura, 03 database, 04 API), non soltanto qui. Mantenere lo stato breve e corrente, senza diario o duplicazione dei contratti.
7. Spiegare il risultato e fermarsi: attendere conferma prima del passo successivo.

## Stack e vincoli confermati

- Baseline **Python 3.12/PostgreSQL 16**, approvata il 27 novembre 2026 per usare l'ambiente esistente, sostituendo la precedente proposta 3.13/17.
- FastAPI/Uvicorn, SQLAlchemy 2.0 e psycopg sincroni, Pydantic 2; venv/pip e versioni bloccate in requirements.txt. PyJWT, pwdlib[argon2], email-validator, python-multipart e pypdf fanno già parte dello stack installato.
- Configurazione centralizzata con os.environ; nessun caricamento automatico .env. Schemas e services confermati, da aggiungere quando servono.
- PostgreSQL esistente, SQL iniziale con dati fittizi, nessuna creazione automatica di schema/account all'avvio.
- Esclusi Docker, migrazioni/Alembic, uv, Ruff, suite automatica/tests/pytest/httpx, pydantic-settings/python-dotenv e cartella scripts. Non anticipare moduli vuoti, frontend o rotte P1.

## Implementato e situazione del workspace

**Passo 1:** .venv Linux, requirements.txt con dipendenze bloccate, app/main.py con FastAPI/CORS, app/core/config.py con os.environ e validazione, __init__.py, .gitignore e README. Verificato il 27 novembre 2026.

**Passo 2:** sql/init.sql con 12 tabelle, vincoli/indici e btree_gist; blocco demo separato con INSERT ... RETURNING e hash Argon2 pwdlib. Eseguito sul nuovo database locale be_arkemis, proprietario amministrativo stefa, in una sola transazione. Creato il ruolo be_arkemis_app non amministratore, con permessi sui dati e inizialmente senza password. Il proprietario ha confermato il 27 novembre 2026 di averla impostata; il valore non è stato condiviso con l'assistente. Comandi di setup, consultazione e credenziali pubbliche demo sono nel README; specifiche 01–04 aggiornate senza cambiare il modello.

Dati attuali: 4 utenti, 4 ragazzi, 4 materie, 4 tipologie, 7 appuntamenti, 11 partecipazioni, 3 sessioni, 3 attività e 4 attribuzioni. documents, document_students e auth_sessions vuote. Appuntamenti programmati demo al 28 novembre 2026: sono date fissate all'inizializzazione, non si aggiornano automaticamente.

**Solo progettato:** engine/Session e modelli SQLAlchemy, autenticazione, API di dominio e gestione PDF. app/db e app/models sono assenti; main.py non registra rotte di dominio e non si connette al DB. Nessuna creazione automatica di schema all'avvio.

Workspace Linux: /home/stefa/dev/be-arkemis, WSL Ubuntu-24.04. Python 3.12.3, PostgreSQL 16.15, cluster 16/main su 5432, btree_gist 1.7 nel database del progetto. Usare .venv Linux e comandi Bash del README. Il server FastAPI temporaneo del passo 1 è stato arrestato; ambiente/chiavi non vanno presunti persistenti in una nuova shell.

**Repository:** creata dal proprietario. Prima del passo 2, main risultava collegato a origin/main e .gitignore aveva una modifica del proprietario, preservata. Consultare nuovamente lo stato solo in lettura quando necessario; nessun commit/staging/push eseguito dall'assistente.
## Versionamento riservato al proprietario

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.

## Verifiche eseguite — 27 novembre 2026

Passo 1 (non ripetuto nel passo 2): installazione e pip check riusciti; Uvicorn avviato/arrestato; Swagger nel browser e /docs, /redoc, /openapi.json con 200 e paths vuoto; rotte di dominio assenti. Verificati CORS, rifiuto delle configurazioni invalide e assenza di segreti nella rappresentazione Settings.

| Verifica del passo 2 | Esito osservato |
|---|---|
| Esecuzione SQL e ispezione catalogo PostgreSQL | COMMIT riuscito; 12 tabelle, btree_gist 1.7, indici, GiST e FK composte presenti |
| Coerenza dei demo | Zero anomalie nelle query per esiti/sessioni, cardinalità, presenze delle attività, sovrapposizioni dei ragazzi, risorse programmate attive, autori e primo utilizzo cataloghi |
| Hash e identity | Tutti i 4 hash salvati verificano le password demo con pwdlib; 7 sequenze coerenti con gli ID |
| Durata e conflitti educatore | 14/481 minuti e frazioni rifiutati; 15/17/480 ammessi; consecutivi ammessi, sovrapposizione rifiutata dal GiST |
| Unicità e CHECK | Rifiutati catalogo duplicato con maiuscole diverse, email duplicata, versione zero e traccia esito incompleta; descrizione 5000 ammessa, 5001 e soli spazi rifiutati |
| FK e cancellazioni | Rifiutati educatore inesistente, partecipante esterno all'incontro, sessione errata dell'attività, eliminazione materia usata e sessione con attività; DELETE attività rimuove solo i suoi collegamenti, preservando sessione e ragazzi |
| Permessi applicativi | Tramite SET ROLE be_arkemis_app: lettura/modifica/cancellazione dati consentite, CREATE TABLE rifiutato; ruolo non superuser, senza CREATEDB/CREATEROLE; password non ancora impostata al momento di questa prova |
| Riesecuzione init.sql | Rifiutata dal controllo del database non vuoto; dati conservati |

Prove manuali via psql e comandi temporanei Python, senza suite automatica, nuovi file di test o DB separato. Le prove di modifica hanno usato SAVEPOINT e ROLLBACK finale, conservando i demo. Nessuna verifica UI VS Code o Postman in questo passo. Non ancora verificati login TCP di be_arkemis_app, modelli/API o concorrenza applicativa; le query sui demo non implementano i futuri servizi.

## Prossima azione dopo autorizzazione

**Passo 3 — collegamento e modelli SQLAlchemy, non autorizzato.** Leggere 03-database.md, SQL reale e sezioni pertinenti di 02/04; confrontare sempre il database presente con le specifiche. Spiegare i file, poi realizzare engine/Session sincroni, base dichiarativa e modelli/relazioni delle 12 tabelle. Usare lo schema esistente, senza create_all, riesecuzione init.sql o nuovi endpoint di verifica.

**Password impostata dal proprietario:** conferma ricevuta il 27 novembre 2026, senza condivisione del valore. Non richiedere di impostarla nuovamente. Nel passo 3, dopo autorizzazione, configurare DATABASE_URL con la credenziale codificata per URL fuori dai file versionati e verificare la connessione. L'assistente non ha eseguito un login TCP con password: SET ROLE e conferma dell'impostazione non equivalgono alla verifica della connessione FastAPI. Non usare il ruolo amministrativo stefa come identità dell'app.

Nessun blocco residuo dello schema/demo del passo 2. Non rieseguire sql/init.sql sul database popolato: non è una migrazione. **Attendere conferma esplicita prima del passo 3; al suo termine fermarsi di nuovo.**
