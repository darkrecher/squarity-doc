import json
import os
import enum

PATH_SOURCE = "../jeux/radioactive_sweeper/"

PATHFILE_OUT = "../../squarity-code/public/gamedata/tutorials/currentdev.txt"
PATHFILE_SIGNAL = "../../squarity-code/public/gamedata/tutorials/periodical_load_index.txt"

"""
Comment on gère la construction du fichier python ?

Faut faire comme des include en C.
Si je vois un "from truc import ....."
et que ce truc est un fichier connu (présent dans le même répertoire), alors :
 - on enlève la ligne.
 - on regarde si le truc a pas déjà été importé, si oui on fait rien.
 - on enregistre le truc dans les éléments déjà importés
 - on insère tout le contenu du fichier

Mais faut régler les imports dans les imports.
On peut juste faire une liste de ligne, qu'on traite une par une.
quand on trouve un import, un ajoute les lignes au début, puis on continue le traitement.

Et on écrit en batch, genre toutes les 50 lignes.

Yeah !!! Ça va le faire !


Il faut essayer de gérer les imports comme il faut.

Il y a plusieurs fichiers qui vont importer les mêmes choses,
aussi bien de la lib standard, que d'autres fichiers du jeu.

Par exemple :
 - import random
 - from squarity import GameObject, dirs
 - from monsters import Skeleton, Blob

Quand c'est du code provenant du jeu, on doit juste inclure le fichier la première fois qu'on voit l'import,
et enlever toutes les lignes d'import de ce fichier (la première et les suivantes)

Quand c'est de la lib standard, on écrit les imports qui apportent de nouvelles variables.

Exemple :

 - import random # nouvelle variable "random", on la prend
 - from random import randint, randrange # nouvelles variables randint et randrange, on la prend
 - from random import randrange # pas de nouvelle variable, on prend pas cette ligne
 - from random import randint, shuffle # nouvelle variable shuffle. On prend tout la ligne (on fait pas le détail, c'est trop compliqué)

Dans le fichier final, on aura, disséminé aux endroits où on a fait les inclusions :

 - import random
 - from random import randint, randrange
 - from random import randint, shuffle

Et tant pis si la dernière ligne répète l'import.

Dernier détail : on considère que "squarity" est dans la lib standard.
De fait, le fichier est dispo dans l'environnement pyodide dans lequel le jeu s'exécute.

Concrètement : je mets le fichier "squarity.py" dans le même répertoire que le code du jeu (mais je le gitignore),
comme ça dans l'IDE, les lignes "import squarity" ne lèvent pas d'erreurs.

Youpi !
"""


SEPARATION_TAG = "-" * 8 + "\n" + "\n"

# TODO : ne pas écrire plusieurs sauts de ligne à la suite, le code est déjà long au départ...

def log(*elements):
    # Pas de vrai gestion du log, osef
    print(*elements)

class ChunkWriter():
    CHUNK_SIZE = 50

    def __init__(self, file_out):
        self.file_out = file_out
        self.current_chunk = []

    def immediate_write(self, str_data):
        self.current_chunk.append(str_data)
        self.flush_chunk()

    def add_line_to_chunk(self, line):
        self.current_chunk.append(line + "\n")
        if len(self.current_chunk) >= self.CHUNK_SIZE:
            self.flush_chunk()

    def flush_chunk(self):
        data_to_write = "".join(self.current_chunk)
        self.file_out.write(data_to_write)
        self.current_chunk = []


import re
from collections import defaultdict

