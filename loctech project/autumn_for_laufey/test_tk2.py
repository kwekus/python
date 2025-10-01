import tkinter as tk
import sqlite3
from PIL import Image, ImageTk
# pygame import removed as it's not used in the code

# Initialize app
root = tk.Tk()
root.title("Autumn for Laufey")

# Center the window correctly using pixel dimensions
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
x = screen_width // 2 - 250  # Half the window width (500 / 2)
y = int(screen_height * 0.2)
root.geometry(f'500x600+{x}+{y}')
root.configure(bg="#fcb5ac")
background_colour = "#fcb5ac"

# Selected song data storage
selected_song_data = {"title": "", "release_date": "", "lyrics": ""}

# Initialize database
conn = sqlite3.connect("laufey_songs.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL UNIQUE,
        release_date TEXT NOT NULL,
        lyrics TEXT
    )
""")
songs = [
    ("From The Start", "2023-06-14", "Sample lyrics for From The Start..."),
    ("Let You Break My Heart Again", "2020-10-09", "Sample lyrics for Let You Break My Heart Again..."),
    ("Valentine", "2022-02-14", "Sample lyrics for Valentine...")
]
cursor.executemany("INSERT OR IGNORE INTO songs (title, release_date, lyrics) VALUES (?, ?, ?)", songs)
conn.commit()
conn.close()

def load_frame1():
    frame1.tkraise()
    
    # Clear existing widgets to prevent duplication
    for widget in frame1.winfo_children():
        widget.destroy()

    canvas = tk.Canvas(frame1, bg=background_colour, width=500, height=600, highlightthickness=0)
    scrollbar = tk.Scrollbar(frame1, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg=background_colour)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Load image with better error handling
    try:
        # Try to load the image
        logo_img = Image.open("laufey image 3.png")
        logo_img = logo_img.resize((200, 200), Image.Resampling.LANCZOS)  # Resize if needed
        logo_photo = ImageTk.PhotoImage(logo_img)
        logo_widget = tk.Label(scrollable_frame, image=logo_photo, bg=background_colour)
        logo_widget.image = logo_photo  # Prevent garbage collection
        logo_widget.pack(pady=10)
    except FileNotFoundError:
        tk.Label(scrollable_frame, text="🎵 Laufey Music App 🎵", bg=background_colour, 
                fg="white", font=("arial", 16, "bold")).pack(pady=10)
    except Exception as e:
        tk.Label(scrollable_frame, text="Image loading error", bg=background_colour, 
                fg="red", font=("arial", 12)).pack(pady=10)

    tk.Label(scrollable_frame, text="Welcome to Autumn for Laufey",
             bg=background_colour, fg='white', font=("arial", 16, "bold")).pack(pady=5)

    tk.Label(scrollable_frame, text="Pick a song to explore the lyrics and release date",
             bg=background_colour, fg='white', font=("arial", 12)).pack(pady=5)

    tk.Button(scrollable_frame, text='Browse Songs', font=("arial", 14), bg="#B99095",
              fg="white", cursor="hand2", activebackground="#B5E5CF",
              activeforeground="black", command=load_frame2).pack(pady=10)

    if selected_song_data["title"]:
        tk.Label(scrollable_frame, text=f"Now Playing: {selected_song_data['title']} ({selected_song_data['release_date']})",
                 bg=background_colour, fg='black', font=("arial", 14, "bold")).pack(pady=10)

        tk.Label(scrollable_frame, text=selected_song_data["lyrics"],
                 bg=background_colour, fg='black', wraplength=450, justify="left",
                 font=("arial", 11)).pack(pady=10)

def load_frame2():
    frame2.tkraise()
    for widget in frame2.winfo_children():
        widget.destroy()

    tk.Label(frame2, text="Select a Laufey Song", font=("Arial", 16), bg=background_colour, fg="white").pack(pady=10)

    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, release_date FROM songs")
    songs = cursor.fetchall()
    conn.close()

    listbox = tk.Listbox(frame2, font=("Arial", 12), width=40, height=10)
    for title, release_date in songs:
        listbox.insert(tk.END, f"{title} - {release_date}")
    listbox.pack(pady=10)

    def on_song_select(event):
        # Check if there's a selection
        if not listbox.curselection():
            return
            
        selection = listbox.get(listbox.curselection())
        title = selection.split(" - ")[0]

        conn = sqlite3.connect("laufey_songs.db")
        cursor = conn.cursor()
        cursor.execute("SELECT title, release_date, lyrics FROM songs WHERE title=?", (title,))
        result = cursor.fetchone()
        conn.close()

        if result:
            selected_song_data["title"] = result[0]
            selected_song_data["release_date"] = result[1]
            selected_song_data["lyrics"] = result[2]
            print(f"Selected: {result[0]}")  # Debug output

    listbox.bind("<<ListboxSelect>>", on_song_select)

    button_frame = tk.Frame(frame2, bg=background_colour)
    button_frame.pack(pady=10)
    
    tk.Button(button_frame, text="Back to Home", command=load_frame1, font=("Arial", 12), 
              bg="#B99095", fg="white", activebackground="#B5E5CF").pack(side=tk.LEFT, padx=5)
    
    tk.Button(button_frame, text="Play Selected", command=load_frame1, font=("Arial", 12),
              bg="#B5E5CF", fg="black", activebackground="#B99095").pack(side=tk.LEFT, padx=5)

# Frame setup
frame1 = tk.Frame(root, width=500, height=600, bg=background_colour)
frame2 = tk.Frame(root, bg=background_colour)

# Configure grid weights for proper resizing
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

for frame in (frame1, frame2):
    frame.grid(row=0, column=0, sticky='nsew')

# Start with frame1
load_frame1()

# Run app
root.mainloop()