#!/usr/bin/env python3
"""
gdrive_extractor.py — Recursively extract file URLs from a public Google Drive folder.

Usage:
    python3 gdrive_extractor.py <folder_id_or_url> [--format csv|json] [--output file.csv]

Requirements:
    pip3 install -r requirements.txt

Setup:
    Set your Google API key as an environment variable:
        export GOOGLE_API_KEY="your_key_here"
    Or pass it directly: --api-key "your_key_here"
"""

import argparse
import csv
import json
import os
import re
import sys

from googleapiclient.discovery import build

FOLDER_MIME = "application/vnd.google-apps.folder"


def parse_folder_id(folder_id_or_url: str) -> str:
    match = re.search(r"/folders/([a-zA-Z0-9_-]+)", folder_id_or_url)
    if match:
        return match.group(1)
    match = re.search(r"[?&]id=([a-zA-Z0-9_-]+)", folder_id_or_url)
    if match:
        return match.group(1)
    return folder_id_or_url.strip()


def list_files_recursive(service, folder_id: str, path: str = ""):
    page_token = None
    while True:
        response = (
            service.files()
            .list(
                q=f"'{folder_id}' in parents and trashed=false",
                fields="nextPageToken, files(id, name, mimeType, webViewLink)",
                pageSize=1000,
                pageToken=page_token,
            )
            .execute()
        )
        for item in response.get("files", []):
            item_path = f"{path}/{item['name']}" if path else item["name"]
            if item["mimeType"] == FOLDER_MIME:
                yield from list_files_recursive(service, item["id"], item_path)
            else:
                yield {
                    "name": item["name"],
                    "path": item_path,
                    "url": item.get("webViewLink", ""),
                }
        page_token = response.get("nextPageToken")
        if not page_token:
            break


def write_csv(files, output):
    writer = csv.DictWriter(output, fieldnames=["name", "path", "url"])
    writer.writeheader()
    for f in files:
        writer.writerow(f)


def write_json(files, output):
    json.dump(list(files), output, indent=2)
    output.write("\n")


def main():
    parser = argparse.ArgumentParser(
        description="Recursively extract file URLs from a public Google Drive folder."
    )
    parser.add_argument(
        "folder",
        help="Google Drive folder ID or URL",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("GOOGLE_API_KEY"),
        help="Google API key (or set GOOGLE_API_KEY env var)",
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format (default: csv)",
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path (default: stdout)",
    )
    args = parser.parse_args()

    if not args.api_key:
        sys.exit(
            "Error: Google API key required.\n"
            "Set it with: export GOOGLE_API_KEY='your_key'\n"
            "Or pass it with: --api-key 'your_key'\n\n"
            "Get a free key at: https://console.cloud.google.com/apis/credentials"
        )

    folder_id = parse_folder_id(args.folder)
    print(f"Traversing folder {folder_id}...", file=sys.stderr)

    service = build("drive", "v3", developerKey=args.api_key)
    files = list_files_recursive(service, folder_id)

    if args.output:
        with open(args.output, "w", newline="", encoding="utf-8") as f:
            if args.format == "json":
                write_json(files, f)
            else:
                write_csv(files, f)
        print(f"Done. Results written to: {args.output}", file=sys.stderr)
    else:
        if args.format == "json":
            write_json(files, sys.stdout)
        else:
            write_csv(files, sys.stdout)


if __name__ == "__main__":
    main()
