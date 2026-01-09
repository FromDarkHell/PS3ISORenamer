#!/usr/bin/env python3
"""
PS3 ISO Renamer
Scans a folder of PS3 ISOs and renames them using their Game IDs & shortened name
"""

import os
import re
import subprocess
import sys
from pathlib import Path
import sfb
import argparse
import logging
from tqdm import tqdm
import tempfile

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def init_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input_folder", type=str, help="Folder containing PS3 ISOs to scan"
    )

    parser.add_argument(
        "--zip-exe-path", type=str, help="File path to the 7-zip exe", default="7z"
    )

    return parser.parse_args()


def process_iso(iso_path: str, zip_exe_path: str):
    """Process a single ISO file"""
    logger.info(f"Processing ISO: {iso_path}")

    contents: bytes = None

    # Create temp directory for extraction
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Use 7z.exe to extract PS3_DISC.SFB
            result = subprocess.run(
                [
                    zip_exe_path,
                    "e",
                    "-tiso",
                    iso_path,
                    "PS3_DISC.SFB",
                    f"-o{temp_dir}",
                    "-y",
                ],
                capture_output=True,
                text=True,
                check=True,
            )

            # Read the extracted file
            sfb_path = os.path.join(temp_dir, "PS3_DISC.SFB")

            if os.path.exists(sfb_path):
                with open(sfb_path, "rb") as f:
                    contents = f.read()
            else:
                logger.error(f"Failed to extract SFB from: {iso_path}")
                return

        except subprocess.CalledProcessError as e:
            logger.error(f"7z extraction failed: {e.stderr}")
            return
        except FileNotFoundError:
            logger.error(
                "7z.exe not found in PATH. Please install 7-Zip and add it to your PATH."
            )
            return

    sfb_file = sfb.SFB.load(contents)

    # Returns a string similar to "BLUS-30289"
    title_id = sfb_file.get_string(sfb_file.title)

    short_name = re.sub(
        r"\s+", " ", re.sub(r"\s*\([^)]*\)", "", os.path.basename(iso_path))
    )

    ntfs_safe = os.path.splitext(re.sub(r'[<>:"/\\|?*]', "", short_name).rstrip(". "))[
        0
    ]

    new_name = f"{ntfs_safe} [{title_id}].iso"
    new_path = os.path.join(os.path.dirname(iso_path), new_name)

    logger.info(
        f"`{os.path.basename(iso_path)}` -> `{os.path.basename(new_path)}` // {new_path=}"
    )

    os.rename(iso_path, new_path)


if __name__ == "__main__":
    args = init_args()
    input_folder = Path(args.input_folder)

    if not input_folder.exists() or not input_folder.is_dir():
        print(f"Error: {input_folder} is not a valid directory")
        sys.exit(1)

    # Scan for ISOs without [BLUS-XXXXX] pattern
    # See: https://www.psdevwiki.com/ps3/PARAM.SFO#TITLE_ID for the full specification
    pattern = re.compile(r"\[[BPSUVX][CL][ACEHJKPU][BCDMSTVXZ]-\d{5}\]")

    for iso_file in tqdm(input_folder.glob("*.iso")):
        if not pattern.search(iso_file.name):
            process_iso(iso_file, args.zip_exe_path)
