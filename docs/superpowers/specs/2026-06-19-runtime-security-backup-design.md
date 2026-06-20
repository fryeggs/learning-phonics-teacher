# Runtime Security And Data Recovery Design

## Authentication Secret

Production requires an explicit `SECRET_KEY` of at least 32 characters and fails fast when it is absent or weak. Development creates a stable random secret in the SQLite data directory with file mode `0600`. The file is ignored by Git and is expected to live inside the persistent Docker data volume.

No secret value is printed, returned by an API, included in logs, committed, or copied into documentation. Replacing the historical hard-coded key invalidates existing JWTs after the backend process restarts.

## Database Recovery

Backups use SQLite's online backup API instead of copying a live database file. Every backup is written to a timestamped destination, checked with `PRAGMA integrity_check`, and accompanied by non-sensitive metadata. Restore operates only while the application is stopped, verifies the candidate first, and creates a pre-restore backup.

Production Compose mounts the database directory as a persistent volume and mounts backups separately. Deployment cannot proceed until a backup and restore rehearsal succeeds against a disposable database.

