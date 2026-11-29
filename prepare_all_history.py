# Activity 1: Import the tools needed to read JSON files and work with paths.
import json
from pathlib import Path


# Activity 2: Identify the raw-data folder and the prepared-data folder.
raw_folder = Path("Data") / "Raw"
prepared_folder = Path("Data") / "Prepared"


# Activity 3: Create the prepared-data folder if it does not already exist.
prepared_folder.mkdir(parents=True, exist_ok=True)


# Activity 4: Find and sort every Spotify history JSON file in Data/Raw.
raw_files = sorted(raw_folder.glob("Streaming_History_*.json"))


# Activity 5: Define the important fields that every Spotify record must contain.
required_fields = {
    "ts",
    "ms_played",
    "shuffle",
    "skipped",
    "offline",
    "incognito_mode",
}


# Activity 6: Stop the program with a clear error if no raw files were found.
if not raw_files:
    raise FileNotFoundError(
        "No Spotify history files were found in Data/Raw."
    )


# Activity 7: Create counters for the total number of raw and prepared records.
total_raw_records = 0
total_prepared_records = 0


# Activity 8: Process each raw Spotify JSON file individually.
for raw_file in raw_files:

    # Open the current JSON file and convert its contents into Python data.
    with raw_file.open("r", encoding="utf-8") as file:
        raw_records = json.load(file)

    # Confirm that the JSON file contains a list of listening records.
    if not isinstance(raw_records, list):
        raise ValueError(
            f"{raw_file.name} does not contain a JSON list."
        )

    # Create an empty list for the cleaned records from the current file.
    prepared_records = []


    # Activity 9: Validate and prepare each individual listening record.
    for position, record in enumerate(raw_records, start=1):

        # Confirm that the current record is a JSON object.
        if not isinstance(record, dict):
            raise ValueError(
                f"Record {position} in {raw_file.name} "
                f"is not a JSON object."
            )

        # Check whether any required fields are missing.
        missing_fields = required_fields - record.keys()

        if missing_fields:
            raise ValueError(
                f"Record {position} in {raw_file.name} is missing: "
                f"{sorted(missing_fields)}"
            )


        # Activity 10: Copy the record while removing the private IP address.
        prepared_record = {
            key: value
            for key, value in record.items()
            if key != "ip_addr"
        }


        # Activity 11: Add the original filename so the record remains traceable.
        prepared_record["source_file"] = raw_file.name

        # Add the completed record to the prepared-record list.
        prepared_records.append(prepared_record)


    # Activity 12: Decide the name and location of the prepared JSON file.
    prepared_file = prepared_folder / f"prepared_{raw_file.name}"


    # Activity 13: Save the prepared records as a new JSON file.
    with prepared_file.open("w", encoding="utf-8") as file:
        json.dump(
            prepared_records,
            file,
            ensure_ascii=False,
            indent=2,
        )


    # Activity 14: Add this file's record counts to the combined totals.
    total_raw_records += len(raw_records)
    total_prepared_records += len(prepared_records)


    # Activity 15: Reopen the saved file to confirm it was saved correctly.
    with prepared_file.open("r", encoding="utf-8") as file:
        saved_records = json.load(file)


    # Activity 16: Count any IP-address fields that accidentally remain.
    ip_address_fields = sum(
        "ip_addr" in record
        for record in saved_records
    )


    # Activity 17: Count records containing an incorrect source filename.
    source_file_errors = sum(
        record.get("source_file") != raw_file.name
        for record in saved_records
    )


    # Activity 18: Stop the program if records were lost while saving.
    if len(saved_records) != len(raw_records):
        raise ValueError(
            f"Record count mismatch in {prepared_file.name}."
        )


    # Activity 19: Stop the program if an IP address remains.
    if ip_address_fields != 0:
        raise ValueError(
            f"IP addresses remain in {prepared_file.name}."
        )


    # Activity 20: Stop the program if a source filename is incorrect.
    if source_file_errors != 0:
        raise ValueError(
            f"Source-file errors found in {prepared_file.name}."
        )


    # Activity 21: Print a success message for the file just processed.
    print(
        f"Prepared {raw_file.name}: "
        f"{len(saved_records)} records saved successfully."
    )


# Activity 22: Print the final results after every file has been processed.
print()
print(f"Raw files processed: {len(raw_files)}")
print(f"Total raw records: {total_raw_records}")
print(f"Total prepared records: {total_prepared_records}")
print(
    "All record counts match:",
    total_raw_records == total_prepared_records,
)