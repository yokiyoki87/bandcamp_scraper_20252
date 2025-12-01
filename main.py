import scrape_bandcamp
import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import showinfo

sorting_method = [
    "rand",
    "top",
    "new"
]

genres = [
    "all",
    "electronic",
    "rock",
    "metal",
    "alternative",
    "hip-hop-rap",
    "experimental",
    "punk",
    "folk",
    "pop",
    "ambient",
    "soundtrack",
    "world",
    "jazz",
    "acoustic",
    "funk",
    "r-b-soul",
    "devotional",
    "classical",
    "reggae",
    "podcasts",
    "country",
    "spoken-word",
    "comedy",
    "blues",
    "kids",
    "audiobooks",
    "latin"
]


def start(window:tk.Tk):

    genre = genre_var.get()
    if genre == "Todos os Gêneros":
        genre = "all"
    genre = genre.lower()
    method = method_var.get()
    t = type_var.get()
    n = number_var.get()

    window.destroy()

    print("\nIniciando busca.\n")
    scrape_bandcamp.scrape_first_page(genre,method,t,n)


def explain():
    message="""Modo Álbuns:
O scraper passa pela página e coleta dados \
do número desejado de álbuns e guarda em uma \
pasta marcada pela data e hora atuais.

Modo Artistas:
O scraper busca as discografias dos artistas \
cujos álbuns estão na página. Coleta o número \
de álbuns e guarda em pastas organizadas pelo \
nome do artista. Ao chegar ao número de resultados, \
continua até terminar a do último artista.
"""
    showinfo("Tipo de scraping",message,)

# janela principal
window = tk.Tk()
window.title("Scraper Bandcamp")
window.resizable(False,False)

# escolha de método de busca
method_frame = ttk.Frame(window,padding=(10,5,10,5),relief="raised")
method_frame.grid(row=0,column=0,sticky="EW")

method_label = ttk.Label(method_frame,text="Método de busca:",padding=(10,5,10,5),anchor="w")
method_label.grid(row=0,column=0,sticky="W")

method_var = tk.StringVar(value="top")

method_rb1 = ttk.Radiobutton(method_frame,text="Populares",value="top",variable=method_var,padding=(10,5,10,5))
method_rb1.grid(row=1,column=0)
method_rb2 = ttk.Radiobutton(method_frame,text="Recentes",value="new",variable=method_var,padding=(10,5,10,5))
method_rb2.grid(row=1,column=1)
method_rb3 = ttk.Radiobutton(method_frame,text="Aleatório",value="rand",variable=method_var,padding=(10,5,10,5))
method_rb3.grid(row=1,column=2)

# escolha de gêneros musicais
genre_frame = ttk.Frame(window,padding=(10,5,10,5),relief="raised")
genre_frame.grid(row=1,column=0,sticky="EW")

genre_label = ttk.Label(genre_frame,text="Gênero Musical:",padding=(10,5,10,5),anchor="w")
genre_label.grid(row=0,column=0,sticky="W")

genre_var = tk.StringVar(value="Todos os Gêneros")
genre_cbox = ttk.Combobox(genre_frame,textvariable=genre_var,state="readonly")
genre_cbox["values"] = ["Todos os Gêneros"] + [i.title() for i in genres[1:]]
genre_cbox.grid(row=1,column=0)

# tipo de busca (artistas/albuns)

type_frame = ttk.Frame(window,padding=(10,5,10,5),relief="raised")
type_frame.grid(row=2,column=0,sticky="EW")

type_label = ttk.Label(type_frame,text="Modo de extração",padding=(10,5,10,5),anchor="w")
type_label.grid(row=0,column=0,sticky="W")

type_explain = ttk.Button(type_frame,text="?",command=explain)
type_explain.grid(row=0,column=1)

type_var = tk.IntVar(value=0)
type_rb1 = ttk.Radiobutton(type_frame,text="Álbuns",value=0,variable=type_var)
type_rb1.grid(row=1,column=0)
type_rb2 = ttk.Radiobutton(type_frame,text="Artistas",value=1,variable=type_var)
type_rb2.grid(row=1,column=1)

# Número de resultados

number_frame = ttk.Frame(window,padding=(10,5,10,5),relief="raised")
number_frame.grid(row=3,column=0,sticky="EW")

number_label = ttk.Label(number_frame,text="Número de resultados",padding=(10,5,10,5),anchor="w")
number_label.grid(row=0,column=0,sticky="W")

number_var = tk.IntVar(value=30)
number_entry = ttk.Entry(number_frame,textvariable=number_var)
number_entry.grid(row=1,column=0,sticky="W")

#

confirm = ttk.Button(window,text="Iniciar",command=lambda:start(window),padding=(10,10,10,10))
confirm.grid(row=4,column=0)
window.mainloop()
