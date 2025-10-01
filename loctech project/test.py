import tkinter as tk
import sqlite3
from PIL import Image, ImageTk
import pygame
import os
from tkinter import messagebox, filedialog
import threading
import time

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
selected_song_data = {"title": "", "release_date": "", "lyrics": "", "file_path": ""}

# Music player variables
pygame.mixer.init()
is_playing = False
is_paused = False
current_position = 0
song_length = 0
position_var = None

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

if 'file_path' not in column_names:
    # Add file_path column if it doesn't exist
    cursor.execute("ALTER TABLE songs ADD COLUMN file_path TEXT")

# Insert sample songs
songs = [
    ("From The Start", "2023-06-14", "Don't you notice how I get quiet when there's no one else around...", ""),
    ("Let You Break My Heart Again", "2020-10-09", "Some day someone will like me like I like you...", ""),
    ("Valentine", "2022-02-14", "I've rejected affection for years and years...", ""),
    ("Night Light", "2022-09-30", "In the glow of your night light, I feel safe and sound, wrapped in warmth that I have found", "")
]

try:
    cursor.executemany("INSERT OR IGNORE INTO songs (title, release_date, lyrics, file_path) VALUES (?, ?, ?, ?)", songs)
except sqlite3.OperationalError as e:
    print(f"Database error: {e}")
    # If there's still an error, recreate the table
    cursor.execute("DROP TABLE IF EXISTS songs")
    cursor.execute("""
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            release_date TEXT NOT NULL,
            lyrics TEXT,
            file_path TEXT
        )
    """)
    cursor.executemany("INSERT INTO songs (title, release_date, lyrics, file_path) VALUES (?, ?, ?, ?)", songs)

conn.commit()
conn.close()

# Music player functions
def play_song():
    global is_playing, is_paused
    if selected_song_data["file_path"] and os.path.exists(selected_song_data["file_path"]):
        try:
            if is_paused:#logic 
                pygame.mixer.music.unpause()
                is_paused = False
            else:
                pygame.mixer.music.load(selected_song_data["file_path"])
                pygame.mixer.music.play()
            is_playing = True
            update_play_button()
        except pygame.error as e:
            messagebox.showerror("Error", f"Could not play song: {e}")
    else:
        messagebox.showwarning("No File", "No MP3 file found for this song. Please add the file path.")

def pause_song():
    global is_playing, is_paused
    if is_playing:
        pygame.mixer.music.pause()
        is_paused = True
        is_playing = False
        update_play_button()

def stop_song():
    global is_playing, is_paused
    pygame.mixer.music.stop()
    is_playing = False
    is_paused = False
    update_play_button()

def update_play_button():
    # This will be called to update button text
    pass

