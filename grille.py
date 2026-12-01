from PIL import Image, ImageDraw, ImageFont


def ajouter_grille(
    chemin_entree: str,
    chemin_sortie: str,
    colonnes: int = 16,
    lignes: int = 12,
    taille_case: int = 64,
    redimensionner_image: bool = True,
    couleur_grille: tuple[int, int, int, int] = (255, 255, 0, 160),
    epaisseur: int = 2,
    afficher_coordonnees: bool = True,
) -> None:
    """Superpose une grille (colonnes x lignes) de cases taille_case x taille_case
    sur une image et sauvegarde le résultat.
    """
    largeur_totale = colonnes * taille_case  # 16 * 64 = 1024
    hauteur_totale = lignes * taille_case  # 12 * 64 = 768

    # Ouverture de l'image en RGBA pour supporter la transparence
    img = Image.open(chemin_entree).convert("RGBA")

    # Optionnel : redimensionne l'image pour qu'elle fasse exactement 1024x768
    # (utile si votre capture d'écran a une autre résolution)
    if redimensionner_image:
        img = img.resize(
            (largeur_totale, hauteur_totale), Image.Resampling.LANCZOS
        )

    # Calque transparent pour dessiner la grille proprement
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Police pour les coordonnées (col, ligne)
    font = ImageFont.load_default()

    # Lignes verticales (colonnes)
    for c in range(colonnes + 1):
        x = min(c * taille_case, img.width - 1)
        draw.line([(x, 0), (x, img.height)], fill=couleur_grille, width=epaisseur)

    # Lignes horizontales (lignes / rows)
    for r in range(lignes + 1):
        y = min(r * taille_case, img.height - 1)
        draw.line([(0, y), (img.width, y)], fill=couleur_grille, width=epaisseur)

    # Coordonnées (x, y) en haut à gauche de chaque case
    if afficher_coordonnees:
        for r in range(lignes):
            for c in range(colonnes):
                x = c * taille_case + 4
                y = r * taille_case + 4
                if x < img.width and y < img.height:
                    texte = f"{c},{r}"
                    # Ombre noire pour la lisibilité
                    draw.text((x + 1, y + 1), texte, fill=(0, 0, 0, 220), font=font)
                    draw.text((x, y), texte, fill=(255, 255, 255, 240), font=font)

    # Fusion et sauvegarde
    resultat = Image.alpha_composite(img, overlay).convert("RGB")
    resultat.save(chemin_sortie)
    print(f"Image sauvegardée sous : {chemin_sortie} ({resultat.size[0]}x{resultat.size[1]})")


if __name__ == "__main__":
    ajouter_grille(
        chemin_entree="fond_png/piste1.png",   # Remplacez par le chemin de votre image
        chemin_sortie="grille_map/RaceTrack_grille.png",
        colonnes=32,
        lignes=24,
        taille_case=24,
        redimensionner_image=True,       # Mettre False pour garder la taille d'origine
        afficher_coordonnees=True,       # Mettre False pour masquer "col,ligne"
    )