class CodeContext():

    def __init__(self, local_code_filenames):
        self.local_code_filenames = local_code_filenames
        log("Fichiers de code locaux:", self.local_code_filenames)
        # Les noms des modules importés. Exemple : {"random", "squarity"}
        self.imported_modules = set()
        # Dictionnaire de set, contenant les modules importés et les variables qu'on a pris dedans.
        # Exemple : { "enum": { "Enum", "IntEnum" }, "squarity", {"dirs", "GameObject"}}
        self.imported_variables = defaultdict(set)

    def analyze_code_line(self, code_line):
        """
        Renvoie un tuple de 2 éléments (qui peuvent être None, l'un ou les deux)
         - nom de fichier local à inclure dans le buffer
         - bloc de code à écrire dans le fichier final.
        """
        # TODO : faut essayer de repérer les imports sur plusieurs lignes.
        # Parce que là, ça m'oblige à écrire du code à la crade quand j'importe plein de trucs.
        import_variable_regex_res = re.match(r"from +([\w]+) +import +(.+)", code_line)
        import_wholefile_regex_res = (
            None if import_variable_regex_res
            else re.match(r"import +([\w]+)", code_line)
        )

        if import_variable_regex_res:
            if "(" in code_line:
                raise Exception(
                    f"Fail import écrit sur plusieurs lignes: {code_line}"
                )
            file_to_import, str_variable = import_variable_regex_res.groups()
            variables_to_import = set([ var.strip() for var in str_variable.split(",") ])

            if file_to_import in self.local_code_filenames:
                # Import d'un fichier de code local. Pas besoin de vérifier les variables,
                # on inclue le fichier si ça a pas déjà été fait.
                must_include = file_to_import not in self.imported_variables
                self.imported_variables[file_to_import].update(variables_to_import)
                if must_include:
                    log("inclusion:", file_to_import)
                    return file_to_import, None
                else:
                    return None, None
            else:
                # Import d'un fichier de code de la standard lib.
                # On le fait seulement si il manque des variables parmi ce qu'on a déjà importé.
                known_variables = self.imported_variables[file_to_import]
                if variables_to_import.issubset(known_variables):
                    return None, None
                else:
                    self.imported_variables[file_to_import].update(variables_to_import)
                    log("ligne d'import:", code_line)
                    return None, code_line

        elif import_wholefile_regex_res:
            file_to_import = import_wholefile_regex_res.groups()

            if file_to_import in self.local_code_filenames:
                # Import d'un fichier de code local, mais on peut pas le faire comme ça.
                raise Exception(f"Interdit d'importer des fichiers locaux de cette manière: {code_line}")
            else:
                # Import d'un fichier de la standard lib. On le fait si c'est pas déjà fait.
                if file_to_import in self.imported_modules:
                    return None, None
                else:
                    self.imported_modules.add(file_to_import)
                    log("ligne d'import:", code_line)
                    return None, code_line

        else:
            return None, code_line


class SquarityGameCompiler():

    def __init__(self):
        self.path_source = PATH_SOURCE
        self.pathfile_out = PATHFILE_OUT
        self.pathfile_signal = PATHFILE_SIGNAL
        self.buffer_code_lines = []
        local_code_filenames = [
            filename[:-3]
            for filename
            in os.listdir(self.path_source)
            if filename.endswith(".py") and filename != "squarity.py"
        ]
        self.code_context = CodeContext(local_code_filenames)

    def compile_game_spec(self):
        makefile = json.load(open(self.path_source + "makefile.txt", "r"))

        with open(self.pathfile_out, "w") as file_out:
            self.chunk_writer = ChunkWriter(file_out)
            self.chunk_writer.add_line_to_chunk(makefile["url_tileset"])
            self.chunk_writer.immediate_write(SEPARATION_TAG)
            pathfile_conf = self.path_source + makefile["filename_json_conf"]
            str_json_conf = open(pathfile_conf, "r").read()
            self.chunk_writer.immediate_write(str_json_conf)
            self.chunk_writer.immediate_write(SEPARATION_TAG)
            pathfile_code = self.path_source + makefile["filename_code_main"]
            self._include_code_lines_in_buffer(pathfile_code)
            self._write_and_include_buffer()

    def send_signal(self):
        # TODO : ça plante si le fichier de signal n'existe pas au départ.
        str_current_signal_index = open(self.pathfile_signal, "r").read()
        current_signal_index = int(str_current_signal_index.strip())
        current_signal_index += 1
        with open(self.pathfile_signal, "w") as file_signal:
            file_signal.write(str(current_signal_index) + "\n")

    def _include_code_lines_in_buffer(self, pathfile_code):
        # TODO : mettre un commentaire de header, pour la classe.
        code_lines = open(pathfile_code, "r").read().split("\n")
        self.buffer_code_lines = code_lines + self.buffer_code_lines

    def _write_and_include_buffer(self):
        while self.buffer_code_lines:
            line = self.buffer_code_lines.pop(0)
            (
                file_to_include,
                line_to_write
            ) = self.code_context.analyze_code_line(line)
            if file_to_include is not None:
                self._include_code_lines_in_buffer(
                    self.path_source + file_to_include + ".py"
                )
            if line_to_write is not None:
                self.chunk_writer.add_line_to_chunk(line_to_write)
        self.chunk_writer.flush_chunk()


def main():
    squarity_game_compiler = SquarityGameCompiler()
    squarity_game_compiler.compile_game_spec()
    squarity_game_compiler.send_signal()
    log("c'est fait !!")


if __name__ == "__main__":
    main()

