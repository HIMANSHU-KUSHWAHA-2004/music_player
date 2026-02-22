import os
import tkinter as tk
from tkinter import filedialog

import pygame
from PIL import Image, ImageTk

pygame.mixer.init()

# Playback state
is_playing = False
is_paused = False
current_song = None
playback_position = 0.0
song_positions = {}
song_lengths = {}
dictionary = {}


def get_active_song_name():
    active = listbox.get(tk.ACTIVE).strip() if listbox.size() else ""
    if active:
        return active

    selection = listbox.curselection()
    if selection:
        return listbox.get(selection[0]).strip()

    return ""


def calculate_current_position():
    """Return absolute playback position in seconds."""
    if not is_playing:
        return playback_position

    pos_ms = pygame.mixer.music.get_pos()
    if pos_ms < 0:
        return playback_position

    return playback_position + (pos_ms / 1000.0)


def update_toggle_icon():
    if is_playing:
        toggle_but.config(image=icon_pause)
    else:
        toggle_but.config(image=icon_play)


def play_song(restart=False):
    global is_playing, is_paused, current_song, playback_position

    selected_song_name = get_active_song_name()
    if not selected_song_name or selected_song_name not in dictionary:
        return

    path = dictionary[selected_song_name]

    # Resume paused current song.
    if is_paused and current_song == path and not restart:
        pygame.mixer.music.unpause()
        is_paused = False
        is_playing = True
        update_toggle_icon()
        return

    if is_playing:
        stop_song(keep_position=True)

    if restart:
        playback_position = 0.0
        song_positions[path] = 0.0
    elif path in song_positions:
        playback_position = max(0.0, song_positions[path])
    else:
        playback_position = 0.0

    pygame.mixer.music.load(path)
    pygame.mixer.music.play(start=playback_position)

    if path not in song_lengths:
        song_lengths[path] = pygame.mixer.Sound(path).get_length()

    is_playing = True
    is_paused = False
    current_song = path
    update_toggle_icon()


def pause_song():
    global is_playing, is_paused, playback_position
    if not is_playing:
        return

    playback_position = calculate_current_position()
    if current_song:
        song_positions[current_song] = playback_position

    pygame.mixer.music.pause()
    is_playing = False
    is_paused = True
    update_toggle_icon()


def stop_song(keep_position=False):
    global is_playing, is_paused, playback_position

    if is_playing:
        current_pos = calculate_current_position()
        if current_song:
            song_positions[current_song] = current_pos if keep_position else 0.0
    elif is_paused and current_song:
        song_positions[current_song] = playback_position if keep_position else 0.0

    playback_position = song_positions.get(current_song, 0.0)
    pygame.mixer.music.stop()
    is_playing = False
    is_paused = False
    update_toggle_icon()


def seek_forward():
    global playback_position, is_playing, is_paused
    if not current_song or (not is_playing and not is_paused):
        return

    current_pos = calculate_current_position()
    max_len = song_lengths.get(current_song, current_pos + 10.0)
    new_pos = min(current_pos + 10.0, max_len)

    playback_position = new_pos
    song_positions[current_song] = new_pos
    pygame.mixer.music.load(current_song)
    pygame.mixer.music.play(start=new_pos)

    is_playing = True
    is_paused = False
    update_toggle_icon()


def seek_backward():
    global playback_position, is_playing, is_paused
    if not current_song or (not is_playing and not is_paused):
        return

    current_pos = calculate_current_position()
    new_pos = max(0.0, current_pos - 10.0)

    playback_position = new_pos
    song_positions[current_song] = new_pos
    pygame.mixer.music.load(current_song)
    pygame.mixer.music.play(start=new_pos)

    is_playing = True
    is_paused = False
    update_toggle_icon()


def previous_song():
    if listbox.size() == 0:
        return

    current_index = listbox.curselection()[0] if listbox.curselection() else 0
    previous_index = (current_index - 1) % listbox.size()
    listbox.select_clear(0, tk.END)
    listbox.select_set(previous_index)
    listbox.activate(previous_index)
    play_song(restart=True)


def next_song():
    if listbox.size() == 0:
        return

    current_index = listbox.curselection()[0] if listbox.curselection() else 0
    next_index = (current_index + 1) % listbox.size()
    listbox.select_clear(0, tk.END)
    listbox.select_set(next_index)
    listbox.activate(next_index)
    play_song(restart=True)


def toggle_button():
    if is_playing:
        pause_song()
    else:
        play_song()


