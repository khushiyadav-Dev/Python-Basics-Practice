# ETL: CSV to Clean JSON

CSV sales data ko validate karke clean JSON banata hai. Kharab rows reject hoti hain
(line number ke saath), aur output mein clean records + summary + error report aata hai.

## Run

    python Day39_challenge.py --input sales.csv --out clean.json
    python Day39_challenge.py --input sales.csv --dry-run
    python Day39_challenge.py --input sales.csv --strict

## Rules

- required columns: order_id, date, product, quantity, unit_price
- quantity 1 se 1000 tak, unit_price 0 ya usse zyada
- date YYYY-MM-DD format mein
- duplicate order_id reject hota hai
- --strict: ek bhi kharab row ho to exit code 1 (aur output file nahi banti)

## Tests

    python Day39_challenge.py

20 tests: validation, duplicates, summary, CLI exit codes.

## Design

- ETL alag functions mein: read_csv -> validate_row -> transform -> summarize -> build_report
- har row ka nateeja: CleanRow ya RowError (line number ke saath)
- output mein records + summary + errors teeno (audit trail ke liye)
