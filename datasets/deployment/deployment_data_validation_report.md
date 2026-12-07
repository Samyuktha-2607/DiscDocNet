# DiscDockNet Deployment Data Export & Validation Report

**Generated:** 2026-12-07 UTC
**Source Database:** `backend/discdocknet.db` *(read-only inspection; unmodified)*
**Source DB SHA-256 (pre- and post-export):** `f3fc3c5935dfae0792092e08b711c28a9abeec68c57f4ba8332048b318a177d4`
**Deployment Export File:** `datasets/deployment/discdocknet_deployment_export.json`
**Export JSON SHA-256:** `4807ffad0820b3752e78d720b65bc5eefd51f49d5c2fdb8a4d9acad4a8dc0c9c`

---

## 1. Original vs. Exported & Bootstrapped Table Counts

| Topological Order | SQLite Table | Original DB Count | Exported JSON Count | Fresh Bootstrap Run 1 (Inserted / Skipped) | Repeat Bootstrap Run 2 (Inserted / Skipped) | Pre-Seeded Bootstrap (Inserted / Skipped) | Exact Row Parity |
|---|---|---|---|---|---|---|---|
| 1 | `compounds` | `5` | `5` | `5 / 0` | `0 / 5` | `0 / 5` | **Match (`0` diffs)** |
| 2 | `proteins` | `14` | `14` | `14 / 0` | `0 / 14` | `0 / 14` | **Match (`0` diffs)** |
| 3 | `dataset_uploads` | `10` | `10` | `10 / 0` | `0 / 10` | `10 / 0` | **Match (`0` diffs)** |
| 4 | `compound_targets` | `4` | `4` | `4 / 0` | `0 / 4` | `4 / 0` | **Match (`0` diffs)** |
| 5 | `docking_results` | `25` | `25` | `25 / 0` | `0 / 25` | `25 / 0` | **Match (`0` diffs)** |
| 6 | `protein_interactions` | `69` | `69` | `69 / 0` | `0 / 69` | `69 / 0` | **Match (`0` diffs)** |
| 7 | `hub_genes` | `70` | `70` | `70 / 0` | `0 / 70` | `70 / 0` | **Match (`0` diffs)** |
| 8 | `go_results` | `2,709` | `2,709` | `2,709 / 0` | `0 / 2,709` | `2,709 / 0` | **Match (`0` diffs)** |
| 9 | `kegg_results` | `127` | `127` | `127 / 0` | `0 / 127` | `127 / 0` | **Match (`0` diffs)** |
| — | **Total** | **`3,033`** | **`3,033`** | **`3,033 / 0`** | **`0 / 3,033`** | **`3,014 / 19`** | **`0` mismatches** |

---

## 2. Integrity, Relationship & Idempotency Validation

1. **Row-by-Row Field Parity:** Every column of all `3,033` rows ordered by `id` in the freshly bootstrapped SQLite database matched `backend/discdocknet.db` (`ROW_MISMATCHES: 0`), preserving primary key `id` values, `compound_id`, `protein_id`, `dataset_upload_id`, SVG structures, timestamps, null `confidence_score` values on `compound_targets`, and numeric precision.
2. **Foreign Key & SQLite Integrity:**
   - `PRAGMA foreign_key_check`: `0` issues.
   - `PRAGMA integrity_check`: `ok`.
3. **Idempotency (No Duplicates):**
   - Re-running `python bootstrap_db.py` on the already populated test database inserted `0` rows and skipped all `3,033` existing records (`total_final == 3,033`).
4. **Pre-Seeded Compatibility:**
   - Running `bootstrap_db.py` on a fresh database already initialized with `seed_reference_data()` cleanly matched and skipped the `5` reference compounds and `14` reference proteins, then inserted the remaining `3,014` research records without duplicates (`total_final == 3,033`).
5. **Local Database Preservation:**
   - `backend/discdocknet.db` was opened exclusively in SQLite read-only URI mode (`?mode=ro`) during export and validation. Pre- and post-export SHA-256 digests are identical (`f3fc3c5935dfae0792092e08b711c28a9abeec68c57f4ba8332048b318a177d4`).

---

## 3. Deployment Bootstrap Usage (Reference Only)

Once deployment configuration is approved, a fresh target SQLite database can be populated from `backend/` using:

```bash
python bootstrap_db.py
```

Custom paths can also be specified without modifying source data:

```bash
python bootstrap_db.py --db-path /path/to/discdocknet.db --export-path ../datasets/deployment/discdocknet_deployment_export.json
```
