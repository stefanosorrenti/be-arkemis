# Stato dei lavori e istruzioni di ripresa

Aggiornato: 27 novembre 2026. Questo file permette di riprendere in una nuova chat senza conoscere la conversazione precedente. Riassume stato e accordi; non sostituisce le specifiche.

## Punto esatto di ripresa

**Fase 4 — implementazione incrementale. Passo 1 completato e verificato; passo 2 non iniziato e non autorizzato.** Nessun lavoro applicativo incompleto da riprendere. Il piano e il metodo della sezione 13 dell'architettura sono già approvati: non richiederne nuovamente l'approvazione.

La richiesta di aggiornare questo file o di spiegare il prossimo passo non autorizza a implementarlo. Prima di iniziare il passo 2 attendere una conferma esplicita del proprietario; se arriva nella nuova chat, procedere entro quel perimetro.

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

**Passo 1:** .venv Linux; requirements.txt con dipendenze dirette/transitive bloccate; app/main.py con FastAPI e CORS; app/core/config.py con lettura/validazione ambiente; relativi __init__.py; .gitignore; README. Baseline e autorizzazione sono state aggiornate nei documenti 01–04.

**Solo progettato:** SQL, modelli/connessione SQLAlchemy, autenticazione, API di dominio e gestione PDF. Alla rilettura attuale sql/init.sql, app/db e app/models sono assenti; main.py non registra rotte di dominio. Durante il passo 1 non sono stati creati/modificati database, ruoli o estensioni.

Workspace Linux: /home/stefa/dev/be-arkemis, nella distribuzione WSL Ubuntu-24.04. Usare la .venv Linux e i comandi Bash del README, non una virtualenv Windows. Le variabili e le chiavi casuali della verifica vivevano solo nella shell: una nuova chat/shell non deve presumere che siano ancora impostate. DATABASE_URL era un placeholder: il formato è verificato, la connessione applicativa no. Il server temporaneo è stato arrestato a fine verifica.

**Repository:** creata dal proprietario. Non presumere che branch, commit o staging siano rimasti quelli della precedente ripresa; consultarli solo in lettura quando necessario.

## Versionamento riservato al proprietario

Regola del proprietario, 27 novembre 2026: **commit, push e ogni altra operazione di versionamento spettano solo ed esclusivamente al proprietario.** L'assistente modifica i file autorizzati, ma non esegue operazioni che cambiano indice/staging, cronologia, branch, tag, worktree, configurazione o remoti Git: inclusi add, commit/amend, push, pull/fetch, merge/rebase, cherry-pick, reset/restore/checkout/switch, stash e creazione/eliminazione di branch o tag. Sono consentite soltanto consultazioni di sola lettura, come status, diff e log. L'autorizzazione a implementare un passo non delega il versionamento. Questa regola vale anche nelle nuove chat.

## Verifiche eseguite nel passo 1 — 27 novembre 2026

| Controllo | Esito osservato |
|---|---|
| Ambiente e dipendenze | Python 3.12.3 in Ubuntu 24.04; venv creata; installazione riuscita; pip check senza incompatibilità; dry-run di requirements.txt con tutti i pin soddisfatti |
| PostgreSQL, sola lettura | 16.15, cluster 16/main online su 5432; pg_isready positivo; accesso locale al DB amministrativo postgres come stefa; btree_gist 1.7 disponibile, non installata in quel DB |
| Avvio e documentazione | Uvicorn avviato e arrestato regolarmente; /docs, /redoc e /openapi.json: 200; paths vuoto; Swagger nel browser mostra Arkemis API 0.1.0 e “No operations defined in spec!” |
| Perimetro e CORS | / e /api/v1/students: 404; preflight locale con header di versione: 200; origine estranea: 400 senza allow-origin |
| Configurazione | Rifiutati segreto mancante, chiavi uguali, booleano invalido, TTL zero, origine wildcard e cookie non Secure in production |
| Default e riservatezza | 60 minuti, 7 giorni, 10000000 byte; rappresentazione Settings senza URL database o chiavi |

Prove manuali con terminale, curl e browser; Postman non usato nel passo 1, privo di API di dominio. Queste prove non verificano SQL, autenticazione o PDF. Nell'ultimo aggiornamento documentale sono stati riletti codice/file e stato Git; le prove di esecuzione sopra non sono state ripetute.

## Prossima azione dopo autorizzazione

**Passo 2 — SQL iniziale e dati fittizi.** Leggere soprattutto 03-database.md, sezioni 8/11/13 dell'architettura e le regole funzionali/API pertinenti. Spiegare i file prima delle modifiche, poi preparare sql/init.sql con 12 tabelle, btree_gist, vincoli, indici e INSERT coerenti, compresi account demo dei due ruoli con hash pwdlib.

Restano da definire/verificare database vuoto del progetto, ruolo applicativo e permessi. Non confondere la connessione amministrativa verificata con una connessione applicativa già pronta. Inizializzare esplicitamente la destinazione scelta, senza DROP/reset automatici, verificare struttura e dati e aggiornare README/stato. La connessione e i modelli SQLAlchemy appartengono al passo 3.

**Autorizzazione attuale: soltanto passo 1, concluso, e aggiornamento documentale. Nessun blocco residuo del passo 1; passo 2 in attesa di conferma.**
