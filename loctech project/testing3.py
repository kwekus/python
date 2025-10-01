import tkinter as tk
import sqlite3
from PIL import Image, ImageTk  # Make sure to import Image as well
import pygame


# Initialize app
root = tk.Tk()
root.title("Autumn for Laufey")
root.eval("tk::PlaceWindow . center")
x = root.winfo_screenmmwidth() // 2
y = int(root.winfo_screenheight() * 0.2)
root.geometry('500x600+' + str(x) + '+' + str(y))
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
    ("From The Start", "2023-06-14", "Don't you notice how I get quiet when there's no one else around..."),
    ("Let You Break My Heart Again", "2020-10-09", "Some day someone will like me like I like you..."),
    ("Valentine", "2022-02-14", "Ive rejected affection for years and years...")
]
cursor.executemany("INSERT OR IGNORE INTO songs (title, release_date, lyrics) VALUES (?, ?, ?)", songs)
conn.commit()
conn.close()

def load_frame1():
    frame1.tkraise()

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

    logo_img = ImageTk.PhotoImage(file="laufey image 3.png")
    logo_widget = tk.Label(scrollable_frame, image=logo_img, bg=background_colour)
    logo_widget.image = logo_img
    logo_widget.pack(pady=10)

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

    listbox = tk.Listbox(frame2, font=("Arial", 12), width=40)
    for title, release_date in songs:
        listbox.insert(tk.END, f"{title} - {release_date}")
    listbox.pack(pady=10)

    def on_song_select(event):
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

    listbox.bind("<<ListboxSelect>>", on_song_select)

    tk.Button(frame2, text="Back", command=load_frame1, font=("Arial", 12), bg="#B99095",
              fg="white", activebackground="#B5E5CF").pack(pady=10)

# Frame setup
frame1 = tk.Frame(root, width=500, height=600, bg=background_colour)
frame2 = tk.Frame(root, bg=background_colour)
for frame in (frame1, frame2):
    frame.grid(row=0, column=0, sticky='nsew')

load_frame1()

# Run app
root.mainloop()