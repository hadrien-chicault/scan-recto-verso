from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter

from scan import fusionner


def creer(chemin, largeurs):
    pdf = PdfWriter()
    for largeur in largeurs:
        pdf.add_blank_page(largeur, 500)
    pdf.write(chemin)


def refuse(*args):
    try:
        fusionner(*args)
    except ValueError:
        return True
    return False


with TemporaryDirectory() as dossier:
    recto, verso, court, vide, sortie = (
        Path(dossier, nom) for nom in ("r.pdf", "v.pdf", "court.pdf", "vide.pdf", "sortie.pdf")
    )
    # La largeur identifie la page : 101 = recto 1, 201 = verso 1.
    creer(recto, [101, 102, 103])
    creer(verso, [203, 202, 201])
    creer(court, [202, 201])
    creer(vide, [])

    for tourner, angle in ((False, 0), (True, 180)):
        fusionner(recto, verso, sortie, tourner)
        pages = PdfReader(sortie).pages
        assert [int(p.mediabox.width) for p in pages] == [101, 201, 102, 202, 103, 203]
        assert [p.rotation for p in pages] == [0, angle] * 3

    sortie.unlink()
    assert refuse(recto, court, sortie)
    assert refuse(recto, vide, sortie)
    assert refuse(recto, recto, sortie)
    assert not sortie.exists()

    avant = recto.read_bytes(), verso.read_bytes()
    assert refuse(recto, verso, recto)
    assert refuse(recto, verso, verso)
    assert (recto.read_bytes(), verso.read_bytes()) == avant

print("OK")
