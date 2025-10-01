import tkinter as tk
import sqlite3
from PIL import Image, ImageTk
# Removed pygame import as it's not used in the code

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

# Check if table exists and has the correct schema
cursor.execute("PRAGMA table_info(songs)")
columns = cursor.fetchall()
column_names = [column[1] for column in columns]

if not columns:
    # Table doesn't exist, create it
    cursor.execute("""
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            release_date TEXT NOT NULL,
            lyrics TEXT
        )
    """)
elif 'lyrics' not in column_names:
    # Table exists but missing lyrics column, add it
    cursor.execute("ALTER TABLE songs ADD COLUMN lyrics TEXT")

# Insert sample songs
songs = [
    ("From The Start", "2023-06-14", "Don't you notice how I get quiet when there's no one else around..."),
    ("Let You Break My Heart Again", "2020-10-09", "Some day someone will like me like I like you..."),
    ("Valentine", "2022-02-14", "I've rejected affection for years and years..."),
    ("Night Light", "2022-09-30", "In the glow of your night light, I feel safe and sound, wrapped in warmth that I have found...")
]

try:
    cursor.executemany("INSERT OR IGNORE INTO songs (title, release_date, lyrics) VALUES (?, ?, ?)", songs)
except sqlite3.OperationalError as e:
    print(f"Database error: {e}")
    # If there's still an error, recreate the table
    cursor.execute("DROP TABLE IF EXISTS songs")
    cursor.execute("""
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            release_date TEXT NOT NULL,
            lyrics TEXT
        )
    """)
    cursor.executemany("INSERT INTO songs (title, release_date, lyrics) VALUES (?, ?, ?)", songs)

conn.commit()
conn.close()

def load_frame1():
    frame1.tkraise()
    
    # Clear existing widgets in frame1
    for widget in frame1.winfo_children():
        widget.destroy()

    # Create main frame for both scrollbars
    main_frame = tk.Frame(frame1, bg=background_colour)
    main_frame.pack(fill="both", expand=True)

    # Create canvas with both scrollbars
    canvas = tk.Canvas(main_frame, bg=background_colour, highlightthickness=0)
    v_scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
    h_scrollbar = tk.Scrollbar(main_frame, orient="horizontal", command=canvas.xview)
    scrollable_frame = tk.Frame(canvas, bg=background_colour)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

    # Pack scrollbars and canvas
    canvas.grid(row=0, column=0, sticky="nsew")
    v_scrollbar.grid(row=0, column=1, sticky="ns")
    h_scrollbar.grid(row=1, column=0, sticky="ew")

    # Configure grid weights
    main_frame.grid_rowconfigure(0, weight=1)
    main_frame.grid_columnconfigure(0, weight=1)

    # Enable mouse wheel scrolling
    def on_mousewheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def on_shift_mousewheel(event):
        canvas.xview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas.bind("<MouseWheel>", on_mousewheel)
    canvas.bind("<Shift-MouseWheel>", on_shift_mousewheel)

    # Load image with error handling
    try:
        logo_img = Image.open("laufey image 3.png")
        logo_img = logo_img.resize((200, 200), Image.Resampling.LANCZOS)  # Resize if needed
        logo_photo = ImageTk.PhotoImage(logo_img)
        logo_widget = tk.Label(scrollable_frame, image=logo_photo, bg=background_colour)
        logo_widget.image = logo_photo  # Prevent garbage collection
        logo_widget.pack(pady=10)
    except FileNotFoundError:
        tk.Label(scrollable_frame, text="Image not found: laufey image 3.png", 
                bg=background_colour, fg="red", font=("arial", 10)).pack(pady=10)
    except Exception as e:
        tk.Label(scrollable_frame, text=f"Error loading image: {str(e)}", 
                bg=background_colour, fg="red", font=("arial", 10)).pack(pady=10)

    tk.Label(scrollable_frame, text="Welcome to Autumn for Laufey",
             bg=background_colour, fg='white', font=("arial", 16, "bold")).pack(pady=5)

    tk.Label(scrollable_frame, text="Pick a song to explore the lyrics and release date",
             bg=background_colour, fg='white', font=("arial", 12)).pack(pady=5)

    tk.Button(scrollable_frame, text='Browse Songs', font=("arial", 14), bg="#B99095",
              fg="white", cursor="hand2", activebackground="#B5E5CF",
              activeforeground="black", command=load_frame2).pack(pady=10)

    # Lyrics display section
    if selected_song_data["title"]:
        # Create a separator line
        separator_frame = tk.Frame(scrollable_frame, bg="#B99095", height=2)
        separator_frame.pack(fill="x", pady=10, padx=20)
        
        # Song title and info section
        song_info_frame = tk.Frame(scrollable_frame, bg="#f5a898", relief="raised", bd=2)
        song_info_frame.pack(fill="x", pady=10, padx=20)
        
        tk.Label(song_info_frame, text="♪ Now Playing ♪", 
                bg="#f5a898", fg='#8B4513', font=("arial", 12, "bold")).pack(pady=5)
        
        tk.Label(song_info_frame, text=f"{selected_song_data['title']}", 
                bg="#f5a898", fg='black', font=("arial", 16, "bold")).pack(pady=2)
        
        tk.Label(song_info_frame, text=f"Released: {selected_song_data['release_date']}", 
                bg="#f5a898", fg='#555555', font=("arial", 10)).pack(pady=2)
        
        # Lyrics section with better styling
        lyrics_frame = tk.Frame(scrollable_frame, bg="#fff5f5", relief="sunken", bd=2)
        lyrics_frame.pack(fill="both", expand=True, pady=10, padx=20)
        
        tk.Label(lyrics_frame, text="Lyrics:", 
                bg="#fff5f5", fg='#8B4513', font=("arial", 14, "bold")).pack(anchor="w", padx=10, pady=(10,5))
        
        # Create a text widget for better lyrics display with scrolling
        lyrics_text = tk.Text(lyrics_frame, bg="#fff5f5", fg='black', 
                             font=("arial", 11), wrap="word", height=8,
                             relief="flat", bd=0, padx=10, pady=5)
        lyrics_scrollbar = tk.Scrollbar(lyrics_frame, orient="vertical", command=lyrics_text.yview)
        lyrics_text.configure(yscrollcommand=lyrics_scrollbar.set)
        
        lyrics_text.insert("1.0", selected_song_data["lyrics"])
        lyrics_text.config(state="disabled")  # Make it read-only
        
        lyrics_text.pack(side="left", fill="both", expand=True, padx=10, pady=(0,10))
        lyrics_scrollbar.pack(side="right", fill="y", pady=(0,10))



