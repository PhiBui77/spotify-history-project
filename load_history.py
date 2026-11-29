# Activity 1: Import the tools needed for timestamps, passwords, JSON,
# file paths, and the MySQL connection.
from datetime import datetime
from getpass import getpass
import json
from pathlib import Path

import mysql.connector


# Activity 2: Locate this project and its prepared-data folder.
project_folder = Path(__file__).resolve().parent
prepared_folder = project_folder / "Data" / "Prepared"


# Activity 3: Find only the 52 standardized prepared files.
# The Python filename check is case-sensitive and excludes the old pilot file.
prepared_files = sorted(
    file
    for file in prepared_folder.glob("*.json")
    if file.name.startswith("prepared_Streaming_History_")
)


# Activity 4: Stop with a clear error if no prepared files were found.
if not prepared_files:
    raise FileNotFoundError(
        "No prepared Spotify files were found in Data/Prepared."
    )


# Activity 5: Define the MySQL command used to insert one listening event.
# Each %s is a placeholder for a value supplied by Python.
insert_sql = """
INSERT INTO streaming_history (
    ts,
    platform,
    ms_played,
    conn_country,
    master_metadata_track_name,
    master_metadata_album_artist_name,
    master_metadata_album_album_name,
    spotify_track_uri,
    episode_name,
    episode_show_name,
    spotify_episode_uri,
    audiobook_title,
    audiobook_uri,
    audiobook_chapter_uri,
    audiobook_chapter_title,
    reason_start,
    reason_end,
    shuffle,
    skipped,
    offline,
    offline_timestamp,
    incognito_mode,
    source_file
)
VALUES (
    %s, %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s, %s,
    %s, %s, %s, %s,
    %s, %s,
    %s, %s, %s, %s, %s,
    %s
)
"""


# Activity 6: Create empty connection variables and loading counters.
connection = None
cursor = None

total_prepared_records = 0
new_files_loaded = 0
existing_files_skipped = 0


# Activity 7: Ask for the password and connect to the Spotify MySQL database.
try:
    database_password = getpass("Enter your MySQL password: ")

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password=database_password,
        database="spotify_history",
    )

    cursor = connection.cursor()

    print("Connected to MySQL:", connection.is_connected())
    print("Prepared files found:", len(prepared_files))


    # Activity 8: Process one prepared JSON file at a time.
    for prepared_file in prepared_files:
        print()
        print("Checking:", prepared_file.name)


        # Activity 9: Open the current prepared file and read its records.
        with prepared_file.open("r", encoding="utf-8") as file:
            prepared_history = json.load(file)

        if not isinstance(prepared_history, list):
            raise ValueError(
                f"{prepared_file.name} does not contain a JSON list."
            )

        file_record_count = len(prepared_history)
        total_prepared_records += file_record_count

        expected_source_file = prepared_file.name.removeprefix(
            "prepared_"
        )


        # Activity 10: Confirm that IP addresses are not present.
        ip_address_fields = sum(
            "ip_addr" in record
            for record in prepared_history
        )

        if ip_address_fields != 0:
            raise ValueError(
                f"IP addresses were found in {prepared_file.name}."
            )


        # Activity 11: Confirm every record has the correct source filename.
        source_file_errors = sum(
            record.get("source_file") != expected_source_file
            for record in prepared_history
        )

        if source_file_errors != 0:
            raise ValueError(
                f"Source-file errors were found in "
                f"{prepared_file.name}."
            )


        # Activity 12: Check whether this file is already in MySQL.
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM streaming_history
            WHERE source_file = %s
            """,
            (expected_source_file,),
        )

        existing_source_count = cursor.fetchone()[0]


        # Activity 13: Skip a file when all its records are already loaded.
        if existing_source_count == file_record_count:
            existing_files_skipped += 1

            print(
                "Already loaded — skipping:",
                expected_source_file,
            )

            continue


        # Activity 14: Stop if only part of a file is already in MySQL.
        # This protects the database from producing incomplete duplicates.
        if existing_source_count != 0:
            raise RuntimeError(
                f"{expected_source_file} is only partially loaded. "
                f"MySQL contains {existing_source_count} records, "
                f"but the file contains {file_record_count}."
            )


        # Activity 15: Convert the JSON records into rows for MySQL.
        rows_to_insert = []

        for record in prepared_history:
            mysql_timestamp = datetime.fromisoformat(
                record["ts"].replace("Z", "+00:00")
            ).replace(tzinfo=None)

            database_row = (
                mysql_timestamp,
                record.get("platform"),
                record.get("ms_played"),
                record.get("conn_country"),
                record.get("master_metadata_track_name"),
                record.get("master_metadata_album_artist_name"),
                record.get("master_metadata_album_album_name"),
                record.get("spotify_track_uri"),
                record.get("episode_name"),
                record.get("episode_show_name"),
                record.get("spotify_episode_uri"),
                record.get("audiobook_title"),
                record.get("audiobook_uri"),
                record.get("audiobook_chapter_uri"),
                record.get("audiobook_chapter_title"),
                record.get("reason_start"),
                record.get("reason_end"),
                record.get("shuffle"),
                record.get("skipped"),
                record.get("offline"),
                record.get("offline_timestamp"),
                record.get("incognito_mode"),
                record.get("source_file"),
            )

            rows_to_insert.append(database_row)


        # Activity 16: Insert the records in batches of 1,000.
        # Smaller batches use less memory and are safer for MySQL.
        batch_size = 1000

        print(
            f"Loading {file_record_count} records from "
            f"{expected_source_file}..."
        )

        for start_position in range(
            0,
            len(rows_to_insert),
            batch_size,
        ):
            batch = rows_to_insert[
                start_position:start_position + batch_size
            ]

            cursor.executemany(insert_sql, batch)


        # Activity 17: Validate the file's MySQL count before saving it.
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM streaming_history
            WHERE source_file = %s
            """,
            (expected_source_file,),
        )

        loaded_source_count = cursor.fetchone()[0]

        if loaded_source_count != file_record_count:
            raise RuntimeError(
                f"The MySQL count for {expected_source_file} "
                f"does not match its prepared-file count."
            )


        # Activity 18: Permanently save the successfully validated file.
        connection.commit()
        new_files_loaded += 1

        print(
            f"Loaded successfully: {expected_source_file} "
            f"({loaded_source_count} records)"
        )


    # Activity 19: Compare the complete prepared total with the MySQL total.
    cursor.execute(
        "SELECT COUNT(*) FROM streaming_history"
    )

    total_database_records = cursor.fetchone()[0]

    all_counts_match = (
        total_database_records == total_prepared_records
    )


    # Activity 20: Print the final loading and validation results.
    print()
    print("Prepared files checked:", len(prepared_files))
    print("New files loaded:", new_files_loaded)
    print("Existing files skipped:", existing_files_skipped)
    print("Total prepared records:", total_prepared_records)
    print("Total MySQL records:", total_database_records)
    print("All record counts match:", all_counts_match)

    if not all_counts_match:
        raise RuntimeError(
            "The final MySQL count does not match "
            "the prepared-data count."
        )


# Activity 21: Undo the current unfinished file if an error occurs.
except (
    mysql.connector.Error,
    RuntimeError,
    KeyError,
    TypeError,
    ValueError,
    OSError,
) as error:
    if connection is not None and connection.is_connected():
        connection.rollback()
        print("Current unfinished file rolled back.")

    print("Load failed:", error)


# Activity 22: Always close the cursor and database connection safely.
finally:
    if cursor is not None:
        cursor.close()
        print("Cursor closed safely.")

    if connection is not None and connection.is_connected():
        connection.close()
        print("Connection closed safely.")