def add_song_file():
    if selected_song_data["title"]:
        file_path = filedialog.askopenfilename(
            title=f"Select MP3 file for '{selected_song_data['title']}'",
            filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")]
        )
        if file_path:
            # Update database with file path
            conn = sqlite3.connect("laufey_songs.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE songs SET file_path=? WHERE title=?", 
                         (file_path, selected_song_data["title"]))
            conn.commit()
            conn.close()
            
            selected_song_data["file_path"] = file_path
            messagebox.showinfo("Success", f"Added MP3 file for '{selected_song_data['title']}'")
            load_frame1()  # Refresh to show player controls
    else:
        messagebox.showwarning("No Song Selected", "Please select a song first.")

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

    # Enable mouse wheel scrolling (cross-platform)
    def on_mousewheel(event):
        if event.delta:  # Windows
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        else:  # Linux
            if event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")
    
    def on_shift_mousewheel(event):
        if event.delta:  # Windows
            canvas.xview_scroll(int(-1*(event.delta/120)), "units")
        else:  # Linux
            if event.num == 4:
                canvas.xview_scroll(-1, "units")
            elif event.num == 5:
                canvas.xview_scroll(1, "units")
    
    # Bind mouse wheel events (cross-platform)
    canvas.bind("<MouseWheel>", on_mousewheel)  # Windows
    canvas.bind("<Button-4>", on_mousewheel)    # Linux
    canvas.bind("<Button-5>", on_mousewheel)    # Linux
    canvas.bind("<Shift-MouseWheel>", on_shift_mousewheel)  # Windows
    canvas.bind("<Shift-Button-4>", on_shift_mousewheel)    # Linux
    canvas.bind("<Shift-Button-5>", on_shift_mousewheel)    # Linux
    
    # Focus canvas to receive mouse events
    canvas.focus_set()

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

    # Add MP3 file button
    tk.Button(scrollable_frame, text='Add MP3 Files', font=("arial", 12), bg="#8B7355",
              fg="white", cursor="hand2", activebackground="#A0522D",
              activeforeground="white", command=add_song_file).pack(pady=5)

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
        
        # Music player controls
        if selected_song_data["file_path"] and os.path.exists(selected_song_data["file_path"]):
            player_frame = tk.Frame(song_info_frame, bg="#f5a898")
            player_frame.pack(pady=10)
            
            # Player buttons
            play_btn = tk.Button(player_frame, text="▶ Play", command=play_song, 
                               font=("arial", 10), bg="#4CAF50", fg="white", width=8)
            play_btn.pack(side="left", padx=5)
            
            pause_btn = tk.Button(player_frame, text="⏸ Pause", command=pause_song,
                                font=("arial", 10), bg="#FF9800", fg="white", width=8)
            pause_btn.pack(side="left", padx=5)
            
            stop_btn = tk.Button(player_frame, text="⏹ Stop", command=stop_song,
                               font=("arial", 10), bg="#F44336", fg="white", width=8)
            stop_btn.pack(side="left", padx=5)
            
            # Store button references for updates
            global play_button, pause_button, stop_button
            play_button = play_btn
            pause_button = pause_btn
            stop_button = stop_btn
            
            def update_play_button():
                if is_playing:
                    play_btn.config(text="⏸ Playing", state="disabled")
                    pause_btn.config(state="normal")
                elif is_paused:
                    play_btn.config(text="▶ Resume", state="normal")
                    pause_btn.config(state="disabled")
                else:
                    play_btn.config(text="▶ Play", state="normal")
                    pause_btn.config(state="normal")
            
            # Update the global function
            globals()['update_play_button'] = update_play_button
            
        else:
            tk.Label(song_info_frame, text="No MP3 file found - Click 'Add MP3 Files' to add", 
                    bg="#f5a898", fg='red', font=("arial", 10)).pack(pady=5)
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

    # Enable mouse wheel scrolling (cross-platform)
    def on_mousewheel2(event):
        if event.delta:  # Windows
            canvas2.yview_scroll(int(-1*(event.delta/120)), "units")
        else:  # Linux
            if event.num == 4:
                canvas2.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas2.yview_scroll(1, "units")
    
    def on_shift_mousewheel2(event):
        if event.delta:  # Windows
            canvas2.xview_scroll(int(-1*(event.delta/120)), "units")
        else:  # Linux
            if event.num == 4:
                canvas2.xview_scroll(-1, "units")
            elif event.num == 5:
                canvas2.xview_scroll(1, "units")
    
    # Bind mouse wheel events (cross-platform)
    canvas2.bind("<MouseWheel>", on_mousewheel2)  # Windows
    canvas2.bind("<Button-4>", on_mousewheel2)    # Linux
    canvas2.bind("<Button-5>", on_mousewheel2)    # Linux
    canvas2.bind("<Shift-MouseWheel>", on_shift_mousewheel2)  # Windows
    canvas2.bind("<Shift-Button-4>", on_shift_mousewheel2)    # Linux
    canvas2.bind("<Shift-Button-5>", on_shift_mousewheel2)    # Linux
    
    # Focus canvas to receive mouse events
    canvas2.focus_set()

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
            if listbox.curselection():  # Check if there's a selection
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
                    selected_song_data["lyrics"] = result[2] or "Lyrics not available"
        except (tk.TclError, IndexError):
            # Handle case where no selection is made or invalid selection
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