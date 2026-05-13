import os
import time
import json
import random
import threading
from tkinter import *
import winsound

#Константи
IMG_PATH   = r"C:\Users\user\Desktop\python\курсова"
MELODY_DIR = "melodies"

C = {  # кольори
    "bg":    "#f0dfc8", "btn":   "#e9dfdd", "btn_h": "#d8cdca",
    "fg":    "#4d3c38", "panel": "#8a5b3d",
    "green": "#4dff91", "green_h":"#2dd45a",
    "red":   "#ff6b6b", "red_h": "#ff5252",
    "wkey":  "#f0ece8", "wkey_p":"#c8bdb8",
    "bkey":  "#2e1f1a", "bkey_p":"#5a3f38", "bkey_o":"#1a0f0c",
}

SB = {"font":("Arial",12,"bold"), "bg":C["btn"], "fg":C["fg"],
      "activebackground":C["btn_h"], "bd":2, "relief":"solid"}

WHITE_NOTES = [
    ("До",262),("Ре",294),("Мі",330),("Фа",349),("Соль",392),("Ля",440),("Сі",494),
    ("До",523),("Ре",587),("Мі",659),("Фа",698),("Соль",784),("Ля",880),("Сі",988),("До",1047),
]
BLACK_POS = [
    (0,277),(1,311),(3,370),(4,415),(5,466),(7,554),(8,622),(10,740),(11,831),(12,932),
]
NOTE_NAME = {f: n for n, f in WHITE_NOTES}
NOTE_NAME.update({f: "♯" for _, f in BLACK_POS})
BP_IDX = {pos: i for i, (pos, _) in enumerate(BLACK_POS)}

KB_WHITE = {'a':0,'s':1,'d':2,'f':3,'g':4,'h':5,'j':6,'k':7,'l':8,';':9,"'":10}
KB_BLACK = {'w':0,'e':1,'t':3,'y':4,'u':5}

KW, KH   = 46, 130
KBW, KBH = 28, 82
KOFF     = 3
PIANO_X  = 400 - (len(WHITE_NOTES) * KW) // 2

defff beep(freq, dur=180):
    threading.Thread(target=winsound.Beep, args=(freq, dur), daemon=True).start()

def darker(color, f=0.85):
    c = color.lstrip("#")
    return "#{:02x}{:02x}{:02x}".format(*(int(int(c[i:i+2],16)*f) for i in (0,2,4)))

def hover(btn):
    base, hov = btn.cget("bg"), darker(btn.cget("bg"))
    btn.bind("<Enter>", lambda e: btn.config(bg=hov))
    btn.bind("<Leave>", lambda e: btn.config(bg=base))

def rounded_rect(canvas, x1, y1, x2, y2, r=20):
    pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r, x2,y2-r, x2,y2,
           x2-r,y2, x1+r,y2, x1,y2, x1,y2-r, x1,y1+r, x1,y1]
    return canvas.create_polygon(pts, smooth=True, fill=C["bg"], outline=C["fg"], width=2)

def note_str(notes):
    return " ".join(NOTE_NAME.get(n, "?") for n in notes)

