"""Fluent session helpers for Experiment 02 (one GUI session, many short command scripts).

Fluent works in an ASCII-only folder (RUN) because solver paths with Korean characters
broke MAPDL in Experiment 01; results are copied back to the project folder afterwards.

Usage: python fl_session.py start [processors] [dimension] | stop | status
"""
import glob
import os
import shutil
import sys

RUN = os.path.join(os.path.expanduser("~"), "ansys-work", "exp02_run")
SESSION_DIR = os.path.join(RUN, "session")
SERVER_INFO = os.path.join(SESSION_DIR, "server_info.txt")  # holds a password: never print it
os.environ.setdefault("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\ANSYS Student\v261")
os.environ["SERVER_INFO_DIR"] = SESSION_DIR

import ansys.fluent.core as pyfluent  # noqa: E402


def connect(cleanup_on_exit=False):
    if not os.path.exists(SERVER_INFO):
        raise SystemExit("No Fluent session. Start one with: python fl_session.py start")
    return pyfluent.connect_to_fluent(server_info_file_name=SERVER_INFO, cleanup_on_exit=cleanup_on_exit)


def is_alive():
    try:
        return connect().is_active()
    except (Exception, SystemExit):
        return False


def start(processors=2, dimension=2):
    os.makedirs(SESSION_DIR, exist_ok=True)
    before = set(glob.glob(os.path.join(SESSION_DIR, "serverinfo-*.txt")))
    solver = pyfluent.launch_fluent(product_version="26.1.0", dimension=dimension, precision="double",
                                    processor_count=processors, mode="solver", ui_mode="gui",
                                    cwd=SESSION_DIR, cleanup_on_exit=False, start_watchdog=False)
    new = set(glob.glob(os.path.join(SESSION_DIR, "serverinfo-*.txt"))) - before
    if len(new) == 1:
        shutil.copyfile(new.pop(), SERVER_INFO)
    else:
        print("WARNING: server-info file not found; later commands cannot attach.")
    return solver


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "start":
        if is_alive():
            print("Fluent session already running; reusing it.")
        else:
            start(int(sys.argv[2]) if len(sys.argv) > 2 else 2,
                  int(sys.argv[3]) if len(sys.argv) > 3 else 2)
            print("Fluent GUI started.")
    elif cmd == "stop":
        if is_alive():
            connect(cleanup_on_exit=True).exit()
            print("Fluent closed.")
        else:
            print("No live session.")
    else:
        print("alive" if is_alive() else "not running")
