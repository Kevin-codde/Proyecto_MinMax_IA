
from Juego.opcion_a import CriptaNigromante   # Opcion 1: La cripta del nigromante.
from Juego.opcion_b import GuaridaDragon      # Opcion 3: La guarida del dragon.
from UI.consola import menu_principal         # Menu principal de la consola.


def main():
    # Creamos un objeto de cada juego. El menu los mostrara en este orden.
    juegos = [CriptaNigromante(), GuaridaDragon()]
    menu_principal(juegos)



if __name__ == "__main__":
    main()