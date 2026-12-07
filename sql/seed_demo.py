"""Explicit local demo reset. Run from repository root with --apply to commit."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from sqlalchemy import text, select, func
from sqlalchemy.orm import Session
from app.db.session import engine
from app.db.base import Base
from app.models import *
from app.core.security import hash_password, verify_password

rome = ZoneInfo('Europe/Rome')
now = datetime.now(rome)
base = datetime(2026, 12, 4, tzinfo=rome)
tables = list(Base.metadata.sorted_tables)
with engine.connect() as c:
    assert engine.url.host in ('localhost', '127.0.0.1') and engine.url.database == 'be_arkemis', 'Wrong target'
    print('Target: local be_arkemis')
    print('Before:', {t.name:c.scalar(select(func.count()).select_from(t)) for t in tables})
if '--apply' not in sys.argv:
    sys.exit(0)

with Session(engine) as db, db.begin():
    db.execute(text('SET LOCAL lock_timeout = \'5s\''))
    db.execute(text('LOCK TABLE ' + ', '.join(t.name for t in tables) + ' IN ACCESS EXCLUSIVE MODE'))
    for t in reversed(tables):
        db.execute(t.delete())
    def add(model, **kw):
        obj = model(**kw)
        db.add(obj)
        db.flush()
        return obj
    created = base - timedelta(days=80)
    users=[]
    for first,last,email,pwd,role,active in [
        ('Anna','Moretti','anna@example.com','Demo-Anna-2026','educator',True),
        ('Luca','Ferrini','luca@example.com','Demo-Luca-2026','educator',True),
        ('Sara','Conti','sara@example.com','Demo-Sara-2026','educator',True),
        ('Elena','Rinaldi','pedagogist@example.com','Demo-Pedagogist-2026','pedagogist',True),
        ('Marco','Bellini','inactive@example.com','Demo-Inactive-2026','educator',False)]:
        u=add(User, first_name=first,last_name=last,email=email,password_hash=hash_password(pwd),role=role,is_active=active,created_at=created,updated_at=created)
        assert verify_password(pwd,u.password_hash)
        users.append(u)
    subjects=[add(Subject,name=n,created_at=created,updated_at=created) for n in ['Italiano','Matematica','Inglese','Storia','Geografia','Scienze','Fisica','Latino']]
    types=[add(ActivityType,name=n,created_at=created,updated_at=created) for n in ['Esercitazione guidata','Comprensione del testo','Mappa concettuale','Preparazione alla verifica','Metodo di studio','Conversazione in lingua']]
    names=[('Giulia','Marini'),('Lorenzo','Galli'),('Sofia','Ricci'),('Matteo','Neri'),('Emma','Fontana'),('Leonardo','Costa'),('Alice','Romano'),('Tommaso','Greco'),('Beatrice','Serra'),('Davide','Gori'),('Viola','Bianchi'),('Andrea','Pellegrini'),('Gabriele','Rossi'),('Chiara','Mancini'),('Pietro','Lombardi'),('Martina','Fabbri'),('Nicolo','De Luca'),('Aurora','Barbieri'),('Filippo','Santini'),('Elisa','Riva'),('Riccardo','Leone'),('Camilla','Guidi'),('Alessandro','Venturi'),('Giorgia','Sarti')]
    students=[]
    for i,(first,last) in enumerate(names):
        group=i//4
        track=['Scuola secondaria di primo grado','Scuola secondaria di primo grado','Scuola secondaria di primo grado','Liceo scientifico','Liceo linguistico','Istituto tecnico economico'][group]
        grade=['1 A','2 B','3 A','1 B','2 A','2 C'][group]
        students.append(add(Student,first_name=first,last_name=last,study_track=track,school_class=grade,educator_id=users[group%3].id,created_at=created,updated_at=created))
    topics=[
        (1,0,'Frazioni equivalenti e confronto tra frazioni: esercizi graduati e verifica del procedimento.'),
        (0,1,'Lettura di un testo narrativo, individuazione delle informazioni principali e sintesi orale.'),
        (2,5,'Present simple e present continuous: dialoghi su abitudini quotidiane e descrizione di immagini.'),
        (3,2,'Costruzione di una linea del tempo e di una mappa sui principali eventi studiati.'),
        (4,4,'Organizzazione dello studio delle regioni europee con parole chiave e ripasso a domande.'),
        (5,3,'Ripasso di cellula e organismi viventi con domande aperte e correzione ragionata.')]
    count=0
    for delta in range(-11,8):
        day=base+timedelta(days=delta)
        if day.weekday()>4 or day.date().isoformat()=='2026-12-08':
            continue
        for group in range(6):
            educator=users[group%3]
            start=day.replace(hour=14 if group<3 else 16,minute=30)
            end=start+timedelta(minutes=60)
            status='scheduled' if delta>=0 else ('no_show' if count in (8,21) else 'completed')
            if count in (16,63): status='cancelled'
            recorded=end+timedelta(minutes=10)
            changed=(start-timedelta(days=1)) if status=='cancelled' else recorded if status in ('completed','no_show') else start-timedelta(days=7)
            a=add(Appointment,educator_id=educator.id,starts_at=start,ends_at=end,status=status,updated_by=educator.id,created_at=start-timedelta(days=7),updated_at=changed,version=1 if status=='scheduled' else 2,cancelled_at=changed if status=='cancelled' else None,outcome_updated_by=educator.id if status in ('completed','no_show') else None,outcome_updated_at=recorded if status in ('completed','no_show') else None)
            present=[]
            for k,student in enumerate(students[group*4:group*4+4]):
                attendance=None if status in ('scheduled','cancelled') else 'absent' if status=='no_show' or (count%7==0 and k==3) else 'present'
                add(AppointmentStudent,appointment_id=a.id,student_id=student.id,attendance=attendance)
                if attendance=='present': present.append(student)
            if status=='completed':
                add(StudySession,appointment_id=a.id,created_at=recorded,updated_at=recorded)
                for part in range(2):
                    si,ti,description=topics[(count+part)%len(topics)]
                    if group>=3 and si==1: description='Equazioni di primo grado e problemi: impostazione dei passaggi e controllo della soluzione.'
                    if group>=3 and si==2: description='Comprensione di un breve articolo in inglese e rielaborazione con lessico mirato.'
                    activity=add(Activity,session_id=a.id,subject_id=subjects[si].id,activity_type_id=types[ti].id,description=description,updated_by=educator.id,created_at=recorded,updated_at=recorded)
                    for student in (present if part==0 else present[:2]):
                        add(ActivityStudent,activity_id=activity.id,session_id=a.id,student_id=student.id)
                    for catalog in (subjects[si],types[ti]):
                        if catalog.first_used_at is None:
                            catalog.first_used_at=recorded
                            catalog.updated_at=recorded
                            catalog.version=2
            count+=1
    # Two concluded paths, with no upcoming bookings.
    for first,last in [('Francesca','Benedetti'),('Edoardo','Martelli')]:
        add(Student,first_name=first,last_name=last,study_track='Scuola secondaria di primo grado',school_class='3 B',educator_id=users[0].id,archived_at=base-timedelta(days=14),created_at=created,updated_at=base-timedelta(days=14),version=2)
    db.flush()
    assert db.scalar(text("SELECT count(*) FROM activity_students s JOIN appointment_students p ON p.appointment_id=s.session_id AND p.student_id=s.student_id WHERE p.attendance <> 'present'"))==0
    assert db.scalar(text("SELECT count(*) FROM appointment_students x JOIN appointment_students y ON x.student_id=y.student_id AND x.appointment_id<y.appointment_id JOIN appointments a ON a.id=x.appointment_id JOIN appointments b ON b.id=y.appointment_id WHERE a.status<>'cancelled' AND b.status<>'cancelled' AND tstzrange(a.starts_at,a.ends_at,'[)') && tstzrange(b.starts_at,b.ends_at,'[)')"))==0
    print('Prepared:', {t.name:db.scalar(select(func.count()).select_from(t)) for t in tables})
    print('States:', db.execute(text('SELECT status,count(*) FROM appointments GROUP BY status ORDER BY status')).all())
print('COMMITTED')
