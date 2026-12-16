# Window for the SIC/XE assembler
# Run with: python assembler_gui.py

import contextlib
import io
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import assembler

SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
INPUT_DIRECTORY = os.path.join(SCRIPT_DIRECTORY, "input")
OUTPUT_DIRECTORY = os.path.join(SCRIPT_DIRECTORY, "output")

# Tab name and the ending used for the file name
TABS = [
    ("Source", "source"),
    ("Intermediate (Pass 1)", "intermediate"),
    ("Listing", "listing"),
    ("Object Program", "object"),
]

# Holds everything the window uses
app = {
    "window": None,
    "file_list": None,
    "file_paths": [],
    "notebook": None,
    "text_boxes": {},
    "status": None,
    "assembled_name": "",
    "assembled_path": "",
    "source_bytes": b"",
}


# HELPER FUNCTIONS

def read_text_file(path):
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8", errors="replace") as text_file:
        return text_file.read()


# Put text in a tab
def show_text(tab_suffix, text):
    text_box = app["text_boxes"][tab_suffix]
    text_box.configure(state="normal")
    text_box.delete("1.0", tk.END)
    text_box.insert("1.0", text)
    text_box.configure(state="disabled")


def get_text(tab_suffix):
    return app["text_boxes"][tab_suffix].get("1.0", "end-1c")


def set_status(message, color):
    app["status"].configure(text=message, foreground=color)


# Add line numbers to the source
def number_source_lines(raw_lines):
    numbered = []
    for line_number, line in enumerate(raw_lines, start=1):
        numbered.append(f"{line_number:>4}  {line.expandtabs(8)}")
    return "\n".join(numbered)


# Add the input files to the list
def load_input_files():
    app["file_list"].delete(0, tk.END)
    app["file_paths"] = []
    if not os.path.isdir(INPUT_DIRECTORY):
        return
    file_names = []
    for file_name in assembler.SAMPLE_PROGRAMS:
        if os.path.isfile(os.path.join(INPUT_DIRECTORY, file_name)):
            file_names.append(file_name)
    for file_name in sorted(os.listdir(INPUT_DIRECTORY)):
        if file_name.endswith(".txt") and file_name not in file_names:
            file_names.append(file_name)
    for file_name in file_names:
        add_file_to_list(os.path.join(INPUT_DIRECTORY, file_name))


def add_file_to_list(path):
    app["file_list"].insert(tk.END, os.path.basename(path))
    app["file_paths"].append(path)


def selected_path():
    selection = app["file_list"].curselection()
    if not selection:
        return None
    return app["file_paths"][selection[0]]


# BUTTONS

