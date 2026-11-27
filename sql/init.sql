-- be-arkemis: PostgreSQL 16 initial schema and fictional demonstration data.
-- Run the WHOLE file once against an explicitly selected empty project database.
-- Example: psql -X -v ON_ERROR_STOP=1 -d be_arkemis -f sql/init.sql
-- Database/role creation and connection are separate operations (see README).
-- No reset, migration, automatic update or application startup hook.
-- All schema changes and demo inserts below belong to one transaction.

BEGIN;
SET LOCAL search_path TO public, pg_catalog;
SET LOCAL TIME ZONE 'UTC';

-- Refuse system databases and databases with existing user relations.
DO $guard$
BEGIN
    IF current_database() IN ('postgres', 'template0', 'template1') THEN
        RAISE EXCEPTION 'Select an empty project database, not a system database.';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_class AS c
        JOIN pg_namespace AS n ON n.oid = c.relnamespace
        WHERE n.nspname <> 'information_schema'
          AND n.nspname !~ '^pg_'
          AND c.relkind IN ('r', 'p', 'v', 'm', 'S', 'f')
    ) THEN
        RAISE EXCEPTION 'Initial schema requires an empty database; no changes applied.';
    END IF;
END
$guard$;

-- 1. Extension, tables and named integrity constraints.
CREATE EXTENSION btree_gist WITH SCHEMA public;

