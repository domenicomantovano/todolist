from tkinter import *
from PIL import Image, ImageTk
import json

# THIS FUNCTION IS USED FOR CREATING THE EXE FILE --> PYINSTALLER
import sys, os

def resource_path(relative_path):
    # This works both when running the .py and when running the PyInstaller exe
    try:
        base_path = sys._MEIPASS  # PyInstaller temporary folder
    except AttributeError:
        base_path = os.path.abspath(".")  # normal script
    return os.path.join(base_path, relative_path)


# GLOBALS
task_log=[]  # the list that contains completed tasks (saved and loaded through json file)
tasks_widgets = []  # global list to store all tasks (labels and buttons) which are created
completed_task_widgets = [] # global list to store all completed task labels which are created
n = 0  # indicates the new task row
which_theme = 0  # checks the current theme
colors = {
    "bg": "#F4F7FA",          # soft cool grey
    "title": "#E05B81",       # elegant rose-magenta
    "button": "#4A90E2",      # modern sky-blue
    "text": "#324A5F",        # deep slate blue
    "button_text": "#FFFFFF", # clean white
    "tasks_bg": "#FFFFFF",    # bright card white
    "delete": "#E24A4A",      # clean modern red
    "edit": "#F5C76E",        # warm yellow
    "settings": "#4A90E2",    # modern sky-blue
    "theme": "#F5C76E"        # warm yellow
}
dark_colors = {
    "bg": "#12181C",          # deep coal-blue
    "title": "#FF6F6F",       # softer red (less glow)
    "button": "#2ECC95",      # bright emerald
    "text": "#DCE8EE",        # almost-white with a blue tint
    "button_text": "#0A0F12", # very dark slate
    "tasks_bg": "#1E252A",    # slightly lighter panel
    "delete": "#FF5A36",      # strong but not neon red
    "edit": "#F4C545",        # same warm yellow, adapted
    "settings": "#2ECC95",    # bright emerald
    "theme": "#3498DB"        # soft sky blue
}

themes =  [colors, dark_colors]

# WINDOW SETUP
root = Tk()
root.title("My To-Do List")
root.geometry("600x700")
root.configure(bg=colors["bg"])
root.grid_rowconfigure(2, weight=1)    # row 2 (middle_frame) expands vertically
root.grid_columnconfigure(0, weight=1) # column 0 expands horizontally

# FRAMES
def show_frame(frame):
    frame.tkraise()  # bring this frame to the front (for changing pages)
main_page = Frame(root)
main_page.grid(row=0, column=0, sticky="nsew")
main_page.grid_columnconfigure(0, weight=1)
settings_page = Frame(root)
settings_page.grid(row=0, column=0, sticky="nsew")
main_page.grid_columnconfigure(0, weight=1)
show_frame(main_page)

# -- MAIN PAGE --
title_frame = Frame(main_page, bg=colors["bg"])  # title
title_frame.grid(row=0, column=0)
input_frame = Frame(main_page, bg=colors["bg"])  # input
input_frame.grid(row=1, column=0, sticky="nsew")
input_frame.grid_columnconfigure(0, weight=2)
input_frame.grid_columnconfigure(1, weight=1)
# SCROLLABLE TASK AREA
task_canvas = Canvas(main_page, bg=colors["tasks_bg"], highlightthickness=0)
task_canvas.grid(row=2, column=0, sticky="nsew")

task_scroller = Scrollbar(main_page, orient="vertical", command=task_canvas.yview)
task_scroller.grid(row=2, column=1, sticky="ns")

task_canvas.configure(yscrollcommand=task_scroller.set)

middle_frame = Frame(task_canvas, bg=colors["tasks_bg"])  # middle
middle_frame.grid(row=2, column=0, sticky="nsew")
middle_frame.grid_columnconfigure(0, weight=1)  # column 0 takes all the horizontal space
middle_frame.grid_columnconfigure(1, weight=0)  # this way the column 1 is little
middle_frame.grid_columnconfigure(2, weight=0)

canvas_window = task_canvas.create_window((0,0), window=middle_frame, anchor="nw")

#function created to update the scroll region
def update_scrollregion(event=None):
    # update scrollregion always
    task_canvas.configure(scrollregion=task_canvas.bbox("all"))

    # event may be None if someone calls update_scrollregion() directly
    if event is None:
        canvas_width = task_canvas.winfo_width()
    else:
        canvas_width = event.width

    # ensure width is at least 1 to avoid errors
    if canvas_width <= 0:
        canvas_width = 1

    task_canvas.itemconfig(canvas_window, width=canvas_width)


