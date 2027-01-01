import os
import sys
from pathlib import Path

# --------------------------------------------------
# Logs
# --------------------------------------------------

if (
    getattr(sys, "frozen", False)
    or sys.stdout is None
    or sys.stderr is None
):

    log_dir = (
        Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        / "ABC-Atlas-ROI-Selector"
        / "logs"
    )

    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = open(
        log_dir / f"launcher-{os.getpid()}.log",
        "a",
        encoding="utf-8",
        buffering=1
    )

    sys.stdout = log_file
    sys.stderr = log_file

    sys.__stdout__ = log_file
    sys.__stderr__ = log_file

    sys.stdin = open(os.devnull, "r")
    sys.__stdin__ = sys.stdin

# --------------------------------------------------
# Run Jupyter kernel internally
# --------------------------------------------------

print("Startup arguments:", sys.argv, flush=True)

if getattr(sys, "frozen", False):

    if sys.argv[1:3] == ["-m", "ipykernel_launcher"]:

        from ipykernel.kernelapp import IPKernelApp

        IPKernelApp.launch_instance(argv=sys.argv[3:])

        sys.exit(0)

# Other imports
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
from datetime import datetime

from ccf_roi_selector.sharing import (
    export_user_data,
    import_user_data,
)


REPO_ROOT = Path(__file__).resolve().parent
NOTEBOOKS_DIR = REPO_ROOT / "notebooks"

running_processes = []


# --------------------------------------------------
# Add kernel
# --------------------------------------------------

def configure_embedded_kernel(notebook_path):

    import json
    import tempfile

    kernel_temp = tempfile.TemporaryDirectory(
        prefix="ccf-roi-kernel-"
    )

    metadata = json.loads(
        Path(notebook_path).read_text(encoding="utf-8-sig")
    ).get("metadata", {})

    kernel_name = (
        metadata.get("kernelspec", {}).get("name")
        or "python3"
    )

    kernel_dir = (
        Path(kernel_temp.name)
        / "kernels"
        / kernel_name
    )

    kernel_dir.mkdir(parents=True, exist_ok=True)

    kernel_spec = {
        "argv": [
            sys.executable,
            "-m",
            "ipykernel_launcher",
            "-f",
            "{connection_file}"
        ],
        "display_name": "CCF ROI Selector",
        "language": "python",
        "interrupt_mode": "message"
    }

    (kernel_dir / "kernel.json").write_text(
        json.dumps(kernel_spec, indent=4),
        encoding="utf-8"
    )

    jupyter_paths = [
        kernel_temp.name,
        str(REPO_ROOT / "share" / "jupyter")
    ]

    previous_path = os.environ.get("JUPYTER_PATH")

    if previous_path:
        jupyter_paths.append(previous_path)

    os.environ["JUPYTER_PATH"] = os.pathsep.join(
        jupyter_paths
    )

    return kernel_temp


# --------------------------------------------------
# Run Voilà internally
# --------------------------------------------------


def run_voila(notebook_path):
    """
    Run Voilà instead of opening the launcher GUI.
    """
    kernel_temp = None

    if getattr(sys, "frozen", False):
        kernel_temp = configure_embedded_kernel(notebook_path)

    import mimetypes
    from voila.app import Voila

    # Fix incorrect JavaScript MIME types on Windows
    mimetypes.init()
    mimetypes.add_type("text/javascript", ".js")
    mimetypes.add_type("text/javascript", ".mjs")

    # Diagnostic information
    print("Python:", sys.executable, flush=True)
    print("JavaScript MIME:", mimetypes.guess_type("test.js"), flush=True)

    sys.argv = [
        "voila",
        str(notebook_path),
        "--port=8870",
    ]

    try:
        Voila.launch_instance()

    finally:
        if kernel_temp is not None:
            kernel_temp.cleanup()


# --------------------------------------------------
# Launch notebook
# --------------------------------------------------

def launch_notebook(notebook_name):

    notebook_path = NOTEBOOKS_DIR / notebook_name

    # Running from PyInstaller executable
    if getattr(sys, "frozen", False):

        command = [
            sys.executable,
            "--voila",
            str(notebook_path),
        ]

    # Running normally with Python
    else:

        command = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--voila",
            str(notebook_path),
        ]

    process = subprocess.Popen(
        command,
        cwd=REPO_ROOT,
    )

    running_processes.append(
        process
    )


def open_roi_selector():

    launch_notebook(
        "multiple-roi-selector.ipynb"
    )


def open_region_editor():

    launch_notebook(
        "custom-region-editor.ipynb"
    )


# --------------------------------------------------
# Check for Voilà mode FIRST
# --------------------------------------------------

if (
    len(sys.argv) >= 3
    and sys.argv[1] == "--voila"
):

    notebook_path = Path(
        sys.argv[2]
    )

    run_voila(
        notebook_path
    )

    sys.exit()


