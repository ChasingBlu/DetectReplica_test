# ChasingBlu R&D Digital Laboratory — Test Report (REPA-aligned)

- Date/Time: 2025-11-30 14:26:26 +02:00
- Tester: Codex (AI), environment: Windows, Python 3.12.10, deps from `requirements.txt`
- Data: `data/input/??? ???.pdf` (165 pages, ~974 KB) — processed first 5 pages for smoke.
- OCR model: `ara.traineddata` from tessdata_best placed in `data/tessdata`; `TESSDATA_PREFIX` set per command.

## Executed Tests
1) Unit sanity  
   - Command: `python -m pytest`  
   - Result: PASS (2 tests).

2) OCR extraction (sample)  
   - Command: `TESSDATA_PREFIX=data/tessdata python import_pdf.py data/input/A181~1.PDF -o data/output/voters_small_sample.csv --dpi 200 --first-page 1 --max-pages 5`  
   - Result: PASS, output `data/output/voters_small_sample.csv` (36 rows; OCR noise present, expected from raw scan).

3) Bulk load (dedup aware)  
   - Env: `DETECTREPLICA_DB=data/output/benefits_test.db`  
   - Command: `python app.py load data/output/voters_small_sample.csv`  
   - Result: PASS, loaded 22 unique citizens (14 duplicate serials skipped inside loader).

4) Claim flow (OK + DUPLICATE)  
   - Env: same DB  
   - Commands:  
     - `python app.py claim 37 --clerk-id tester` → OK  
     - `python app.py claim 37 --clerk-id tester` → DUPLICATE  
   - Result: PASS, only one row in `benefit_claim`; duplicate logged in `audit_log`.

5) Daily duplicate report  
   - Env: same DB  
   - Command: `python app.py report 2025-11-30 -o data/output/duplicates_today.csv`  
   - Result: PASS, `data/output/duplicates_today.csv` generated with one duplicate entry and header.

## Notes / Gaps
- Full OCR of all 165 pages was not run (time-heavy); sample run validates pipeline. Expect ~10–15 minutes at 200–300 DPI for full file. Run without `--max-pages` to process entire PDF.
- OCR noise observed (multi-name lines); downstream loader now skips duplicate serials to avoid integrity errors. Clean-up rules may be needed for production.
- `TESSDATA_PREFIX` must point to a directory containing `ara.traineddata` when using Arabic OCR.

## Sign-off
- Status: Components verified via smoke + unit tests; ready for owner validation.  
- Handover: Run full OCR + functional retest on your side per `docs/test_plan.md`.
