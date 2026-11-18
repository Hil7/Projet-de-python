
from model.race_coordinator import GestionCourse

course = GestionCourse(
    joueurs=["Joueur 1", "Joueur 2"],
    checkpoints=[1, 2],
    nombre_tours=2
)

# Joueur 1 termine son premier tour
course.valider_checkpoint("Joueur 1", 1)
course.valider_checkpoint("Joueur 1", 2)
course.franchir_arrivee("Joueur 1")

# Joueur 2 termine son premier tour
course.valider_checkpoint("Joueur 2", 1)
course.valider_checkpoint("Joueur 2", 2)
course.franchir_arrivee("Joueur 2")

# Joueur 1 termine son deuxième tour
course.valider_checkpoint("Joueur 1", 1)
course.valider_checkpoint("Joueur 1", 2)
course.franchir_arrivee("Joueur 1")

print("Tours :", course.tours)
print("Joueur 1 terminé :", course.termine["Joueur 1"])
print("Joueur 2 terminé :", course.termine["Joueur 2"])
print("Vainqueur :", course.vainqueur)
