"""Point d'entrée simple : double-clic sur ce fichier, ou `python lancer.py`."""

import sys

try:
    from cryptobox.gui import main
    main()
except ImportError as erreur:
    print("\nImpossible de lancer l'application :", erreur)
    if "tkinter" in str(erreur).lower():
        print("Tkinter n'est pas installé. Sous Linux : sudo apt install python3-tk")
    try:
        input("\nAppuyez sur Entrée pour fermer...")
    except EOFError:
        pass
    sys.exit(1)