task_canvas.bind("<Configure>", update_scrollregion) # called everytime the frame changes size

bottom_frame = Frame(main_page, bg=colors["bg"])
bottom_frame.grid(row=3, column=0, sticky="nsew")


# FUNCTIONS
# SAVE TASK LOG TO JSON
def save_tasks():
    global data
    data = {
        "tasks": task_log,
        "theme": which_theme  # 0 = light, 1 = dark
    }
    with open("tasks.json", "w") as f:
        json.dump(data, f, indent=4)

# LOAD TASKS FROM JSON (CALLED BEFORE MAINLOOP)
def load_tasks():
    global task_log, which_theme
    try:
        with open("tasks.json", "r") as f:
            data = json.load(f)
            task_log = data.get("tasks", [])  # by default, no tasks completed
            which_theme = data.get("theme", 0)  # by default, light theme
            current_theme.set("Light Theme" if which_theme == 0 else "Dark Theme")
            invert()
            update_completed_tasks()
    except FileNotFoundError:
        pass


# ESCAPE ERRORS IN DYNAMIC LABELS
def safe_config(widget, **kwargs): #for errors
    try:
        if widget.winfo_exists():
            widget.configure(**kwargs)
    except:
        pass

# COMPLETED TASK LOG
def update_completed_tasks(event=None):
    for w in completed_task_widgets:
        try:
            w.destroy()
        except Exception:
            pass
    completed_task_widgets.clear()
    if len(task_log)>0:
        task_log_title.grid(row=0, column=0, pady=10)
    else:
        task_log_title.grid_forget()
    for task in range(len(task_log)):
        completed_task = StringVar()
        completed_task.set(task_log[task])
        completed_label = Label(
            bottom_frame,
            textvariable = completed_task,
            bg = themes[which_theme]["bg"],
            fg = themes[which_theme]["text"],
            font = ("Helvetica", 8),
        )
        completed_label.grid(row=task+1, column=0, sticky="w")
        completed_task_widgets.append(completed_label)


# CLEAN TASK LOG
def clean_tasks(event=None):
    global task_log, completed_task_widgets
    task_log.clear()
    save_tasks()
    for widget in completed_task_widgets:
        try:
            widget.destroy()
        except Exception:
            pass
    completed_task_widgets.clear()
    for widget in bottom_frame.winfo_children():
        try:
            widget.destroy()
        except Exception:
            pass


