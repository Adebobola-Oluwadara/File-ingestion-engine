"""Simple file ingestion engine.
Scans a directory, collects file metadata, detects new/modified/deleted files,
and maintains a CSV-based state log. """

from pathlib import Path
import csv
from datetime import datetime

root = Path("Documents/OLUWADARA")
save_file_log = Path(f"{root}/Data engineering/data_ingestion").joinpath('file-log.csv')

def is_empty(path:Path):
    """checks if files are empty"""
    try:
        return path.stat().st_size == 0
    except (FileNotFoundError, PermissionError, OSError) as e:
        print(f"Could not stat {path}: {e}")
        # Treat as "skip"
        return True

def old_records(file_log: Path):
    """
    Reads and store the existing file log 
    Returns a list of each dict row
    """
    old_data = []
    try:
        with open(file_log, newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                old_data.append(row)
    except FileNotFoundError:
        print("No existing file-log found (first run).")
    except PermissionError as e:
        print(f"Permission denied reading file log {file_log}: {e}")
    except OSError as e:
        print(f"OS error reading file log {file_log}: {e}")

    print(f"Existing rows = {len(old_data)}")
    return old_data

def is_new_record(metadata: list, old_records: list):
    """
    Returns only new or modified records from metadata compared to old_records.
    """
    new_records = []

    # Convert old_records to a lookup dict keyed by filepath
    try:
        old_lookup = {row['filepath']: row for row in old_records}
    except KeyError as e:
        print(f"Old records missing expected key: {e}")
        old_lookup = {}

    for item in metadata:
        try:
            filepath = item['filepath']
        except KeyError as e:
            print(f"Metadata item missing expected key: {e}. Item={item}")
            continue

        old_file = old_lookup.get(filepath)
        if not old_file:
            # File path not in old snapshot → truly new
            new_records.append(item)
        else:
            try:
                # Check if file_size or modified_date changed
                old_size = float(old_file['file_size'])
                old_mtime = float(old_file['modified_date'])
                new_size = float(item['file_size'])
                new_mtime = float(item['modified_date'])
            except KeyError as e:
                print(f"Missing expected key during compare: {e}. filepath={filepath}")
                continue
            except ValueError as e:
                print(f"Bad numeric value during compare for {filepath}: {e}")
                continue

            if old_size != new_size or old_mtime != new_mtime:
                # File exists but changed → modified
                new_records.append(item)

    return new_records


def item_status(old_records:list, metadata:list):
    """Updates the status of items in metadata or existing records
    status -> new, modified or deleted
    """
    # convert list of dicts to dict keyed by filepath
    try:
        old_lookup = {row["filepath"]: row for row in old_records}
    except KeyError as e:
        print(f"Old records missing expected key: {e}")
        old_lookup = {}

    for data in metadata:
        try:
            filepath = data['filepath']
        except KeyError as e:
            print(f"Metadata item missing expected key: {e}. Item={data}")
            continue

        old_file = old_lookup.get(filepath)

        if filepath not in old_lookup:
            data['status'] = "new"
        else:
            try:
                if float(old_file["file_size"]) != float(data["file_size"]) or float(old_file["modified_date"]) != float(data["modified_date"]):
                    data['status'] = "modified"
                else:
                    data['status'] = "unchanged"
            except KeyError as e:
                print(f"Missing expected key during status compare: {e}. filepath={filepath}")
                continue
            except ValueError as e:
                print(f"Bad numeric value during status compare for {filepath}: {e}")
                continue

    try:
        current_paths = {d['filepath'] for d in metadata}
    except KeyError as e:
        print(f"Metadata missing filepath during deletion check: {e}")
        current_paths = set()

    for filepath, old_file in old_lookup.items():
        if filepath not in current_paths:
            metadata.append({
                "filepath": filepath,
                "file_size": old_file.get("file_size", ""),
                "modified_date": old_file.get("modified_date", ""),
                "status": "deleted",
                "time": datetime.now().isoformat(sep=" ", timespec='minutes')
            })
    return metadata

def metadata(root: Path):
    """collects all items in root directory not filtered out"""
    all_metadata = []

    try:
        iterator = root.rglob("*")
    except (FileNotFoundError, PermissionError, OSError) as e:
        print(f"Could not scan root {root}: {e}")
        return all_metadata

    for path in iterator:
        try:
            if path.is_dir() and "Data engineering" in path.parts:
                continue
        except (PermissionError, OSError) as e:
            print(f"Could not inspect path {path}: {e}")
            continue

        files = [path]

        for file in files:
            if is_empty(path):
                print(f"{path} is empty")
                continue

            try:
                if file.suffix == ".py":
                    print("Skipping python files")
                    continue

                if file.name == "file-log.csv":
                    print("skipping file log")
                    continue

                file_metadata = {
                    "filepath": file.as_posix(),
                    "file_size": float(file.stat().st_size),
                    "modified_date": file.stat().st_mtime,
                    "status": "",
                    "time": datetime.now().isoformat(sep=" ", timespec='minutes')
                }
                all_metadata.append(file_metadata)

            except (FileNotFoundError, PermissionError, OSError) as e:
                print(f"Could not read metadata for {file}: {e}")
                continue
            except ValueError as e:
                print(f"Bad value while building metadata for {file}: {e}")
                continue

    return all_metadata


# main application
try:
    metadata = metadata(root)
except Exception as e:
    print(f"Unexpected failure building metadata: {e}")
    raise

try:
    current_snapshot = item_status(old_records(save_file_log), metadata)
except Exception as e:
    print(f"Unexpected failure computing status: {e}")
    raise

try:
    new_records = is_new_record(current_snapshot, old_records(save_file_log))
except Exception as e:
    print(f"Unexpected failure computing new/modified records: {e}")
    raise

# create file log and append items if it doesn't exisit
try:
    if not save_file_log.exists():
        print("File unavailable, creating...")
        fieldnames = metadata[0].keys()
        with open(save_file_log, mode="x", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(metadata)
            print(f"Appended {len(metadata)} rows")
    else:
        with open(save_file_log, newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames

        with open(save_file_log, mode="a", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            if new_records:
                writer.writerows(new_records)
                print(f"Appended {len(new_records)} rows")
                print(new_records)

except IndexError:
    print("No metadata collected, so cannot determine headers. Nothing written.")
except FileExistsError as e:
    print(f"File already exists when trying to create it: {e}")
except PermissionError as e:
    print(f"Permission error writing file log {save_file_log}: {e}")
    raise
except OSError as e:
    print(f"OS error writing file log {save_file_log}: {e}")
    raise
except Exception as e:
    print(f"Unexpected failure while writing file log: {e}")
    raise
