import tkinter as tk
from tkinter import messagebox, Scrollbar
import sqlite3
from PIL import ImageTk

# Initialize main app window
root = tk.Tk()
root.title("autumn for laufey") 
root.eval("tk::PlaceWindow . center")
x = root.winfo_screenmmwidth() // 2
y = int(root.winfo_screenheight() * 0.2)
root.geometry('500x500+' + str(x) + '+' + str(y))

background_colour = "#fcb5ac"

# DB setup (creates if not exist)
def initialize_db():
    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            release_date TEXT NOT NULL
        )
    """)
    songs = [
        ("From The Start", "2023-06-14"),
        ("Let You Break My Heart Again", "2020-10-09"),
        ("Valentine", "2022-02-14"),
        ("Falling Behind", "2021-04-30"),
        ("Promise", "2023-04-14"),
        ("Lovesick", "2021-08-26"),
        ("Everything I Know About Love", "2022-08-26")
        

    ]
    cursor.executemany("INSERT OR IGNORE INTO songs (title, release_date) VALUES (?, ?)", songs)
    conn.commit()
    conn.close()
    

# Fetch all songs
def fetch_songs():
    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, release_date FROM songs")
    songs = cursor.fetchall()
    conn.close()
    return songs

# Search for songs
def search_song(title):
    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, release_date FROM songs WHERE title LIKE ?", (f"%{title}%",))
    result = cursor.fetchall()
    conn.close()
    return result

# Frame 1 setup
def load_frame1():
    frame1.tkraise()
    frame1.pack_propagate(False)
    logo_img = ImageTk.PhotoImage(file="laufey image 3.png")
    logo_widget = tk.Label(frame1, image=logo_img, bg=background_colour)
    logo_widget.image = logo_img
    logo_widget.pack()

    tk.Label(frame1, text="pick a song",
             bg=background_colour, fg='white',
             font=("arial", 14)).pack()

    tk.Button(frame1, text='browse songs',
              font=("arial", 14),
              bg="#B99095", fg="white",
              cursor="hand2",
              activebackground="#B5E5CF",
              activeforeground="black",
              command=load_frame2).pack(pady=20)

# Frame 2 setup (Database view)
def load_frame2():
    frame2.tkraise()
    entry.delete(0, tk.END)
    listbox.delete(0, tk.END)
    for title, date in fetch_songs():
        listbox.insert(tk.END, f"{title} - {date}")

def do_search():
    title = entry.get().strip()
    listbox.delete(0, tk.END)
    if not title:
        messagebox.showwarning("Error", "Please enter a song name.")
        return
    results = search_song(title)
    if results:
        for res in results:
            listbox.insert(tk.END, f"{res[0]} - {res[1]}")
    else:
        listbox.insert(tk.END, "No matching songs found.")

# GUI setup
initialize_db()

frame1 = tk.Frame(root, width=500, height=500, bg=background_colour)
frame2 = tk.Frame(root, width=500, height=500, bg=background_colour)

for frame in (frame1, frame2):
    frame.grid(row=0, column=0, sticky="news")

# Frame 2 widgets
entry = tk.Entry(frame2, font=("Arial", 12))
entry.pack(pady=(10, 5))

tk.Button(frame2, text="Search Song", command=do_search,
          bg="#B99095", fg="white", font=("header_font", 12),
          cursor="hand2").pack(pady=(0, 10))

list_frame = tk.Frame(frame2)
list_frame.pack()

scrollbar = Scrollbar(list_frame, orient=tk.VERTICAL)
listbox = tk.Listbox(list_frame, width=50, height=16, yscrollcommand=scrollbar.set)
scrollbar.config(command=listbox.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
listbox.pack(side=tk.LEFT, fill=tk.BOTH)

tk.Button(frame2, text="Back", command=load_frame1,
          font=("Arial", 12), bg="#d9a5b3",
          cursor="hand2").pack(pady=10)

load_frame1()
root.mainloop()