# ADD A NEW TASK
def add_tasks(text=None, row = None):

    global n, task_log, which_theme

    # IF THE INPUT IS EMPTY, DO NOTHING
    if todo.get().replace(" ", "") == "":
        return

    text=todo.get().strip().lower().capitalize()

    # CHECKS IF NEW TASK NEEDS TO REPLACE A PREVIOUS ONE
    if row is None:
        n += 1
        row = n

    completed_var = IntVar(value=0)
    # WHEN TICKED, A TASKS GETS ADDED TO THE TASK LOG
    def completed():
        if completed_var.get()==1 and text not in task_log:
            task_log.append(text)
            save_tasks()
        update_completed_tasks()

    # --- TASK LABEL ---
    task_label = Checkbutton(  # creates a check label
        middle_frame,
        text=text,
        bg=themes[which_theme]["tasks_bg"],
        fg=themes[which_theme]["text"],
        font=("Helvetica", 10),
        command=completed,
        variable=completed_var
    )
    task_label.grid(row=row, column=0, pady=0, sticky="w") # puts the label in place

    # EDITS THE CURRENT TASK
    def edit_task():
        current_text = task_label.cget("text")  # saves a variable with the current text
        try:
            task_label.destroy()
        except Exception:
            pass
        try:
            edit.destroy()
        except Exception:
            pass
        try:
            delete.destroy()
        except Exception:
            pass
        edit_var = StringVar(value=current_text)  # creates a new StringVar with the current_text, to be modified

        # IT IS AN INPUT LABEL TO EDIT THE CURRENT TEXT
        task_edit = Entry(
            middle_frame,
            textvariable=edit_var,
            bg=colors["tasks_bg"],
            fg=colors["text"],
            font=("Helvetica", 10, "italic")
        )

        task_edit.grid(row=row, column=0, padx=20, sticky="w")
        task_edit.focus()  # active for keyboard input
        task_edit.icursor(len(edit_var.get()))  # put the cursor at the end of the word

        # RECALLS THE INITIAL FUNCTION WITH THE NEW TEXT
        def save_edit(event=None):
            new_text = edit_var.get().strip().lower().capitalize()
            task_edit.destroy()
            todo.set(new_text)
            add_tasks(new_text, row=row)  # replace in the same row
            if text in task_log:
                substitute = task_log.index(text)  # the next 3 lines edit the completed task log
                task_log[substitute] = new_text
                update_completed_tasks()
                save_tasks()

        task_edit.bind("<Return>", save_edit)

        for i, d in enumerate(tasks_widgets):
            # compare by identity of the label if present
            if d.get("label") is task_label:
                tasks_widgets.pop(i)
                break


    # --- EDIT BUTTON ---
    edit = Button(
        middle_frame,
        image=edit_img,
        bg=themes[which_theme]["edit"],
        command=edit_task
    )
    edit.grid(row=row, column=1, pady=0, sticky="e")  # puts the button in place

    # DELETES THE CURRENT TASK AND ITS BUTTONS
    def delete_task():
        # destroy widgets
        try:
            task_label.destroy()
        except Exception:
            pass
        try:
            edit.destroy()
        except Exception:
            pass
        try:
            delete.destroy()
        except Exception:
            pass
        # remove registry entry
        for i, d in enumerate(tasks_widgets):
            if d.get("label") is task_label:
                tasks_widgets.pop(i)
                break


    # --- DELETE BUTTON ---
    delete = Button(  # button to delete the task
        middle_frame,
        image=bin_img,
        bg=colors["delete"],
        command=delete_task
    )
    delete.grid(row=row, column=2, pady=0, sticky="e")  # puts the button in place

    # store widgets in global list for theme updates
    tasks_widgets.append({
        "label": task_label,
        "edit": edit,
        "delete": delete
    })

    todo.set("")


def invert(event=None):
    global which_theme, theme_img, data
    save_tasks()

    # toggle theme
    which_theme = 1 - which_theme
    current_theme.set("Light Theme" if which_theme == 0 else "Dark Theme")
    # update json file
    data["theme"] = which_theme
    # update current_theme StringVar
    current_theme.set("Light Theme" if which_theme == 0 else "Dark Theme")

    # update theme image
    theme_img_obj = light_theme_img if which_theme == 0 else dark_theme_img
    theme_button.config(image=theme_img_obj)
    theme_button.image = theme_img_obj  # prevent garbage collection

    # update colors of all static widgets
    pages = [main_page, settings_page]
    frames = [input_frame, middle_frame, title_frame, bottom_frame]
    titles = [title, settings_title]
    labels = [change_theme_label, clean_task_log_label, task_log_title]
    buttons = [settings_button, back_button, clean_task_log_button]
    root.configure(bg=themes[which_theme]["bg"])
    task_canvas.configure(bg=themes[which_theme]["bg"])
    for w in pages:
        w.configure(bg=themes[which_theme]["bg"])
    for w in frames:
        w.configure(bg=themes[which_theme]["bg"])
    for w in titles:
        w.configure(bg=themes[which_theme]["bg"], fg=themes[which_theme]["title"])
    for w in labels:
        safe_config(w, bg=themes[which_theme]["bg"], fg=themes[which_theme]["text"])
    for w in buttons:
        safe_config(w, bg=themes[which_theme]["button"], fg=themes[which_theme]["button_text"])
    safe_config(entry, bg=themes[which_theme]["bg"], fg=themes[which_theme]["text"])

    # update task labels and their buttons
    for d in list(tasks_widgets):
        lbl = d.get("label")
        ed = d.get("edit")
        de = d.get("delete")
        safe_config(lbl, bg=themes[which_theme]["tasks_bg"], fg=themes[which_theme]["text"])
        safe_config(ed, bg=themes[which_theme]["edit"])
        safe_config(de, bg=themes[which_theme]["delete"])
    theme_button.configure(bg=themes[which_theme]["theme"])

    # update completed-task labels
    for lbl in list(completed_task_widgets):
        safe_config(lbl, bg=themes[which_theme]["bg"], fg=themes[which_theme]["text"])