def fill(directory):
    if not os.path.isdir(directory):
        return FileExistsError

    try:
        files = [f for f in os.listdir(directory) if f.lower().endswith((".mp3", ".wav", ".ogg"))]
        files.sort(key=str.lower)

        global dictionary
        listbox.delete(0, tk.END)
        button1.destroy()
        dictionary = {}

        for file_name in files:
            file_path = os.path.join(directory, file_name)
            file_basename = os.path.basename(file_path)
            dictionary[file_basename] = file_path
            listbox.insert(tk.END, file_basename)

    except PermissionError:
        return PermissionError


def select_directory():
    directory = filedialog.askdirectory()
    if directory:
        fill(directory)


window = tk.Tk()
window.geometry("1000x600")
window.resizable(False, False)
window.title("Music Player")
window.config(background="#0f172a")

song_frame = tk.Frame(window, bg="#111827", highlightthickness=1, highlightbackground="#334155")
song_frame.place(x=550, y=80, height=520, width=450)

heading = tk.Label(
    window,
    text="SONG LIBRARY",
    font=("Georgia", 28, "bold"),
    bg="#0b1220",
    fg="#e2e8f0",
    borderwidth=0,
)
heading.place(x=550, y=0, width=450, height=80)

listbox = tk.Listbox(
    song_frame,
    bg="#0b1220",
    foreground="#f8fafc",
    selectmode=tk.SINGLE,
    relief="flat",
    bd=0,
    font=("Segoe UI", 14),
    selectbackground="#22c55e",
    selectforeground="#052e16",
    activestyle="none",
)
listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0), pady=8)

scrollbar = tk.Scrollbar(song_frame, orient=tk.VERTICAL, command=listbox.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 8), pady=8)
listbox.config(yscrollcommand=scrollbar.set)

button1 = tk.Button(
    song_frame,
    text="Select Folder",
    command=select_directory,
    font=("Segoe UI", 14, "bold"),
    foreground="#f8fafc",
    activebackground="#16a34a",
    background="#16a34a",
    activeforeground="#f8fafc",
    borderwidth=0,
    relief="flat",
    cursor="hand2",
)
button1.place(x=130, y=210, width=180, height=48)

bg_image = Image.open("pics/music.png").resize((550, 600), Image.LANCZOS)
photo = ImageTk.PhotoImage(bg_image)
img_frame = tk.Label(window, image=photo, bd=0)
img_frame.place(x=0, y=0, height=600, width=550)

icon_frame = tk.Frame(window, bg="#020617")
icon_frame.place(x=0, y=510, height=90, width=550)

pic_seek_back = ImageTk.PhotoImage(Image.open("pics/back.png"))
seek_back_btn = tk.Button(
    icon_frame,
    image=pic_seek_back,
    relief="flat",
    borderwidth=0,
    command=seek_backward,
    cursor="hand2",
    bg="#111827",
    activebackground="#1f2937",
)
seek_back_btn.place(x=0, y=0, width=110, height=90)

pic_prev = ImageTk.PhotoImage(Image.open("pics/previous.png"))
prev_btn = tk.Button(
    icon_frame,
    image=pic_prev,
    relief="flat",
    borderwidth=0,
    command=previous_song,
    cursor="hand2",
    bg="#111827",
    activebackground="#1f2937",
)
prev_btn.place(x=110, y=0, width=110, height=90)

icon_pause = ImageTk.PhotoImage(Image.open("pics/pause.png"))
icon_play = ImageTk.PhotoImage(Image.open("pics/play-button.png"))

toggle_but = tk.Button(
    icon_frame,
    image=icon_play,
    relief="flat",
    borderwidth=0,
    command=toggle_button,
    cursor="hand2",
    bg="#16a34a",
    activebackground="#22c55e",
)
toggle_but.place(x=220, y=0, width=110, height=90)

pic_seek_forward = ImageTk.PhotoImage(Image.open("pics/next-button.png"))
seek_forward_btn = tk.Button(
    icon_frame,
    image=pic_seek_forward,
    relief="flat",
    borderwidth=0,
    command=seek_forward,
    cursor="hand2",
    bg="#111827",
    activebackground="#1f2937",
)
seek_forward_btn.place(x=330, y=0, width=110, height=90)

pic_next = ImageTk.PhotoImage(Image.open("pics/next.png"))
next_btn = tk.Button(
    icon_frame,
    image=pic_next,
    relief="flat",
    borderwidth=0,
    command=next_song,
    cursor="hand2",
    bg="#111827",
    activebackground="#1f2937",
)
next_btn.place(x=440, y=0, width=110, height=90)

window.mainloop()