# --------------------------------------------------
# Launcher GUI
# --------------------------------------------------
def export_data():

    filename = (
        "ABC-Atlas-ROI-Data_"
        + datetime.now().strftime("%Y-%m-%d")
        + ".zip"
    )

    destination = filedialog.asksaveasfilename(
        title="Export ROI data",
        initialfile=filename,
        defaultextension=".zip",
        filetypes=[
            ("ZIP files", "*.zip")
        ],
    )

    if not destination:
        return

    try:

        export_user_data(
            destination
        )

        messagebox.showinfo(
            "Export complete",
            "Masks and ROI plans were exported successfully."
        )

    except Exception as error:

        messagebox.showerror(
            "Export failed",
            str(error)
        )


def import_data():

    source = filedialog.askopenfilename(
        title="Import ROI data",
        filetypes=[
            ("ABC Atlas ROI data", "*.zip")
        ],
    )

    if not source:
        return

    try:

        imported, skipped = import_user_data(
            source
        )

        messagebox.showinfo(
            "Import complete",
            (
                f"Imported: {imported}\n"
                f"Already existed: {skipped}\n\n"
                "Reopen the ROI Selector to refresh."
            )
        )

    except Exception as error:

        messagebox.showerror(
            "Import failed",
            str(error)
        )


from PIL import Image, ImageTk, ImageOps

root = tk.Tk()

root.title("CCF ROI Selector")
root.geometry("440x540")
root.resizable(False, False)

# --------------------------------------------------
# Application logo
# --------------------------------------------------

icon_path = REPO_ROOT / "assets" / "ico_selector.ico"

# Window icon
root.iconbitmap(str(icon_path))

# Logo
logo_path = REPO_ROOT / "assets" / "logo_selector.png"

with Image.open(logo_path) as image:
    logo_image = ImageOps.contain(
        image.convert("RGBA"),
        (140, 140),
        method=Image.Resampling.LANCZOS
    )
logo_photo = ImageTk.PhotoImage(logo_image, master=root)

logo_label = ttk.Label(
    root,
    image=logo_photo
)

logo_label.image = logo_photo
logo_label.pack(pady=(22, 8))

# Application title
title = ttk.Label(
    root,
    text="CCF ROI Selector",
    font=("Segoe UI", 20, "bold")
)

title.pack(pady=(5, 5))

subtitle = ttk.Label(
    root,
    text="Allen Mouse Brain Atlas",
    font=("Segoe UI", 10)
)

subtitle.pack(pady=(0, 20))


roi_button = ttk.Button(
    root,
    text="Open ROI Selector",
    command=open_roi_selector,
    width=30,
)

roi_button.pack(
    pady=8
)


editor_button = ttk.Button(
    root,
    text="Custom Region Editor",
    command=open_region_editor,
    width=30,
)

editor_button.pack(
    pady=8
)

separator = ttk.Separator(
    root,
    orient="horizontal"
)

separator.pack(
    fill="x",
    padx=60,
    pady=(15, 10)
)


export_button = ttk.Button(
    root,
    text="Export My Data",
    command=export_data,
    width=30,
)

export_button.pack(
    pady=5
)


import_button = ttk.Button(
    root,
    text="Import Data",
    command=import_data,
    width=30,
)

import_button.pack(
    pady=5
)

# Watermark
footer = ttk.Label(
    root,
    text="Created by Camila Vergara • GitHub: macavero",
    font=("Segoe UI", 8),
    cursor="hand2",
)

footer.pack(
    side="bottom",
    pady=(10, 8)
)

footer.bind(
    "<Button-1>",
    lambda event: webbrowser.open(
        "https://github.com/macavero"
    )
)

def close_launcher():

    active_processes = [
        process
        for process in running_processes
        if process.poll() is None
    ]

    if active_processes:

        confirm = messagebox.askyesno(
            "Exit CCF ROI Selector",
            "All open ROI tools will be closed.\n"
            "Unsaved changes may be lost.\n\n"
            "Do you want to continue?"
        )

        if not confirm:
            return

    failed = []

    for process in active_processes:

        try:

            if os.name == "nt":

                result = subprocess.run(
                    [
                        "taskkill",
                        "/PID",
                        str(process.pid),
                        "/T",
                        "/F"
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=10
                )

                if result.returncode != 0 and process.poll() is None:
                    failed.append(process.pid)

            else:
                process.terminate()

        except (OSError, subprocess.TimeoutExpired) as error:

            print(f"Error closing process: {error}")
            failed.append(process.pid)

    if failed:

        messagebox.showwarning(
            "Shutdown incomplete",
            "Some processes could not be closed. Please try again."
        )

        return

    root.destroy()

root.protocol("WM_DELETE_WINDOW", close_launcher)

root.mainloop()