# VARIABLES
todo = StringVar()  # the variable used for adding new tasks
current_theme = StringVar(value="Light Theme")  # stores the theme

# ICONS AND IMAGES
bin_img_raw = Image.open(resource_path("bin.png"))
bin_img_raw = bin_img_raw.resize((16, 16), Image.LANCZOS)
bin_img = ImageTk.PhotoImage(bin_img_raw)

edit_img_raw = Image.open(resource_path("pencil.png"))
edit_img_raw = edit_img_raw.resize((16, 16), Image.LANCZOS)
edit_img = ImageTk.PhotoImage(edit_img_raw)

light_theme_img_raw = Image.open(resource_path("sun.png"))
light_theme_img_raw = light_theme_img_raw.resize((24, 24), Image.LANCZOS)
light_theme_img = ImageTk.PhotoImage(light_theme_img_raw)

dark_theme_img_raw = Image.open(resource_path("moon.png"))
dark_theme_img_raw = dark_theme_img_raw.resize((24, 24), Image.LANCZOS)
dark_theme_img = ImageTk.PhotoImage(dark_theme_img_raw)

theme_img = light_theme_img if current_theme.get() == "Light Theme" else dark_theme_img

clean_img_raw = Image.open(resource_path("clean.png"))
clean_img_raw = clean_img_raw.resize((24, 24), Image.LANCZOS)
clean_img = ImageTk.PhotoImage(clean_img_raw)

# TITLE
title = Label(
    title_frame,
    text="My To-Do List",
    bg=colors["bg"],
    fg=colors["title"],
    font=("Helvetica", 15),
    justify="center"
)
title.grid(row=0, column=0, pady=10)

# INPUT ENTRY
entry = Entry(
    input_frame,
    textvariable = todo,
    bg=colors["bg"],
    fg=colors["text"],
    font=("Helvetica", 10),
    justify="center"
)
entry.bind("<Return>", add_tasks)
entry.grid(row=0, column=0, pady=10)

# INPUT BUTTON
input_button = Button(
    input_frame,
    text = "Add Task",
    bg=colors["button"],
    fg=colors["button_text"],
    font=("Helvetica", 10),
    justify="center",
    command=add_tasks
)
input_button.grid(row=0, column=1, padx=20)

# SETTINGS BUTTON
settings_button = Button(
    input_frame,
    text = "Settings",
    bg = colors["settings"],
    fg = colors["button_text"],
    font = ("Helvetica", 10),
    justify="center",
    command=lambda: show_frame(settings_page)
)
settings_button.grid(row=0, column=2, sticky="e")

# TITLE FOR THE TASK LOG
task_log_title = Label(
    bottom_frame,
    text="Tasks Completed:",
    bg=colors["bg"],
    fg=colors["text"],
    font=("Helvetica", 10, "bold")
)


#  -- SETTINGS PAGE --
# TITLE
settings_title = Label(
    settings_page,
    text="My To-Do List - Settings",
    bg=colors["bg"],
    fg=colors["title"],
    font=("Helvetica", 15),
    justify="center"
)
settings_title.grid(row=0, column=0, pady=20, padx=100)

# BACK BUTTON
back_button = Button(
    settings_page,
    text = "Back",
    bg = colors["settings"],
    fg = colors["button_text"],
    font = ("Helvetica", 10),
    justify="center",
    command=lambda: show_frame(main_page)
)
back_button.grid(row=0, column=2, sticky="e")

# THEME
change_theme_label = Label(
    settings_page,
    textvariable=current_theme,
    bg=colors["bg"],
    fg=colors["text"],
    font=("Helvetica", 10),
    justify="left"
)
change_theme_label.grid(row=1, column=0)

# THEME BUTTON
theme_button = Button(
    settings_page,
    image=theme_img,
    bg=colors["theme"],
    command=invert
)
theme_button.grid(row=1, column=1)

# CLEAN THE TASK LOG
clean_task_log_label = Label(
    settings_page,
    text="Clean Completed Tasks",
    bg=colors["bg"],
    fg=colors["text"],
    font=("Helvetica", 10)
)
clean_task_log_label.grid(row=2, column=0)

clean_task_log_button = Button(
    settings_page,
    image=clean_img,
    bg=colors["button"],
    command=clean_tasks
)
clean_task_log_button.grid(row=2, column=1)


load_tasks()
mainloop()