def browse_for_file():
    path = filedialog.askopenfilename(
        title="Choose a SIC/XE source file",
        initialdir=INPUT_DIRECTORY,
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
    if path == "":
        return
    path = os.path.normpath(path)
    if path not in app["file_paths"]:
        add_file_to_list(path)
    row = app["file_paths"].index(path)
    app["file_list"].selection_clear(0, tk.END)
    app["file_list"].selection_set(row)
    app["file_list"].see(row)
    assemble_selected_file()


# Show the source when a file is clicked
def show_source_preview(event=None):
    path = selected_path()
    if path is None:
        return
    show_text("source", number_source_lines(assembler.read_source_file(path)))
    if path != app["assembled_path"]:
        # Clear the old results if a different file is clicked
        app["assembled_name"] = ""
        app["assembled_path"] = ""
        for suffix in ["intermediate", "listing", "object"]:
            show_text(suffix, "")
        set_status(f"{os.path.basename(path)} selected. Click Assemble.", "black")


def assemble_selected_file(event=None):
    path = selected_path()
    if path is None:
        messagebox.showinfo("No file selected", "Click a program in the list first.")
        return

    base_name = os.path.splitext(os.path.basename(path))[0]
    output_paths = {}
    for suffix in ["intermediate", "listing", "object"]:
        output_paths[suffix] = os.path.join(OUTPUT_DIRECTORY, f"{base_name}_{suffix}.txt")
        # Delete the old output files first
        if os.path.exists(output_paths[suffix]):
            os.remove(output_paths[suffix])

    # Run the assembler without printing to the terminal
    console_output = io.StringIO()
    with contextlib.redirect_stdout(console_output):
        succeeded = assembler.assemble_file(path, OUTPUT_DIRECTORY, False, False)

    app["assembled_name"] = base_name
    app["assembled_path"] = path
    with open(path, "rb") as source_file:
        app["source_bytes"] = source_file.read()
    show_text("source", number_source_lines(assembler.read_source_file(path)))

    intermediate_text = read_text_file(output_paths["intermediate"])
    if intermediate_text is None:
        intermediate_text = "(No intermediate file - the source file has no statements.)"
    show_text("intermediate", intermediate_text)

    listing_text = read_text_file(output_paths["listing"])
    if listing_text is None:
        listing_text = "(No listing was written.)"
    show_text("listing", listing_text)

    object_text = read_text_file(output_paths["object"])
    if object_text is None:
        object_text = ("(No object program was written because the program has errors.\n"
                       " See the *** ERROR lines in the Listing tab.)")
    show_text("object", object_text)

    # Count the errors in the listing
    error_count = listing_text.count("*** ERROR")
    app["notebook"].select(2) # Show the listing tab
    if succeeded:
        set_status(f"{os.path.basename(path)} assembled successfully.", "dark green")
    else:
        if error_count == 0:
            set_status(f"{os.path.basename(path)} could not be assembled.", "red")
        else:
            set_status(f"{os.path.basename(path)} has {error_count} error(s) - "
                       "see the *** ERROR lines in the Listing tab.", "red")


# Get the file name to save as
def output_file_name(suffix):
    if suffix == "source":
        return os.path.basename(app["assembled_path"])
    return f"{app['assembled_name']}_{suffix}.txt"


def save_tab_to_file(suffix, path):
    if suffix == "source":
        # Save the source file without the line numbers
        with open(path, "wb") as output_file:
            output_file.write(app["source_bytes"])
    else:
        with open(path, "w", encoding="utf-8") as output_file:
            output_file.write(get_text(suffix) + "\n")


def save_current_tab():
    if app["assembled_name"] == "":
        messagebox.showinfo("Nothing to save", "Assemble a program first.")
        return
    tab_index = app["notebook"].index(app["notebook"].select())
    tab_title, suffix = TABS[tab_index]
    path = filedialog.asksaveasfilename(
        title=f"Save {tab_title}",
        initialfile=output_file_name(suffix),
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
    if path == "":
        return
    save_tab_to_file(suffix, path)
    set_status(f"Saved {path}", "dark green")


def export_all_tabs():
    if app["assembled_name"] == "":
        messagebox.showinfo("Nothing to export", "Assemble a program first.")
        return
    folder = filedialog.askdirectory(title="Choose a folder for the exported files")
    if folder == "":
        return

    # Ask before replacing a different file with the same name
    source_path = os.path.join(folder, output_file_name("source"))
    if os.path.exists(source_path):
        with open(source_path, "rb") as existing_file:
            is_same_file = existing_file.read() == app["source_bytes"]
        if not is_same_file and not messagebox.askyesno(
                "Replace file?", f"{source_path} already exists and is different.\n\nReplace it?"):
            return

    saved_files = []
    for suffix in ["source", "listing", "object"]:
        path = os.path.join(folder, output_file_name(suffix))
        save_tab_to_file(suffix, path)
        saved_files.append(os.path.basename(path))
    set_status(f"Exported {len(saved_files)} files to {folder}", "dark green")
    messagebox.showinfo("Export complete", "Saved to " + folder + ":\n\n" + "\n".join(saved_files))


def open_output_folder():
    os.makedirs(OUTPUT_DIRECTORY, exist_ok=True)
    if hasattr(os, "startfile"):
        os.startfile(OUTPUT_DIRECTORY)
    else:
        messagebox.showinfo("Output folder", OUTPUT_DIRECTORY)


# WINDOW

def build_window():
    window = tk.Tk()
    window.title("SIC/XE Assembler")
    window.geometry("1250x720")
    window.minsize(800, 450)
    app["window"] = window
    text_font = ("Consolas", 10)

    # Left side
    left_frame = ttk.Frame(window, padding=8)
    left_frame.pack(side=tk.LEFT, fill=tk.Y)

    ttk.Label(left_frame, text="Programs in input/").pack(anchor="w")
    file_list = tk.Listbox(left_frame, width=26, height=14, font=("Segoe UI", 10),
                           exportselection=False)
    file_list.pack(fill=tk.Y, expand=True, pady=(2, 6))
    file_list.bind("<<ListboxSelect>>", show_source_preview)
    file_list.bind("<Double-Button-1>", assemble_selected_file)
    app["file_list"] = file_list

    ttk.Button(left_frame, text="Browse...", command=browse_for_file).pack(fill=tk.X, pady=2)
    ttk.Button(left_frame, text="Assemble", command=assemble_selected_file).pack(fill=tk.X, pady=2)
    ttk.Separator(left_frame).pack(fill=tk.X, pady=10)
    ttk.Button(left_frame, text="Save This Tab...", command=save_current_tab).pack(fill=tk.X, pady=2)
    ttk.Button(left_frame, text="Export All...", command=export_all_tabs).pack(fill=tk.X, pady=2)
    ttk.Button(left_frame, text="Open Output Folder", command=open_output_folder).pack(fill=tk.X, pady=2)

    # Status bar
    status = ttk.Label(window, text="Click a program, then click Assemble.", padding=(8, 4))
    status.pack(side=tk.BOTTOM, fill=tk.X)
    app["status"] = status

    # Tabs
    notebook = ttk.Notebook(window)
    notebook.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 8), pady=8)
    app["notebook"] = notebook

    for tab_title, suffix in TABS:
        tab_frame = ttk.Frame(notebook)
        text_box = tk.Text(tab_frame, wrap="none", font=text_font, state="disabled")
        vertical_bar = ttk.Scrollbar(tab_frame, orient=tk.VERTICAL, command=text_box.yview)
        horizontal_bar = ttk.Scrollbar(tab_frame, orient=tk.HORIZONTAL, command=text_box.xview)
        text_box.configure(yscrollcommand=vertical_bar.set, xscrollcommand=horizontal_bar.set)
        vertical_bar.pack(side=tk.RIGHT, fill=tk.Y)
        horizontal_bar.pack(side=tk.BOTTOM, fill=tk.X)
        text_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        notebook.add(tab_frame, text=tab_title)
        app["text_boxes"][suffix] = text_box

    load_input_files()
    return window


def main():
    window = build_window()
    window.mainloop()


if __name__ == "__main__":
    main()