def set_text(widget, text):
    widget.config(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", text)
    widget.config(state="disabled")

#Файли мелодій
def save_melody(name, notes):
    os.makedirs(MELODY_DIR, exist_ok=True)
    with open(f"{MELODY_DIR}/{name}.json", "w", encoding="utf-8") as f:
        json.dump({"name": name, "notes": notes}, f, indent=4, ensure_ascii=False)

def load_melody(name):
    with open(f"{MELODY_DIR}/{name}.json", "r", encoding="utf-8") as f:
        return json.load(f)

def melody_exists(name):
    return os.path.exists(f"{MELODY_DIR}/{name}.json")

def find_duplicate(notes):
    os.makedirs(MELODY_DIR, exist_ok=True)
    for fn in os.listdir(MELODY_DIR):
        if fn.endswith(".json"):
            try:
                d = load_melody(fn[:-5])
                if d.get("notes") == notes:
                    return d.get("name", fn[:-5])
            except Exception:
                pass
    return None

#Вікно
Wind = Tk()
Wind.title("Piano Game")
Wind.geometry("800x600")
Wind.resizable(False, False)

# Інформаційне вікно про програму
def show_about():
    win = Toplevel(Wind)
    win.title("Про програму")
    win.geometry("390x280")
    win.configure(bg=C["bg"])
    win.grab_set()
    win.resizable(False, False)
    
    Label(win, text="Piano Game", font=("Arial",18,"bold"), 
          bg=C["bg"], fg=C["fg"]).pack(pady=10)
    
    Label(win, text="v1.0", font=("Arial",12), 
          bg=C["bg"], fg=C["fg"]).pack()
    
    text = """
Музична гра на основі Tkinter

Можливості:
• Створення та редагування мелодій
• Бібліотека збережених мелодій
• Гра на перевірку пам'яті

Керування:
Клавіші A-J для білих клавіш
Клавіші W, E, T, Y, U для чорних клавіш
Миш для натискання на піаніно
"""
    Label(win, text=text, font=("Arial",10), 
          bg=C["bg"], fg=C["fg"], justify="left").pack(padx=15, pady=10)
    
    Button(win, text="OK", command=win.destroy, **SB).pack(pady=10)

def popup(title, text, geo="320x140"):
    win = Toplevel(Wind)
    win.title(title); win.geometry(geo)
    win.configure(bg=C["bg"]); win.grab_set()
    Label(win, text=text, font=("Arial",12), bg=C["bg"], fg=C["fg"],
          justify="center").pack(pady=18)
    return win

def popup_ok(title, text, on_ok=None, geo="320x130"):
    win = popup(title, text, geo)
    def _ok(): win.destroy(); on_ok and on_ok()
    b = Button(win, text="OK", width=10, command=_ok, **SB)
    b.pack(pady=4); hover(b)

def popup_yn(title, text, on_yes, on_no=None, geo="380x160"):
    win = popup(title, text, geo)
    row = Frame(win, bg=C["bg"]); row.pack()
    bs  = dict(font=("Arial",11), bg=C["btn"], fg=C["fg"], relief="solid", bd=2)
    def _yes(): win.destroy(); on_yes()
    def _no():  win.destroy(); on_no and on_no()
    Button(row, text="Так", width=10, command=_yes, **bs).pack(side=LEFT, padx=10)
    Button(row, text="Ні",  width=10, command=_no,  **bs).pack(side=LEFT, padx=10)

#Навігація
FRAMES = []
create_melody_saved = False

def show_frame(frame=None, bind_fn=None):
    for f in FRAMES:
        try: f.pack_forget()
        except Exception: pass
    try: menu_canvas.pack_forget()
    except Exception: pass
    Wind.unbind("<KeyPress>"); Wind.unbind("<KeyRelease>")
    if frame is None:
        menu_canvas.pack()
    else:
        frame.pack(fill="both", expand=True)
    if bind_fn: bind_fn()

def show_menu():    show_frame()
def show_game():    show_frame(game_frame, lambda: (
    Wind.bind("<KeyPress>", game_key_handler),
))
def show_library():
    load_lib(); info_var.set("")
    show_frame(library_frame)
def show_create():
    global create_melody_saved
    melody.clear(); current_var.set(""); status_var.set(""); name_entry.delete(0, END)
    create_melody_saved = False
    show_frame(create_frame, lambda: (
        Wind.bind("<KeyPress>",   on_key_press),
        Wind.bind("<KeyRelease>", on_key_release),
    ))
def show_edit():
    show_frame(edit_frame, lambda: (
        Wind.bind("<KeyPress>",   on_edit_key_press),
        Wind.bind("<KeyRelease>", on_edit_key_release),
    ))

#Піаніно
def build_piano(parent, on_note):
    c = Canvas(parent, width=len(WHITE_NOTES)*KW+4, height=KH+4+KOFF,
               bg=C["panel"], highlightthickness=0)
    c.place(x=PIANO_X-2, y=110)
    wr, wl, wc, br, bc = [], [], [], [], []

    for i, (name, freq) in enumerate(WHITE_NOTES):
        x1, y1, x2, y2 = i*KW+2, 2, i*KW+KW, KH
        wc.append((x1,y1,x2,y2))
        r = c.create_rectangle(x1,y1,x2,y2, fill=C["wkey"], outline=C["fg"], width=1)
        l = c.create_text(x1+(KW-2)//2, y2-16, text=name, font=("Arial",7,"bold"), fill=C["fg"])

        def _p(e, r=r, l=l, i=i, f=freq):
            x1,y1,x2,y2 = wc[i]
            c.coords(r, x1,y1+KOFF,x2,y2+KOFF); c.coords(l, x1+(KW-2)//2, y2-16+KOFF)
            c.itemconfig(r, fill=C["wkey_p"]); on_note(f)
        def _r(e, r=r, l=l, i=i):
            x1,y1,x2,y2 = wc[i]
            c.coords(r, x1,y1,x2,y2); c.coords(l, x1+(KW-2)//2, y2-16)
            c.itemconfig(r, fill=C["wkey"])

        for item in (r, l):
            c.tag_bind(item, "<ButtonPress-1>",   _p)
            c.tag_bind(item, "<ButtonRelease-1>", _r)
        wr.append(r); wl.append(l)

    for pos, freq in BLACK_POS:
        x1, y1, x2, y2 = pos*KW+KW-KBW//2+2, 2, pos*KW+KW-KBW//2+2+KBW, 2+KBH
        bc.append((x1,y1,x2,y2))
        r   = c.create_rectangle(x1,y1,x2,y2, fill=C["bkey"], outline=C["bkey_o"], width=1)
        idx = len(br)

        def _p(e, r=r, idx=idx, f=freq):
            x1,y1,x2,y2 = bc[idx]
            c.coords(r, x1,y1+KOFF,x2,y2+KOFF); c.itemconfig(r, fill=C["bkey_p"]); on_note(f)
        def _r(e, r=r, idx=idx):
            x1,y1,x2,y2 = bc[idx]
            c.coords(r, x1,y1,x2,y2); c.itemconfig(r, fill=C["bkey"])

        c.tag_bind(r, "<ButtonPress-1>",   _p)
        c.tag_bind(r, "<ButtonRelease-1>", _r)
        br.append(r)

    return c, wr, wl, wc, br, bc


def make_kb_handlers(canvas, wr, wl, wc, br, bc, on_note):
    pressed = set()
    def _pw(idx, freq):
        x1,y1,x2,y2 = wc[idx]
        canvas.coords(wr[idx], x1,y1+KOFF,x2,y2+KOFF)
        canvas.coords(wl[idx], x1+(KW-2)//2, y2-16+KOFF)
        canvas.itemconfig(wr[idx], fill=C["wkey_p"]); on_note(freq)
    def _rw(idx):
        x1,y1,x2,y2 = wc[idx]
        canvas.coords(wr[idx], x1,y1,x2,y2); canvas.coords(wl[idx], x1+(KW-2)//2, y2-16)
        canvas.itemconfig(wr[idx], fill=C["wkey"])
    def _pb(ri, freq):
        x1,y1,x2,y2 = bc[ri]
        canvas.coords(br[ri], x1,y1+KOFF,x2,y2+KOFF); canvas.itemconfig(br[ri], fill=C["bkey_p"]); on_note(freq)
    def _rb(ri):
        x1,y1,x2,y2 = bc[ri]
        canvas.coords(br[ri], x1,y1,x2,y2); canvas.itemconfig(br[ri], fill=C["bkey"])

    def on_press(event):
        key = event.keysym.lower()
        if key in pressed: return
        pressed.add(key)
        if key in KB_WHITE:
            idx = KB_WHITE[key]
            if idx < len(WHITE_NOTES): _pw(idx, WHITE_NOTES[idx][1])
        elif key in KB_BLACK:
            ri = BP_IDX.get(KB_BLACK[key])
            if ri is not None: _pb(ri, BLACK_POS[ri][1])

    def on_release(event):
        key = event.keysym.lower()
        pressed.discard(key)
        if key in KB_WHITE:
            idx = KB_WHITE[key]
            if idx < len(wr): _rw(idx)
        elif key in KB_BLACK:
            ri = BP_IDX.get(KB_BLACK[key])
            if ri is not None: _rb(ri)

    return on_press, on_release


def make_notes_strip(parent):
    var = StringVar(); expanded = BooleanVar(value=False)

    entry = Entry(parent, textvariable=var, font=("Arial",13), width=30,
                  justify="center", state="readonly", relief="solid", bd=2,
                  bg="white", fg=C["fg"])
    entry.place(x=240, y=335)

    frm = Frame(parent, bg="white", relief="solid", bd=2)
    sb  = Scrollbar(frm); sb.pack(side="right", fill="y")
    txt = Text(frm, height=2, wrap="word", font=("Arial",11,"bold"),
               bg="white", fg=C["fg"], yscrollcommand=sb.set, relief="flat", bd=0)
    txt.pack(side="left", fill="both", expand=True, padx=5, pady=5)
    sb.config(command=txt.yview)
    txt.config(state="disabled")
    txt.tag_config("playing", background=C["red"], foreground="white")

    btn_ref = [None]
    def toggle():
        if expanded.get():
            expanded.set(False); frm.place_forget()
            entry.place(x=240, y=335); btn_ref[0].config(text="▼ Розгорнути")
        else:
            expanded.set(True); entry.place_forget()
            frm.place(x=240, y=335, width=280, height=60)
            btn_ref[0].config(text="▲ Звернути")

    btn = Button(parent, text="▼ Розгорнути", width=12,
                 font=("Arial",10,"bold"), bg=C["btn"], fg=C["fg"],
                 activebackground=C["btn_h"], bd=2, relief="solid", command=toggle)
    btn.place(x=570, y=335); btn_ref[0] = btn
    return var, txt, btn

#Меню
menu_canvas = Canvas(Wind, width=800, height=600, highlightthickness=0)
menu_canvas.pack()
_m_img = PhotoImage(file=f"{IMG_PATH}\\menu.png")
menu_canvas._img = _m_img
menu_canvas.create_image(0, 0, anchor="nw", image=_m_img)
rounded_rect(menu_canvas, 240, 20, 560, 140)
menu_canvas.create_text(400, 80, text="MENU", font=("Arial",28,"bold"), fill=C["fg"])

def exit_program():
    """Закрити програму з повідомленням"""
    popup_ok("Вихід", "До зустрічі!", geo="250x110", on_ok=Wind.destroy)

for label, cmd, y in [
    ("Створити мелодію",       lambda: show_create(), 180),
    ("Бібліотека мелодій",     lambda: show_library(), 250),
    ("Перевірка на уважність", lambda: show_game(),    320),
    ("Про програму",           lambda: show_about(),   390),
    ("Вийти з програми",       lambda: exit_program(), 520),
]:
    b = Button(Wind, text=label, width=25, font=("Arial",14,"bold"),
               bg=C["btn"], fg=C["fg"], activebackground=C["btn_h"],
               activeforeground=C["fg"], bd=2, highlightthickness=0, relief="solid")
    b._command = cmd
    base = b.cget("bg"); hov = darker(base)
    b.bind("<Enter>", lambda e, b=b, h=hov:   b.config(bg=h))
    b.bind("<Leave>", lambda e, b=b, ba=base: b.config(bg=ba))
    b.config(command=lambda b=b: b._command())
    menu_canvas.create_window(400, y, window=b)

#Довідка
def show_help():
    win = Toplevel(Wind)
    win.title("Клавіші керування"); win.configure(bg=C["bg"])
    win.resizable(False, False); win.grab_set()
    Label(win, text="Клавіші керування піаніно",
          font=("Arial",14,"bold"), bg=C["bg"], fg=C["fg"]).pack(pady=(16,8))

    rows = [
        ("Клавіша","Нота","Октава"),
        ("A","До","1-а"),("S","Ре","1-а"),("D","Мі","1-а"),("F","Фа","1-а"),
        ("G","Соль","1-а"),("H","Ля","1-а"),("J","Сі","1-а"),
        ("K","До","2-а"),("L","Ре","2-а"),(";","Мі","2-а"),("'","Фа","2-а"),
        ("W","До♯","1-а"),("E","Ре♯","1-а"),("T","Фа♯","1-а"),
        ("Y","Соль♯","1-а"),("U","Ля♯","1-а"),
    ]
    tf = Frame(win, bg=C["bg"]); tf.pack(padx=15, pady=5)
    for r, row in enumerate(rows):
        hdr = (r == 0)
        bg  = "#d8c8b8" if hdr else (C["bg"] if r%2==0 else "#e8d8c4")
        fnt = ("Arial",11,"bold") if hdr else ("Arial",11)
        for col, (txt, w) in enumerate(zip(row, [8,8,6])):
            Label(tf, text=txt, font=fnt, bg=bg, fg=C["fg"], width=w,
                  relief="solid" if hdr else "flat", bd=1 if hdr else 0
                  ).grid(row=r, column=col, padx=1, pady=1)

    Button(win, text="Зрозуміло", font=("Arial",11,"bold"),
           bg=C["btn"], fg=C["fg"], command=win.destroy).pack(pady=15)
    win.update_idletasks(); win.geometry("")

#Створення мелодії
melody = []

create_frame  = Frame(Wind)
_cf_img = PhotoImage(file=f"{IMG_PATH}\\frame.png")
create_canvas = Canvas(create_frame, width=800, height=600, highlightthickness=0)
create_canvas.pack(fill="both", expand=True)
create_canvas._img = _cf_img
create_canvas.create_image(0, 0, anchor="nw", image=_cf_img)
rounded_rect(create_canvas, 180, 20, 620, 90)
create_canvas.create_text(400, 55, text="Створення мелодії", font=("Arial",24,"bold"), fill=C["fg"])
create_canvas.create_text(145, 345, text="Мелодія:", font=("Arial",13,"bold"), fill="white", anchor="w")
create_canvas.create_text(145, 385, text="Назва:",   font=("Arial",13,"bold"), fill="white", anchor="w")

current_var, create_txt, _ = make_notes_strip(create_frame)

status_var = StringVar()
status_lbl = Label(create_frame, textvariable=status_var,
                   font=("Arial",12,"italic"), bg=C["panel"], fg="#f0dfc8")
status_lbl.place(x=200, y=413)

name_entry = Entry(create_frame, font=("Arial",13), width=30, justify="center",
                   relief="solid", bd=2, bg="white", fg=C["fg"])
name_entry.place(x=240, y=375)

def set_status(msg, ok=True):
    status_var.set(msg); status_lbl.config(fg=C["green"] if ok else C["red"])

def update_create_display():
    set_text(create_txt, note_str(melody)); create_txt.see("end")

def play_note(freq):
    beep(freq, 180); melody.append(freq)
    current_var.set(note_str(melody)); update_create_display()

#Видалення останньої ноти
def delete_last_note():
    if melody:
        melody.pop()
        current_var.set(note_str(melody))
        update_create_display()
        if melody:
            set_status(f"Видалено. Нот залишилось: {len(melody)}")
        else:
            set_status("Всі ноти видалені")
    else:
        set_status("⚠ Нічого видаляти!", False)

piano_c, wr, wl, wc, br, bc = build_piano(create_frame, play_note)
on_key_press, on_key_release = make_kb_handlers(piano_c, wr, wl, wc, br, bc, play_note)

def play_with_highlight(notes, txt_widget):
    full = note_str(notes)
    def _step(i=0):
        if i >= len(notes): return
        beep(notes[i], 300)
        start = sum(len(NOTE_NAME.get(notes[j],"?"))+1 for j in range(i))
        name  = NOTE_NAME.get(notes[i], "?")
        set_text(txt_widget, full)
        txt_widget.config(state="normal")
        txt_widget.tag_add("playing", f"1.{start}", f"1.{start+len(name)}")
        txt_widget.config(state="disabled")
        Wind.after(350, lambda: _step(i+1))
    _step()

def do_save(name, notes, win=None):
    global create_melody_saved
    if win: win.destroy()
    save_melody(name, notes)
    create_melody_saved = True
    set_status(f"✓ Мелодію «{name}» збережено!")

def try_save():
    name  = name_entry.get().strip()
    notes = melody.copy()
    if not notes: return set_status("Спочатку зіграйте кілька нот!", False)
    if not name:  return set_status("Введіть назву мелодії!", False)
    dup = find_duplicate(notes)
    if dup:
        popup_yn("Дублікат", f"Вже є така мелодія!\nПроект: «{dup}»\nЗберегти з новою назвою?",
                 on_yes=lambda: do_save(name, notes),
                 on_no =lambda: set_status("Збереження скасовано.", False))
        return
    if melody_exists(name):
        popup_yn("Замінити?", f"Мелодія «{name}» вже існує.\nЗамінити її?",
                 on_yes=lambda: do_save(name, notes),
                 on_no =lambda: set_status("Скасовано.", False))
    else:
        do_save(name, notes)

def clear_notes():
    melody.clear(); current_var.set(""); status_var.set(""); update_create_display()

def check_create_exit():

    if create_melody_saved:
        show_menu()
        return
    
    # Якщо є ноти - запитати
    if melody:
        popup_yn("Збереження мелодії", "Чи бажаєте зберегти мелодію?\nНадайте їй назву.",
                 on_yes=lambda: None, on_no=show_menu)
    else:
        show_menu()

for text, cmd, x, y, w in [
    ("Зберегти",      try_save,          150, 455, 14),
    ("Видалити ноту", delete_last_note,  350, 455, 14),
    ("Очистити все",  clear_notes,       550, 455, 14),
    ("Назад",         check_create_exit, 620, 555, 10),
    ("?",             show_help,         752,  20,  2),
]:
    b = Button(create_frame, text=text, width=w, command=cmd, **SB)
    b.place(x=x, y=y); hover(b)

play_btn_c = Button(create_frame, text="Програти", width=12,
                    font=("Arial",10,"bold"), bg=C["green"], fg="white",
                    activebackground=C["green_h"], bd=2, relief="solid",
                    command=lambda: play_with_highlight(melody, create_txt))
play_btn_c.place(x=680, y=60); hover(play_btn_c)

#Бібліотека
library_frame = Frame(Wind)
_lf_img = PhotoImage(file=f"{IMG_PATH}\\frame.png")
lib_canvas = Canvas(library_frame, width=800, height=600, highlightthickness=0)
lib_canvas.pack(fill="both", expand=True)
lib_canvas._img = _lf_img
lib_canvas.create_image(0, 0, anchor="nw", image=_lf_img)
rounded_rect(lib_canvas, 170, 20, 630, 90)
lib_canvas.create_text(400, 55, text="Бібліотека мелодій", font=("Arial",24,"bold"), fill=C["fg"])

lb_frame = Frame(library_frame); lb_frame.place(x=210, y=130, width=380, height=280)
lb_sb    = Scrollbar(lb_frame); lb_sb.pack(side=RIGHT, fill=Y)
listbox  = Listbox(lb_frame, font=("Arial",13), width=38, height=12, bd=2, relief="solid",
                   justify="center", bg="#f8f3ef", fg=C["fg"],
                   selectbackground=C["btn_h"], yscrollcommand=lb_sb.set)
listbox.pack(side=LEFT, fill=BOTH, expand=True)
lb_sb.config(command=listbox.yview)

info_var = StringVar()
Label(library_frame, textvariable=info_var,
      font=("Arial",11,"italic"), bg=C["panel"], fg="#f0dfc8").place(x=250, y=430)

def load_lib():
    listbox.delete(0, END)
    os.makedirs(MELODY_DIR, exist_ok=True)
    for fn in sorted(os.listdir(MELODY_DIR)):
        if fn.endswith(".json"):
            try:    listbox.insert(END, load_melody(fn[:-5]).get("name", fn[:-5]))
            except: listbox.insert(END, fn[:-5])

def selected_name(warn):
    sel = listbox.curselection()
    if not sel: info_var.set(warn); return None
    return listbox.get(sel[0])

def play_selected():
    name = selected_name("Оберіть мелодію зі списку")
    if not name: return
    notes = load_melody(name).get("notes", [])
    info_var.set(f"Відтворення: {name}")
    def _play():
        for n in notes: winsound.Beep(n, 280); time.sleep(0.05)
        Wind.after(0, lambda: info_var.set(f"✓ Завершено: {name}"))
    threading.Thread(target=_play, daemon=True).start()

def edit_selected():
    global edit_changed
    name = selected_name("Оберіть мелодію для редагування")
    if not name: return
    notes = load_melody(name).get("notes", [])
    edit_mel[:] = notes; edit_orig[:] = notes
    edit_changed = False; edit_cur[0] = 0
    edit_name_var.set(name); update_edit_display(); show_edit()

def delete_selected():
    name = selected_name("Оберіть мелодію для видалення")
    if not name: return
    path = f"{MELODY_DIR}/{name}.json"
    def yes():
        if os.path.exists(path): os.remove(path)
        load_lib(); info_var.set(f"🗑 Мелодію «{name}» видалено")
    popup_yn("Видалення", f"Видалити «{name}»?", yes, geo="320x140")

for text, cmd, x, y, w in [
    ("Відтворити", play_selected,   210, 480, 12),
    ("Редагувати", edit_selected,   355, 480, 12),
    ("Видалити",   delete_selected, 500, 480, 12),
    ("Назад",      show_menu,       620, 555, 10),
]:
    b = Button(library_frame, text=text, width=w, command=cmd, **SB)
    b.place(x=x, y=y); hover(b)

#Редагування мелодії
edit_mel     = []
edit_orig    = []
edit_changed = False
edit_name_var = StringVar()
edit_cur     = [0]

edit_frame  = Frame(Wind)
_ef_img = PhotoImage(file=f"{IMG_PATH}\\frame.png")
edit_canvas = Canvas(edit_frame, width=800, height=600, highlightthickness=0)
edit_canvas.pack(fill="both", expand=True)
edit_canvas._img = _ef_img
edit_canvas.create_image(0, 0, anchor="nw", image=_ef_img)
rounded_rect(edit_canvas, 180, 20, 620, 90)
edit_canvas.create_text(400, 55, text="Редагування мелодії", font=("Arial",24,"bold"), fill=C["fg"])
edit_canvas.create_text(145, 345, text="Мелодія:", font=("Arial",13,"bold"), fill="white", anchor="w")
edit_canvas.create_text(145, 385, text="Назва:",   font=("Arial",13,"bold"), fill="white", anchor="w")

edit_cur_var, edit_txt, _ = make_notes_strip(edit_frame)
Label(edit_frame, textvariable=edit_name_var,
      font=("Arial",13), bg=C["panel"], fg="white").place(x=240, y=380)

edit_cur_info = StringVar(value="Позиція: -")
Label(edit_frame, textvariable=edit_cur_info,
      font=("Arial",10,"italic"), bg=C["panel"], fg="#f0dfc8").place(x=620, y=413)

def update_edit_display():
    edit_cur_var.set(note_str(edit_mel))
    edit_cur_info.set(f"Позиція: {edit_cur[0]+1}/{len(edit_mel)}" if edit_mel else "Позиція: -")
    parts = [f"[{NOTE_NAME.get(f,'?')}]" if i == edit_cur[0]
             else NOTE_NAME.get(f, "?") for i, f in enumerate(edit_mel)]
    set_text(edit_txt, "  ".join(parts)); edit_txt.see("end")

def on_notes_click(event):
    if not edit_mel: return
    _, col = map(int, edit_txt.index(f"@{event.x},{event.y}").split("."))
    edit_cur[0] = max(0, min(col//4, len(edit_mel)-1))
    update_edit_display()
edit_txt.bind("<Button-1>", on_notes_click)

def edit_play_note(freq):
    global edit_changed
    beep(freq, 180)
    edit_mel.insert(edit_cur[0], freq); edit_changed = True
    edit_cur[0] = min(edit_cur[0]+1, len(edit_mel)-1)
    update_edit_display()

edit_pc, ewr, ewl, ewc, ebr, ebc = build_piano(edit_frame, edit_play_note)
on_edit_key_press, on_edit_key_release = make_kb_handlers(edit_pc, ewr, ewl, ewc, ebr, ebc, edit_play_note)

def delete_at_cursor():
    global edit_changed
    if not edit_mel: return
    if edit_cur[0] >= len(edit_mel)-1:
        edit_mel.pop(); edit_cur[0] = max(0, len(edit_mel)-1)
    else:
        edit_mel.pop(edit_cur[0])
        if edit_cur[0] >= len(edit_mel) and edit_mel:
            edit_cur[0] = len(edit_mel)-1
    edit_changed = True; update_edit_display()

def move_cursor(delta):
    new = edit_cur[0] + delta
    if 0 <= new < len(edit_mel):
        edit_cur[0] = new; update_edit_display()

def edit_clear():
    global edit_changed
    if edit_mel:
        edit_mel.clear(); edit_cur[0] = 0; edit_changed = True; update_edit_display()

def edit_save():
    global edit_changed
    name = edit_name_var.get().strip()
    if not edit_mel:
        popup_ok("Помилка", "Мелодія пуста!", geo="280x110"); return
    save_melody(name, edit_mel.copy())
    edit_orig[:] = edit_mel; edit_changed = False
    popup_ok("Успіх", f"✓ Мелодію «{name}» оновлено!", on_ok=show_library, geo="320x120")

def check_edit_exit():
    if edit_changed:
        popup_yn("Збереження змін", "Ви не зберегли оновлення.\nБажаєте це зробити?",
                 on_yes=edit_save, on_no=show_library)
    else:
        show_library()

for text, cmd, x, y, w in [
    ("Зберегти",    edit_save,       210, 455, 14),
    ("Очистити все",edit_clear,      420, 455, 14),
    ("Назад",       check_edit_exit, 620, 555, 10),
    ("?",           show_help,       752,  20,  2),
]:
    b = Button(edit_frame, text=text, width=w, command=cmd, **SB)
    b.place(x=x, y=y); hover(b)

play_btn_e = Button(edit_frame, text="Програти", width=12,
                    font=("Arial",10,"bold"), bg=C["green"], fg="white",
                    activebackground=C["green_h"], bd=2, relief="solid",
                    command=lambda: play_with_highlight(edit_mel, edit_txt))
play_btn_e.place(x=680, y=60); hover(play_btn_e)

Label(edit_frame, text="Навігація:", font=("Arial",11,"bold"),
      bg=C["panel"], fg="white").place(x=145, y=413)

for text, cmd, x in [
    ("← Вліво",  lambda: move_cursor(-1), 240),
    ("Вправо →", lambda: move_cursor(+1), 340),
]:
    b = Button(edit_frame, text=text, width=8,
               font=("Arial",10,"bold"), bg=C["btn"], fg=C["fg"],
               activebackground=C["btn_h"], bd=2, relief="solid", command=cmd)
    b.place(x=x, y=410); hover(b)

del_btn = Button(edit_frame, text="Видалити", width=10,
                 font=("Arial",10,"bold"), bg=C["red"], fg="white",
                 activebackground=C["red_h"], bd=2, relief="solid", command=delete_at_cursor)
del_btn.place(x=440, y=410); hover(del_btn)

#Гра

GAME_NOTES = [261,293,329,349,392,440,493]
GAME_KEYS  = ['a','s','d','f','g','h','j']
GAME_NAMES = ['До','Ре','Мі','Фа','Соль','Ля','Сі']

g_diff = [7]
g_seq = []
g_step = 0
g_mistakes = 0
g_active = False
game_button_refs = []  # посилання на кнопки гри для анімації

game_frame  = Frame(Wind)
_gf_img = PhotoImage(file=f"{IMG_PATH}\\frame.png")
game_canvas = Canvas(game_frame, width=800, height=600, highlightthickness=0)
game_canvas.pack(fill="both", expand=True)
game_canvas._img = _gf_img
game_canvas.create_image(0, 0, anchor="nw", image=_gf_img)
rounded_rect(game_canvas, 120, 20, 680, 90)
game_canvas.create_text(400, 55, text="Гра на перевірку пам'яті",
                        font=("Arial",24,"bold"), fill=C["fg"])

g_status = StringVar(value="Виберіть рівень складності")
Label(game_frame, textvariable=g_status, font=("Arial",14,"bold"),
      bg=C["panel"], fg="white").place(x=258, y=120)
Label(game_frame, text="Клавіші: A S D F G H J", font=("Arial",11),
      bg=C["panel"], fg="#f0dfc8").place(x=320, y=172)

def set_diff(d):
    g_diff[0] = d; g_status.set(f"Обрано: {d} клавіш")

for d, x in [(5,210),(10,350),(20,490)]:
    b = Button(game_frame, text=f"{d} клавіш", width=12,
               font=("Arial",10,"bold"), bg=C["btn"], fg=C["fg"],
               activebackground=C["btn_h"], bd=2, relief="solid",
               command=lambda d=d: set_diff(d))
    b.place(x=x, y=220); hover(b)

def start_round():
    global g_seq, g_step, g_mistakes, g_active

    length = g_diff[0]      # довжина мелодії
    g_seq = [random.randint(0, 6) for _ in range(length)]

    g_step = 0
    g_mistakes = 0
    g_active = False

    g_status.set("Слухайте мелодію...")
    Wind.after(500, lambda: play_seq(0))

def play_seq(i=0):
    global g_active
    if i >= len(g_seq):
        g_status.set("Повторіть мелодію"); g_active = True; return
    winsound.Beep(GAME_NOTES[g_seq[i]], 400)
    # Анімація кнопки при відтворенні
    if i < len(game_button_refs):
        btn = game_button_refs[g_seq[i]]
        base_color = btn.cget("bg")
        btn.config(bg=C["green"])
        Wind.after(100, lambda b=btn, c=base_color: b.config(bg=c))
    Wind.after(620, lambda: play_seq(i+1))

def animate_button(btn_idx):
    """Анімація натискання кнопки"""
    if btn_idx < len(game_button_refs):
        btn = game_button_refs[btn_idx]
        base_color = btn.cget("bg")
        btn.config(bg=C["green"])
        Wind.after(150, lambda b=btn, c=base_color: b.config(bg=c))

def handle_press(idx):
    global g_step, g_mistakes, g_active

    if not g_active:
        return

    winsound.Beep(GAME_NOTES[idx], 250)
    animate_button(idx)

    if idx != g_seq[g_step]:
        g_mistakes += 1

    g_step += 1

    g_status.set(f"Нота {g_step}/{len(g_seq)} | Помилки: {g_mistakes}")

    if g_step >= len(g_seq):
        g_active = False
        g_status.set(f"Гру завершено! Помилок: {g_mistakes}/{len(g_seq)}")

def game_key_handler(event):
    """Обробник клавіш для гри"""
    key = event.keysym.lower()
    if key in GAME_KEYS: 
        handle_press(GAME_KEYS.index(key))

for i, (key, name) in enumerate(zip(GAME_KEYS, GAME_NAMES)):
    b = Button(game_frame, text=f"{key.upper()}\n{name}", width=8, height=3, **SB,
               command=lambda i=i: handle_press(i))
    b.place(x=95+i*88, y=290); hover(b)
    game_button_refs.append(b)

Button(game_frame, text="Почати гру", width=16, command=start_round, **SB).place(x=300, y=480)
Button(game_frame, text="Назад",      width=10, command=show_menu,    **SB).place(x=620, y=555)

#Запуск
FRAMES[:] = [create_frame, library_frame, edit_frame, game_frame]
Wind.mainloop()
