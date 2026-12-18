"""Réunit un scan des recto (1 à n) et un scan des verso (n à 1) en un seul PDF."""
import tkinter as tk
from io import BytesIO
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pypdf import PdfReader, PdfWriter

PDF = [("Fichiers PDF", "*.pdf")]


def fusionner(recto, verso, sortie, tourner=False):
    recto, verso, sortie = Path(recto), Path(verso), Path(sortie)
    if recto.resolve() == verso.resolve():
        raise ValueError("Le même fichier est choisi pour les recto et les verso.")
    if sortie.resolve() in (recto.resolve(), verso.resolve()):
        raise ValueError("Choisis un autre nom : ce fichier est l'un des deux scans d'origine.")

    pages_recto, pages_verso = PdfReader(recto).pages, PdfReader(verso).pages
    if len(pages_recto) != len(pages_verso):
        raise ValueError(
            f"Nombres de pages différents : {len(pages_recto)} recto, {len(pages_verso)} verso.\n"
            "Le verso de chaque feuille doit être scanné, même s'il est blanc."
        )
    if not pages_recto:
        raise ValueError("Les fichiers ne contiennent aucune page.")

    resultat = PdfWriter()
    for page_recto, page_verso in zip(pages_recto, reversed(pages_verso)):
        resultat.add_page(page_recto)
        page = resultat.add_page(page_verso)
        if tourner:
            page.rotate(180)

    # En mémoire d'abord : une erreur de lecture ne doit pas laisser un fichier abîmé.
    contenu = BytesIO()
    resultat.write(contenu)
    sortie.write_bytes(contenu.getvalue())


def main():
    fenetre = tk.Tk()
    fenetre.title("Scan recto verso")
    fenetre.resizable(False, False)
    cadre = ttk.Frame(fenetre, padding=16)
    cadre.grid()

    recto, verso, sortie = tk.StringVar(), tk.StringVar(), tk.StringVar()
    tourner = tk.BooleanVar()

    def choisir(variable, titre):
        if variable is sortie:
            chemin = filedialog.asksaveasfilename(title=titre, filetypes=PDF, defaultextension=".pdf")
        else:
            chemin = filedialog.askopenfilename(title=titre, filetypes=PDF)
        if chemin:
            variable.set(chemin)
        if recto.get() and verso.get() and sortie.get():
            bouton.state(["!disabled"])

    def lancer():
        try:
            fusionner(recto.get(), verso.get(), sortie.get(), tourner.get())
        except Exception as erreur:  # un PDF abîmé peut lever presque n'importe quoi
            messagebox.showerror("Fusion impossible", str(erreur) or repr(erreur))
        else:
            messagebox.showinfo("Terminé", f"Document enregistré :\n{sortie.get()}")
            # Sinon la fusion suivante écraserait ce document sans confirmation.
            sortie.set("")
            bouton.state(["disabled"])

    lignes = (
        ("Recto…", recto, "Choisir le scan des recto"),
        ("Verso…", verso, "Choisir le scan des verso"),
        ("Sortie…", sortie, "Choisir le nom et le dossier du document réuni"),
    )
    for ligne, (texte, variable, titre) in enumerate(lignes):
        ttk.Button(
            cadre, text=texte, width=12,
            command=lambda v=variable, t=titre: choisir(v, t),
        ).grid(row=ligne, column=0, pady=4)
        ttk.Entry(cadre, textvariable=variable, state="readonly", width=60).grid(
            row=ligne, column=1, padx=(8, 0)
        )
    ttk.Checkbutton(cadre, text="Tourner les verso de 180°", variable=tourner).grid(
        row=3, column=1, sticky="w", padx=(8, 0), pady=8
    )
    bouton = ttk.Button(cadre, text="Fusionner", command=lancer)
    bouton.grid(row=4, column=1, sticky="e")
    bouton.state(["disabled"])

    fenetre.mainloop()


if __name__ == "__main__":
    main()
