# The Spotify Project

Purpose for this project was to practice Python, SQL and Power BI. The data comes from Spotify itself. Below is the technical description of the project. From inspecting and preparing using Python, to loading and designing the star schema in a mysql database to data vizualisation in Power BI.

Tools Used:
 - Python - inspected and prepared the Spotify JSON files and loaded them into MySQL.
 - MySQL — stored the listening data and supported SQL validation and data modeling.
 - Power BI — built the interactive listening dashboard.
 - VS Code — my editor for working with Python and SQL.
 - Codex — helped me write and learn Python, troubleshoot errors, and organize the code for GitHub.

## 1. Inspecting the first JSON file

I started with one file from 2009. Before importing the whole export, I wanted to make sure the file opened correctly and understand what Spotify recorded for each listening event. I checked the fields, timestamps, playback durations, and exact duplicates.

The file contained **77 listening events**, with **no invalid timestamps and no exact duplicates**. Two events had zero milliseconds played. I kept them as recorded and treated listening duration separately when analyzing the data.

```python
distinct = {json.dumps(row, sort_keys=True) for row in records}
print("Exact duplicate records:", len(records) - len(distinct))
```

The first line represents each record as JSON with its fields in a consistent order, then keeps one copy of each distinct record. The second line subtracts the number of distinct records from the original count to see how many were repeated.

[Full Python inspection script](inspect_history.py)

## 2. Preparing the pilot and the full export

Once the pilot made sense, I applied the same preparation to the original full export. I removed the IP address from each prepared record and added the source filename so I could trace a row back to its export file. The script reopens each prepared file to check the row count, filenames, and removal of the IP field.

The original full export contained 549,240 events across 52 files. The prepared files had the same total.
I also downloaded updated data into my dataset after the original download and load. The total events ended in 556 870 events.

```python
clean_row = {field: value for field, value in row.items() if field != "ip_addr"}
clean_row["source_file"] = raw_path.name
```

The first line copies every field except `ip_addr`. The second adds the filename to the copy so I can reconcile counts by source later.

[Full Python preparation script](prepare_all_history.py)

## 3. Designing the MySQL database

The main table, `streaming_history`, stores one row per listening event. I gave each event its own `event_id` because the same track URI can appear every time I play that song. In the track dimension, that same URI identifies one track.

I used separate dimensions for **tracks, podcast/video episodes, and dates**. When a track or episode had different names across events, I took the latest observed metadata for its URI. I kept the event timestamps in UTC and used the Helsinki calendar date for reporting, so plays around midnight land on the right local day.

[MySQL table definitions](01_create_schema.sql) · [SQL that populates the dimensions](02_populate_dimensions.sql)

## 4. Loading and checking the data in MySQL

I loaded the **77-event pilot** first and checked that the database count matched. Once that worked, I used the same approach for the full export. The loader inserts events in batches and commits each file after verifying its row count in MySQL. On the full run, it skips a source already present with the expected count. That check assumes the contents of each source file stay the same.

I checked the database total against the Python total, then checked counts by source file and looked for track, episode, and date records that should have matched their dimensions but didn't.

Checking by file gave me a way to narrow down where a mismatch came from if the totals differed.

No missmatches were found. The total in database matched the Python Total. 

[Full Python loading script](load_history.py) · [SQL validation checks](sql/03_validate_load.sql)

The resulting model fed **My Listening Journey**, a Power BI dashboard that lets me explore the songs and artists that defined each chapter of my life. The export and credentials stay local.