CREATE TABLE users (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_users PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL CONSTRAINT ck_users_first_name_not_blank CHECK (btrim(first_name) <> ''),
    last_name VARCHAR(100) NOT NULL CONSTRAINT ck_users_last_name_not_blank CHECK (btrim(last_name) <> ''),
    email VARCHAR(254) NOT NULL CONSTRAINT ck_users_email_not_blank CHECK (btrim(email) <> ''),
    password_hash TEXT NOT NULL
        CONSTRAINT ck_users_password_hash_not_blank CHECK (btrim(password_hash) <> ''),
    role VARCHAR(20) NOT NULL
        CONSTRAINT ck_users_role CHECK (role IN ('educator', 'pedagogist')),
    is_active BOOLEAN NOT NULL DEFAULT true,
    token_version INTEGER NOT NULL DEFAULT 0
        CONSTRAINT ck_users_token_version CHECK (token_version >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_users_version CHECK (version >= 1),
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT ck_users_email_normalized CHECK (email = lower(btrim(email)))
);

CREATE TABLE subjects (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_subjects PRIMARY KEY,
    name VARCHAR(100) NOT NULL CONSTRAINT ck_subjects_name_not_blank CHECK (btrim(name) <> ''),
    is_active BOOLEAN NOT NULL DEFAULT true,
    first_used_at TIMESTAMPTZ DEFAULT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_subjects_version CHECK (version >= 1),
    CONSTRAINT ck_subjects_name_trimmed CHECK (name = btrim(name))
);
CREATE UNIQUE INDEX uq_subjects_name_lower ON subjects (lower(name));

CREATE TABLE activity_types (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_activity_types PRIMARY KEY,
    name VARCHAR(100) NOT NULL CONSTRAINT ck_activity_types_name_not_blank CHECK (btrim(name) <> ''),
    is_active BOOLEAN NOT NULL DEFAULT true,
    first_used_at TIMESTAMPTZ DEFAULT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_activity_types_version CHECK (version >= 1),
    CONSTRAINT ck_activity_types_name_trimmed CHECK (name = btrim(name))
);
CREATE UNIQUE INDEX uq_activity_types_name_lower ON activity_types (lower(name));

CREATE TABLE auth_sessions (
    id UUID CONSTRAINT pk_auth_sessions PRIMARY KEY,
    user_id BIGINT NOT NULL,
    refresh_generation INTEGER NOT NULL DEFAULT 0
        CONSTRAINT ck_auth_sessions_refresh_generation CHECK (refresh_generation >= 0),
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ DEFAULT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_auth_sessions_user FOREIGN KEY (user_id)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT ck_auth_sessions_expiry CHECK (expires_at > created_at)
);

CREATE TABLE students (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_students PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL CONSTRAINT ck_students_first_name_not_blank CHECK (btrim(first_name) <> ''),
    last_name VARCHAR(100) NOT NULL CONSTRAINT ck_students_last_name_not_blank CHECK (btrim(last_name) <> ''),
    study_track VARCHAR(150) NOT NULL CONSTRAINT ck_students_study_track_not_blank CHECK (btrim(study_track) <> ''),
    school_class VARCHAR(30) NOT NULL CONSTRAINT ck_students_school_class_not_blank CHECK (btrim(school_class) <> ''),
    educator_id BIGINT NOT NULL,
    archived_at TIMESTAMPTZ DEFAULT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_students_version CHECK (version >= 1),
    CONSTRAINT fk_students_educator FOREIGN KEY (educator_id)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT
);

CREATE TABLE appointments (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_appointments PRIMARY KEY,
    educator_id BIGINT NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'scheduled'
        CONSTRAINT ck_appointments_status
        CHECK (status IN ('scheduled', 'completed', 'cancelled', 'no_show')),
    cancelled_at TIMESTAMPTZ DEFAULT NULL,
    updated_by BIGINT NOT NULL,
    outcome_updated_by BIGINT DEFAULT NULL,
    outcome_updated_at TIMESTAMPTZ DEFAULT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_appointments_version CHECK (version >= 1),
    CONSTRAINT fk_appointments_educator FOREIGN KEY (educator_id)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_appointments_updated_by FOREIGN KEY (updated_by)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_appointments_outcome_updated_by FOREIGN KEY (outcome_updated_by)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT ck_appointments_finite CHECK (isfinite(starts_at) AND isfinite(ends_at)),
    CONSTRAINT ck_appointments_time_order CHECK (ends_at > starts_at),
    CONSTRAINT ck_appointments_duration CHECK (
        ends_at - starts_at BETWEEN INTERVAL '15 minutes' AND INTERVAL '480 minutes'
    ),
    CONSTRAINT ck_appointments_whole_minutes CHECK (
        mod(extract(epoch FROM (ends_at - starts_at)), 60) = 0
    ),
    CONSTRAINT ck_appointments_cancellation CHECK (
        (status = 'cancelled') = (cancelled_at IS NOT NULL)
    ),
    CONSTRAINT ck_appointments_outcome CHECK (
        (status IN ('completed', 'no_show')
            AND outcome_updated_by IS NOT NULL AND outcome_updated_at IS NOT NULL)
        OR
        (status IN ('scheduled', 'cancelled')
            AND outcome_updated_by IS NULL AND outcome_updated_at IS NULL)
    ),
    CONSTRAINT ex_appointments_educator_time EXCLUDE USING gist (
        educator_id WITH =,
        tstzrange(starts_at, ends_at, '[)') WITH &&
    ) WHERE (status <> 'cancelled')
);

CREATE TABLE appointment_students (
    appointment_id BIGINT NOT NULL,
    student_id BIGINT NOT NULL,
    attendance VARCHAR(10) DEFAULT NULL
        CONSTRAINT ck_appointment_students_attendance CHECK (attendance IN ('present', 'absent')),
    CONSTRAINT pk_appointment_students PRIMARY KEY (appointment_id, student_id),
    CONSTRAINT fk_appointment_students_appointment FOREIGN KEY (appointment_id)
        REFERENCES appointments (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_appointment_students_student FOREIGN KEY (student_id)
        REFERENCES students (id) ON UPDATE NO ACTION ON DELETE RESTRICT
);

CREATE TABLE sessions (
    appointment_id BIGINT CONSTRAINT pk_sessions PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT fk_sessions_appointment FOREIGN KEY (appointment_id)
        REFERENCES appointments (id) ON UPDATE NO ACTION ON DELETE RESTRICT
);

CREATE TABLE activities (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_activities PRIMARY KEY,
    session_id BIGINT NOT NULL,
    activity_type_id BIGINT NOT NULL,
    subject_id BIGINT NOT NULL,
    description TEXT NOT NULL,
    updated_by BIGINT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_activities_version CHECK (version >= 1),
    CONSTRAINT uq_activities_id_session UNIQUE (id, session_id),
    CONSTRAINT fk_activities_session FOREIGN KEY (session_id)
        REFERENCES sessions (appointment_id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_activities_activity_type FOREIGN KEY (activity_type_id)
        REFERENCES activity_types (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_activities_subject FOREIGN KEY (subject_id)
        REFERENCES subjects (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_activities_updated_by FOREIGN KEY (updated_by)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT ck_activities_description_length CHECK (char_length(description) BETWEEN 1 AND 5000),
    CONSTRAINT ck_activities_description_not_blank CHECK (btrim(description) <> '')
);

CREATE TABLE activity_students (
    activity_id BIGINT NOT NULL,
    session_id BIGINT NOT NULL,
    student_id BIGINT NOT NULL,
    CONSTRAINT pk_activity_students PRIMARY KEY (activity_id, student_id),
    CONSTRAINT fk_activity_students_activity_session FOREIGN KEY (activity_id, session_id)
        REFERENCES activities (id, session_id) ON UPDATE NO ACTION ON DELETE CASCADE,
    CONSTRAINT fk_activity_students_participation FOREIGN KEY (session_id, student_id)
        REFERENCES appointment_students (appointment_id, student_id)
        ON UPDATE NO ACTION ON DELETE RESTRICT
);

CREATE TABLE documents (
    id BIGINT GENERATED ALWAYS AS IDENTITY CONSTRAINT pk_documents PRIMARY KEY,
    original_filename VARCHAR(255) NOT NULL CONSTRAINT ck_documents_original_filename_not_blank CHECK (btrim(original_filename) <> ''),
    storage_key TEXT NOT NULL
        CONSTRAINT ck_documents_storage_key_not_blank CHECK (btrim(storage_key) <> ''),
    content_type VARCHAR(50) NOT NULL DEFAULT 'application/pdf'
        CONSTRAINT ck_documents_content_type CHECK (content_type = 'application/pdf'),
    size_bytes BIGINT NOT NULL
        CONSTRAINT ck_documents_size_bytes CHECK (size_bytes > 0 AND size_bytes <= 10000000),
    uploaded_by BIGINT NOT NULL,
    subject_id BIGINT DEFAULT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_documents_version CHECK (version >= 1),
    CONSTRAINT uq_documents_storage_key UNIQUE (storage_key),
    CONSTRAINT fk_documents_uploaded_by FOREIGN KEY (uploaded_by)
        REFERENCES users (id) ON UPDATE NO ACTION ON DELETE RESTRICT,
    CONSTRAINT fk_documents_subject FOREIGN KEY (subject_id)
        REFERENCES subjects (id) ON UPDATE NO ACTION ON DELETE RESTRICT
);

CREATE TABLE document_students (
    document_id BIGINT NOT NULL,
    student_id BIGINT NOT NULL,
    CONSTRAINT pk_document_students PRIMARY KEY (document_id, student_id),
    CONSTRAINT fk_document_students_document FOREIGN KEY (document_id)
        REFERENCES documents (id) ON UPDATE NO ACTION ON DELETE CASCADE,
    CONSTRAINT fk_document_students_student FOREIGN KEY (student_id)
        REFERENCES students (id) ON UPDATE NO ACTION ON DELETE RESTRICT
);

-- 2. Query/FK indexes, in addition to PK, UNIQUE and exclusion indexes.
CREATE INDEX ix_auth_sessions_user_id ON auth_sessions (user_id);
CREATE INDEX ix_auth_sessions_expires_at ON auth_sessions (expires_at);
CREATE INDEX ix_students_name ON students (last_name, first_name);
CREATE INDEX ix_students_educator_id ON students (educator_id);
CREATE INDEX ix_appointments_starts_at ON appointments (starts_at);
CREATE INDEX ix_appointments_educator_start ON appointments (educator_id, starts_at);
CREATE INDEX ix_appointment_students_student_appointment ON appointment_students (student_id, appointment_id);
CREATE INDEX ix_activities_session_id ON activities (session_id);
CREATE INDEX ix_activities_subject_id ON activities (subject_id);
CREATE INDEX ix_activities_activity_type_id ON activities (activity_type_id);
CREATE INDEX ix_activity_students_session_student ON activity_students (session_id, student_id);
CREATE INDEX ix_activity_students_student_activity ON activity_students (student_id, activity_id);
CREATE INDEX ix_document_students_student_document ON document_students (student_id, document_id);
CREATE INDEX ix_documents_uploaded_by ON documents (uploaded_by);
CREATE INDEX ix_documents_subject_id ON documents (subject_id);

-- 3. OPTIONAL FICTIONAL DEMO DATA: omit this DO block for an empty schema.
-- Public demonstration passwords are documented in README, never real credentials.
-- Hashes were generated and verified with pwdlib[argon2].
-- INSERT ... RETURNING keeps references independent of identity sequence values.
-- Historical data is entered now; inactive resources model later deactivation.
-- Tomorrow/past dates are relative to the initialization day in Europe/Rome.
DO $demo$
DECLARE
    v_anna BIGINT;
    v_luca BIGINT;
    v_former BIGINT;
    v_marco BIGINT;
    v_giulia BIGINT;
    v_paolo BIGINT;
    v_elena BIGINT;
    v_math BIGINT;
    v_italian BIGINT;
    v_geography BIGINT;
    v_exercises BIGINT;
    v_reading BIGINT;
    v_review BIGINT;
    v_group BIGINT;
    v_empty BIGINT;
    v_no_show BIGINT;
    v_future BIGINT;
    v_consecutive BIGINT;
    v_cancelled BIGINT;
    v_historical BIGINT;
    v_shared_activity BIGINT;
    v_individual_activity BIGINT;
    v_historical_activity BIGINT;
    v_day DATE := (current_timestamp AT TIME ZONE 'Europe/Rome')::date;
    v_past TIMESTAMPTZ := ((v_day - 7) + TIME '15:00') AT TIME ZONE 'Europe/Rome';
    v_future_start TIMESTAMPTZ := ((v_day + 1) + TIME '15:00') AT TIME ZONE 'Europe/Rome';
BEGIN
    INSERT INTO users (first_name, last_name, email, password_hash, role)
    VALUES ('Laura', 'Verdi', 'pedagogist@example.com', '$argon2id$v=19$m=65536,t=3,p=4$kWqz/I2VOnzTqGGC0Guk6w$K9+05/k7XXzaY6PUwEy9ozC17kc2zSYG8mdejAEGWAk', 'pedagogist');
    INSERT INTO users (first_name, last_name, email, password_hash, role)
    VALUES ('Anna', 'Bianchi', 'anna@example.com', '$argon2id$v=19$m=65536,t=3,p=4$7mv8VHRrL6pCUCXUo1bTGg$Vu0zUeXzzJd0tgv2fPdmLRz6IIJ+xerKtc3HHtxZ3Us', 'educator')
    RETURNING id INTO v_anna;
    INSERT INTO users (first_name, last_name, email, password_hash, role)
    VALUES ('Luca', 'Neri', 'luca@example.com', '$argon2id$v=19$m=65536,t=3,p=4$6evoxflNjOZn2SR2wQSdnQ$VHxSgV1vaCtu/kNIfMkikb5lRIMxL+NurkFm5hQgvSw', 'educator')
    RETURNING id INTO v_luca;
    INSERT INTO users (first_name, last_name, email, password_hash, role, is_active, token_version, version)
    VALUES ('Davide', 'Blu', 'inactive@example.com', '$argon2id$v=19$m=65536,t=3,p=4$cUiE6D8cT9atD7S39B6Z1g$WEHB5UjCl9mDlZEhXV0YH4KUSnLnyehkaFVYNhrfcWc', 'educator', false, 1, 2)
    RETURNING id INTO v_former;

    INSERT INTO students (first_name, last_name, study_track, school_class, educator_id)
    VALUES ('Marco', 'Rossi', 'Liceo scientifico', '3A', v_anna) RETURNING id INTO v_marco;
    INSERT INTO students (first_name, last_name, study_track, school_class, educator_id)
    VALUES ('Giulia', 'Bianchi', 'Scuola secondaria di primo grado', '2B', v_anna) RETURNING id INTO v_giulia;
    INSERT INTO students (first_name, last_name, study_track, school_class, educator_id)
    VALUES ('Paolo', 'Verdi', 'Istituto tecnico', '1C', v_luca) RETURNING id INTO v_paolo;
    INSERT INTO students (first_name, last_name, study_track, school_class, educator_id, archived_at, version)
    VALUES ('Elena', 'Gialli', 'Liceo linguistico', '4A', v_former, now(), 2) RETURNING id INTO v_elena;

    INSERT INTO subjects (name) VALUES ('Matematica') RETURNING id INTO v_math;
    INSERT INTO subjects (name) VALUES ('Italiano') RETURNING id INTO v_italian;
    INSERT INTO subjects (name, is_active) VALUES ('Geografia', false) RETURNING id INTO v_geography;
    INSERT INTO subjects (name) VALUES ('Storia');
    INSERT INTO activity_types (name) VALUES ('Esercizi') RETURNING id INTO v_exercises;
    INSERT INTO activity_types (name) VALUES ('Lettura') RETURNING id INTO v_reading;
    INSERT INTO activity_types (name, is_active) VALUES ('Ripasso', false) RETURNING id INTO v_review;
    INSERT INTO activity_types (name) VALUES ('Scrittura');

    -- Completed group with shared and individual work.
    INSERT INTO appointments (educator_id, starts_at, ends_at, status, updated_by,
                              outcome_updated_by, outcome_updated_at, version)
    VALUES (v_anna, v_past, v_past + INTERVAL '60 minutes', 'completed', v_luca,
            v_anna, now(), 4) RETURNING id INTO v_group;
    INSERT INTO appointment_students (appointment_id, student_id, attendance)
    VALUES (v_group, v_marco, 'present'), (v_group, v_giulia, 'present');
    INSERT INTO sessions (appointment_id) VALUES (v_group);

    INSERT INTO activities (session_id, activity_type_id, subject_id, description, updated_by)
    VALUES (v_group, v_exercises, v_math, 'Esercizi condivisi sulle frazioni.', v_anna)
    RETURNING id INTO v_shared_activity;
    INSERT INTO activity_students (activity_id, session_id, student_id)
    VALUES (v_shared_activity, v_group, v_marco), (v_shared_activity, v_group, v_giulia);

    INSERT INTO activities (session_id, activity_type_id, subject_id, description, updated_by)
    VALUES (v_group, v_reading, v_italian, 'Lettura e comprensione individuale.', v_luca)
    RETURNING id INTO v_individual_activity;
    INSERT INTO activity_students (activity_id, session_id, student_id)
    VALUES (v_individual_activity, v_group, v_giulia);

    -- Completed encounter with one present, one absent and an empty session.
    INSERT INTO appointments (educator_id, starts_at, ends_at, status, updated_by,
                              outcome_updated_by, outcome_updated_at, version)
    VALUES (v_anna, v_past + INTERVAL '1 day', v_past + INTERVAL '1 day 35 minutes',
            'completed', v_anna, v_anna, now(), 2) RETURNING id INTO v_empty;
    INSERT INTO appointment_students (appointment_id, student_id, attendance)
    VALUES (v_empty, v_marco, 'present'), (v_empty, v_paolo, 'absent');
    INSERT INTO sessions (appointment_id) VALUES (v_empty);

    -- Everyone absent: no pedagogical session.
    INSERT INTO appointments (educator_id, starts_at, ends_at, status, updated_by,
                              outcome_updated_by, outcome_updated_at, version)
    VALUES (v_luca, v_past + INTERVAL '2 days', v_past + INTERVAL '2 days 17 minutes',
            'no_show', v_luca, v_luca, now(), 2) RETURNING id INTO v_no_show;
    INSERT INTO appointment_students (appointment_id, student_id, attendance)
    VALUES (v_no_show, v_giulia, 'absent');

    -- Future group and consecutive appointment for one of its students.
    INSERT INTO appointments (educator_id, starts_at, ends_at, updated_by)
    VALUES (v_anna, v_future_start, v_future_start + INTERVAL '60 minutes', v_anna)
    RETURNING id INTO v_future;
    INSERT INTO appointment_students (appointment_id, student_id)
    VALUES (v_future, v_marco), (v_future, v_giulia);

    INSERT INTO appointments (educator_id, starts_at, ends_at, updated_by)
    VALUES (v_luca, v_future_start + INTERVAL '60 minutes',
            v_future_start + INTERVAL '110 minutes', v_luca) RETURNING id INTO v_consecutive;
    INSERT INTO appointment_students (appointment_id, student_id)
    VALUES (v_consecutive, v_giulia), (v_consecutive, v_paolo);

    -- Cancelled appointment may overlap; attendance stays unknown.
    INSERT INTO appointments (educator_id, starts_at, ends_at, status, cancelled_at, updated_by, version)
    VALUES (v_anna, v_future_start + INTERVAL '30 minutes',
            v_future_start + INTERVAL '60 minutes', 'cancelled', now(), v_anna, 2)
    RETURNING id INTO v_cancelled;
    INSERT INTO appointment_students (appointment_id, student_id)
    VALUES (v_cancelled, v_marco);

    -- History survives educator/catalog deactivation and student archival.
    INSERT INTO appointments (educator_id, starts_at, ends_at, status, updated_by,
                              outcome_updated_by, outcome_updated_at, version)
    VALUES (v_former, v_past - INTERVAL '3 days', v_past - INTERVAL '3 days' + INTERVAL '45 minutes',
            'completed', v_anna, v_anna, now(), 3) RETURNING id INTO v_historical;
    INSERT INTO appointment_students (appointment_id, student_id, attendance)
    VALUES (v_historical, v_elena, 'present');
    INSERT INTO sessions (appointment_id) VALUES (v_historical);
    INSERT INTO activities (session_id, activity_type_id, subject_id, description, updated_by)
    VALUES (v_historical, v_review, v_geography, 'Ripasso dei continenti: esempio storico.', v_anna)
    RETURNING id INTO v_historical_activity;
    INSERT INTO activity_students (activity_id, session_id, student_id)
    VALUES (v_historical_activity, v_historical, v_elena);

    UPDATE subjects SET first_used_at = now(), updated_at = now(),
        version = CASE WHEN is_active THEN 2 ELSE 3 END
    WHERE id IN (v_math, v_italian, v_geography);
    UPDATE activity_types SET first_used_at = now(), updated_at = now(),
        version = CASE WHEN is_active THEN 2 ELSE 3 END
    WHERE id IN (v_exercises, v_reading, v_review);

    -- documents, document_students and auth_sessions deliberately remain empty.
    -- No nonexistent PDF files or active authentication sessions are seeded.
END
$demo$;

COMMIT;
