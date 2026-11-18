# Couches de decors et obstacles

Le circuit de base reste dans `circuit/C_01.json`. Les couches supplementaires sont :

- `decors/circuit01/D01.json` : elements visuels non bloquants.
- `obstacles/circuit01/O_01.json` : elements solides.

Une entree de decor utilise `code`, `col` et `row`. Les dimensions `width` et `height` reglent l'image affichee.

Pour un obstacle, la hitbox est definie par `model/decor_map.py`. Le JSON d'obstacles peut la personnaliser :

```json
{
    "code": "BR1",
    "col": 4,
    "row": 3,
    "collision": {
        "width": 38,
        "height": 34,
        "offset_x": 0,
        "offset_y": 0
    }
}
```

`width` et `height` sont les dimensions de la hitbox, et non celles du sprite. Les decalages sont exprimes en pixels par rapport au centre de la case. Les decors de type `visual` ne bloquent jamais la voiture.

## Fonctionnement des collisions

`model/collision_manager.py` compare la hitbox de chaque voiture avec les hitboxes des obstacles du circuit. Les formes rectangulaires et circulaires sont gerees. Si le deplacement provoque un contact, la voiture revient a sa position precedente et sa vitesse est annulee.

Pendant une course, appuyer sur **F3** affiche ou masque les hitboxes : rouge pour les obstacles, vert pour les voitures. Cela permet de verifier visuellement leur position et leur taille.
