
from pprint import pprint

from src.drive_sync import sync_drive


def run_drive_sync_check():
    result = sync_drive()

    pprint(result)


if __name__ == "__main__":
    run_drive_sync_check()
