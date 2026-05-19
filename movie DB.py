
import requests
import tkinter as tk
from tkinter import Entry, Button, Frame, Scrollbar, Text, Label, messagebox, Listbox
from PIL import Image, ImageTk
import threading

# ====================== CONFIG ======================
movie_data_list = []
api_key = "7ed586baab52a5c1628b0efd82cfe3c4"

mock_movies = [
    {"title": "Inception", "release_date": "2010-07-16", "overview": "A thief who steals corporate secrets through dream-sharing is given the inverse task...", "cast": ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Tom Hardy"]},
    {"title": "Avengers: Endgame", "release_date": "2019-04-26", "overview": "After Thanos, the Avengers assemble for one final stand.", "cast": ["Robert Downey Jr.", "Chris Evans", "Scarlett Johansson"]},
    {"title": "Interstellar", "release_date": "2014-11-07", "overview": "A team of explorers travel through a wormhole in space.", "cast": ["Matthew McConaughey", "Anne Hathaway"]},
    {"title": "The Dark Knight", "release_date": "2008-07-18", "overview": "Batman faces the Joker in Gotham.", "cast": ["Christian Bale", "Heath Ledger"]},
    {"title": "Dune: Part Two", "release_date": "2024-03-01", "overview": "Paul Atreides unites with Chani...", "cast": ["Timothée Chalamet", "Zendaya"]},
]

# ====================== HELPER FUNCTIONS ======================
def switch_to_frame(frame):
    frame.tkraise()

def go_to_main_page():
    switch_to_frame(main_frame)

def show_about_info():
    messagebox.showinfo("About", "Movie Recommendation App\nBuilt with Tkinter & TMDb API (Hybrid)")

# ====================== API ======================
def fetch_movies(query):
    try:
        url = "https://api.themoviedb.org/3/search/movie"
        params = {'api_key': api_key, 'query': query}
        response = requests.get(url, params=params, timeout=6)
        if response.status_code == 200:
            results = response.json().get('results', [])
            if results:
                return results[:12]
    except Exception as e:
        print("API Error:", e)
    return mock_movies  # fallback

# ====================== HANDLERS ======================
def handle_search():
    query = search_entry.get().strip()
    if not query:
        messagebox.showwarning("Warning", "Please enter a movie name!")
        return

    movie_listbox.delete(0, tk.END)
    movie_listbox.insert(tk.END, "Searching...")

    def search_thread():
        global movie_data_list
        movie_data_list = fetch_movies(query)
        app.after(0, lambda: update_movie_list(movie_data_list))

    threading.Thread(target=search_thread, daemon=True).start()


def handle_selection(event):
    selected = movie_listbox.curselection()
    if not selected:
        return

    info_text.config(state=tk.NORMAL)
    info_text.delete(1.0, tk.END)
    info_text.insert(tk.END, "Loading details...\n")
    info_text.config(state=tk.DISABLED)

    def load_thread():
        movie = movie_data_list[selected[0]]
        app.after(0, lambda: display_movie_info(movie))

    threading.Thread(target=load_thread, daemon=True).start()


def display_movie_info(movie):
    info_text.config(state=tk.NORMAL)
    info_text.delete(1.0, tk.END)
    info_text.insert(tk.END, f"Title: {movie.get('title') or movie.get('Title', 'N/A')}\n")
    info_text.insert(tk.END, f"Release Date: {movie.get('release_date') or movie.get('Year', 'N/A')}\n\n")
    info_text.insert(tk.END, f"Overview:\n{movie.get('overview', 'No overview available.')}\n\n")
    
    cast = movie.get('cast', [])
    if cast:
        info_text.insert(tk.END, "Cast:\n")
        for actor in cast[:8]:
            info_text.insert(tk.END, f"• {actor}\n")
    info_text.config(state=tk.DISABLED)


def update_movie_list(movies):
    movie_listbox.delete(0, tk.END)
    if not movies:
        movie_listbox.insert(tk.END, "No results found")
        return
    for movie in movies:
        title = movie.get('title') or movie.get('Title', 'Unknown')
        movie_listbox.insert(tk.END, title)


# ====================== GUI SETUP ======================
app = tk.Tk()
app.title("Movie Recommendation App")
app.geometry("720x580")
app.resizable(False, False)

# Welcome Frame
welcome_frame = Frame(app, bg="black")
welcome_frame.place(x=0, y=0, width=720, height=580)

Label(welcome_frame, text="🎬 Welcome to Movie Hub 🎬", font=("Arial", 24, "bold"), bg="black", fg="red").pack(pady=80)
Button(welcome_frame, text="Start Exploring", command=go_to_main_page, font=("Arial", 14), bg="#ff3333", fg="white", width=20, height=2).pack(pady=20)
Button(welcome_frame, text="About This App", command=show_about_info, font=("Arial", 12), bg="#333333", fg="white").pack()

# Main Frame
main_frame = Frame(app, bg="black")
main_frame.place(x=0, y=0, width=720, height=580)

Label(main_frame, text="🎬 MOVIE Hub 🎬", font=('Arial', 26, 'bold'), bg="black", fg="red").pack(pady=10)

# Search
sf = Frame(main_frame, bg="black")
sf.pack(pady=10)
search_entry = Entry(sf, font=('Arial', 13), width=40, bd=5)
search_entry.pack(side="left", padx=10)
Button(sf, text="Search", command=handle_search, bg="#ffcc00", font=("Arial", 12), width=10).pack(side="left")

# Content
content_frame = Frame(main_frame, bg="black")
content_frame.pack(fill="both", expand=True, padx=15, pady=10)

movie_listbox = Listbox(content_frame, font=('Arial', 11), bg="#1f1f1f", fg="white", width=35)
movie_listbox.pack(side="left", fill="y", padx=(0,10))
movie_listbox.bind("<<ListboxSelect>>", handle_selection)

info_frame = Frame(content_frame, bg="black")
info_frame.pack(side="left", fill="both", expand=True)
info_text = Text(info_frame, wrap="word", font=('Arial', 10), bg="#1f1f1f", fg="white")
info_text.pack(side="left", fill="both", expand=True)
Scrollbar(info_frame, command=info_text.yview).pack(side="right", fill="y")
info_text.config(yscrollcommand=Scrollbar(info_frame, command=info_text.yview).set)  # Fixed

# Poster
poster_label = Label(main_frame, bg="black", text="Movie Poster Area\n(Real version would show image)", fg="yellow", height=15)
poster_label.pack(pady=10)

switch_to_frame(welcome_frame)
app.mainloop()