def load_frame2():
    frame2.tkraise()
    for widget in frame2.winfo_children():
        widget.destroy()

    # Create main frame for both scrollbars
    main_frame2 = tk.Frame(frame2, bg=background_colour)
    main_frame2.pack(fill="both", expand=True)

    # Create canvas with both scrollbars
    canvas2 = tk.Canvas(main_frame2, bg=background_colour, highlightthickness=0)
    v_scrollbar2 = tk.Scrollbar(main_frame2, orient="vertical", command=canvas2.yview)
    h_scrollbar2 = tk.Scrollbar(main_frame2, orient="horizontal", command=canvas2.xview)
    scrollable_frame2 = tk.Frame(canvas2, bg=background_colour)

    scrollable_frame2.bind(
        "<Configure>",
        lambda e: canvas2.configure(scrollregion=canvas2.bbox("all"))
    )

    canvas2.create_window((0, 0), window=scrollable_frame2, anchor="nw")
    canvas2.configure(yscrollcommand=v_scrollbar2.set, xscrollcommand=h_scrollbar2.set)

    # Pack scrollbars and canvas
    canvas2.grid(row=0, column=0, sticky="nsew")
    v_scrollbar2.grid(row=0, column=1, sticky="ns")
    h_scrollbar2.grid(row=1, column=0, sticky="ew")

    # Configure grid weights
    main_frame2.grid_rowconfigure(0, weight=1)
    main_frame2.grid_columnconfigure(0, weight=1)

    # Enable mouse wheel scrolling
    def on_mousewheel2(event):
        canvas2.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def on_shift_mousewheel2(event):
        canvas2.xview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas2.bind("<MouseWheel>", on_mousewheel2)
    canvas2.bind("<Shift-MouseWheel>", on_shift_mousewheel2)

    tk.Label(scrollable_frame2, text="Select a Laufey Song", font=("Arial", 16), bg=background_colour, fg="white").pack(pady=10)

    # Search functionality
    search_frame = tk.Frame(scrollable_frame2, bg=background_colour)
    search_frame.pack(pady=10)

    tk.Label(search_frame, text="Search Songs:", font=("Arial", 12), bg=background_colour, fg="white").pack(side="left", padx=(0,5))
    
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_frame, textvariable=search_var, font=("Arial", 12), width=25)
    search_entry.pack(side="left", padx=5)

    # Get all songs from database
    conn = sqlite3.connect("laufey_songs.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, release_date FROM songs")
    all_songs = cursor.fetchall()
    conn.close()

    listbox = tk.Listbox(scrollable_frame2, font=("Arial", 12), width=50, height=12)
    
    # Function to update listbox based on search
    def update_listbox():
        search_term = search_var.get().lower()
        listbox.delete(0, tk.END)
        
        for title, release_date in all_songs:
            if search_term in title.lower():
                listbox.insert(tk.END, f"{title} - {release_date}")
    
    # Initial population of listbox
    update_listbox()
    
    # Bind search entry to update function
    search_var.trace("w", lambda name, index, mode: update_listbox())
    
    listbox.pack(pady=10)

    # Clear search button
    tk.Button(search_frame, text="Clear", command=lambda: search_var.set(""), 
             font=("Arial", 10), bg="#B99095", fg="white").pack(side="left", padx=5)

    def on_song_select(event):
        try:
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
        except tk.TclError:
            # Handle case where no selection is made
            pass

    listbox.bind("<<ListboxSelect>>", on_song_select)

    tk.Button(scrollable_frame2, text="Back", command=load_frame1, font=("Arial", 12), bg="#B99095",
              fg="white", activebackground="#B5E5CF").pack(pady=10)

# Frame setup
frame1 = tk.Frame(root, width=500, height=600, bg=background_colour)
frame2 = tk.Frame(root, bg=background_colour)
for frame in (frame1, frame2):
    frame.grid(row=0, column=0, sticky='nsew')

# Configure grid weights for proper resizing
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

load_frame1()

# Run app
root.mainloop()