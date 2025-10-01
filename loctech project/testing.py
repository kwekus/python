import tkinter as tk
import sqlite3
from PIL import Image, ImageTk

root = tk.Tk()
root.title("autumn for laufey")
root.geometry('500x600')
background_colour = "#fcb5ac"

# Shared selected song
selected_song = {"title": "", "release_date": "", "lyrics": ""}

# DB Setup
def init_db():
    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE,
            release_date TEXT,
            lyrics TEXT
        )
    """)
    # Seed songs
    songs = [
        ("From The Start", "2023-06-14", "Dont you notice how I get quiet when theres no one else around..bcdhi bdjncndkncnxknckxncxcnxjcnjxjcjxcjbjcbxjbcjxcbjxcjxbjjxbcjxbjcbjcjxjcjxbjxjcxjcjxjcx"
        "cjjcbxjbcjbxjcbjxbcjxbjjcbxjbcjxbjcbxjcjxbjxjcxjcjxj bjx jxjcjxbjxjcxjbcjxcjxbjbjcbxjbcjx"
        "cbxjbcjxbjcbxjbcjxjcxjxbcxjcbjxbjxjcjxcjxbjbxjcjxcjxbcjxbcjxjcxjcjx jc jxcxjnj."),
        ("Let You Break My Heart Again", "2020-10-09", "Some day someone will like me like I like you..."),
        ("Valentine", "2022-02-14", "Ive rejected affection for years and years...")
    ]
    for s in songs:
        cursor.execute("INSERT OR IGNORE INTO songs (title, release_date, lyrics) VALUES (?, ?, ?)", s)
    conn.commit()
    conn.close()

init_db()

# Load Frame 1 (Main page)
def load_frame1():
    frame1.tkraise()
    for widget in frame1.winfo_children():
        widget.destroy()

    # Canvas + Scroll
    canvas = tk.Canvas(frame1, bg=background_colour)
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

    # Image
    try:
        from PIL import Image  # Add this import at the top if not present
        img = Image.open("laufey image 3.png")
        logo_img = ImageTk.PhotoImage(img)
        logo_widget = tk.Label(scrollable_frame, image=logo_img, bg=background_colour)
        logo_widget.image = logo_img
        logo_widget.pack(pady=10)
    except Exception as e:
        tk.Label(scrollable_frame, text=f"Image missing! {e}", bg=background_colour, fg="red").pack()

    # Title
    tk.Label(scrollable_frame, text="Pick a song", bg=background_colour,
             fg='white', font=("Arial", 16, "bold")).pack()

    # Shuffle button
    tk.Button(scrollable_frame, text='Shuffle', font=("Arial", 14), bg="#B99095",
              fg="white", cursor="hand2", activebackground="#B5E5CF",
              command=load_frame2).pack(pady=10)

    # Show selected song if any
    if selected_song["title"]:
        tk.Label(scrollable_frame, text=f"{selected_song['title']} ({selected_song['release_date']})",
                 font=("Arial", 14, "bold"), bg=background_colour).pack(pady=10)
        tk.Label(scrollable_frame, text=selected_song["lyrics"], wraplength=450,
                 justify="left", bg=background_colour, font=("Arial", 12)).pack(pady=5)

# Load Frame 2 (Song picker)
def load_frame2():
    frame2.tkraise()
    for widget in frame2.winfo_children():
        widget.destroy()

    tk.Label(frame2, text="Choose a Song", font=("Arial", 16), bg=background_colour,
             fg="white").pack(pady=10)

    listbox = tk.Listbox(frame2, font=("Arial", 12), width=50)
    listbox.pack(pady=10)

    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, release_date FROM songs")
    songs = cursor.fetchall()
    conn.close()

    for title, date in songs:
        listbox.insert(tk.END, f"{title} - {date}")

    def select_song():
        selection = listbox.curselection()
        if not selection:
            return
        title = listbox.get(selection[0]).split(" - ")[0]

        conn = sqlite3.connect("laufey_songs.db")
        cursor = conn.cursor()
        cursor.execute("SELECT title, release_date, lyrics FROM songs WHERE title=?", (title,))
        result = cursor.fetchone()
        conn.close()

        if result:
            selected_song["title"] = result[0]
            selected_song["release_date"] = result[1]
            selected_song["lyrics"] = result[2]
            load_frame1()

    # Button to go back and display selection
    tk.Button(frame2, text="Select & Back", command=select_song,
              font=("Arial", 12), bg="#B99095", fg="white").pack(pady=10)

# Frame definitions
frame1 = tk.Frame(root, width=500, height=600, bg=background_colour)
frame2 = tk.Frame(root, bg=background_colour)
for frame in (frame1, frame2):
    frame.grid(row=0, column=0, sticky='nsew')

load_frame1()
root.mainloop()
