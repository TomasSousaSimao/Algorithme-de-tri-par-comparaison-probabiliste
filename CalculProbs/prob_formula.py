from typing import Dict, Any, Set, List, Tuple, Optional
from collections import defaultdict

# ATTENTION : Comme mentionné dans le document "Algorithme de tri par comparaison probabiliste",
# cette méthode de calcul de probabilité est imprécise et repose sur une simplification des
# relations des éléments dans un DAG. De plus, ce script n'ayant finalement pas utilisé au cours
# des expérimentations, il risque de mal fonctionner.

class ProbFormula:
    def __init__(self, digraph:Dict[Any, Set[Any]]):
        self.digraph = digraph
        self.undigraph = self.init_undigraph()
        self.components = self.init_components()
        self.subgraphs = self.init_subgraphs()

    def init_undigraph(self):
        """
        Crée un graphe non-orienté ('undigraph') à partir de 'digraph'.
        Retourne un graphe de la forme : dict = {noeud:voisins} où si un noeud renvoie
        un certain voisin, alors le voisin renvoie le noeud également.
        """
        # Création du dictionnaire pour le graphe non orienté
        undigraph = {}
        for node in self.digraph:
            undigraph.setdefault(node, set())
            for neighbor in self.digraph[node]: 
                undigraph[node].add(neighbor)
                undigraph.setdefault(neighbor, set()).add(node) # (différence entre les deux graphes)
                # On ajoute aussi le noeud dans la liste de voisins de son voisin : si noeud -> voisin alors voisin -> noeud
                # Note : setdefault permet de ne pas modifier les noeuds et voisins déjà instanciés ce qui est pratique
        return undigraph

    def init_components(self):
        """
        Initialise 'components', une liste dans laquelle seront stockées toutes les composantes faiblement connexes de 'digraph'.
        Retourne une liste vide.
        """
        return []
    
    def init_subgraphs(self):
        """
        Crée le dictionnaire de sousgraphes 'subgraphs' dont la fonction est de stocker tous les sousgraphes de 'digraph' accessibles 
        depuis des clés de nombres entiers commençant à un. subgraphs = {entier:sousgraphe}
        Retourne un dictionnaire vide.
        """
        return {}

    def verify(self): # Doit être appelée en dehors de la classe
        self.verify_acyclism()
        self.verify_digraph()

    def verify_acyclism(self):
        """Vérifie si le digraphe fourni est acyclique ou non"""

        print("Vérification de l'acyclisme du digraphe :")

        visited = set()     # Ensemble des noeuds déjà complètement explorés
        rec_stack = set()   # Ensemble des noeuds dans la pile de récursion

        def dfs(node):
            # Si le noeud est déjà dans la pile de récursion, on a un cycle
            if node in rec_stack:
                return False

            # Si le noeud a déjà été visité et ne cause pas de cycle, on passe
            if node in visited:
                return True

            # Marquer le noeud comme visité et l'ajouter à la pile de récursion
            visited.add(node)
            rec_stack.add(node)

            # Explorer les voisins du noeud
            for neighbor in self.digraph.get(node, set()):
                if not dfs(neighbor):
                    return False  # Si un cycle est détecté dans la récursion, on retourne False

            # Retirer le noeud de la pile de récursion une fois ses voisins explorés
            rec_stack.remove(node)
            return True  # Aucun cycle détecté pour ce noeud

        # Lancer une recherche DFS depuis chaque noeud non encore visité
        for node in self.digraph:
            if node not in visited:
                if not dfs(node):
                    raise Exception(f"Le digraphe donné n'est pas acyclique \n Le noeud repété est '{node}'") # Si un cycle est trouvé, le graphe n’est pas acyclique
                
        print("Le digraphe est acyclique \n") # Aucun cycle trouvé dans le graphe

    def verify_digraph(self):
        """
        Vérifie que 'digraph' est un dictionnaire avec des ensembles pour valeurs.
        - Toutes les clés doivent être du même type.
        - Tous les éléments dans les ensembles doivent être du même type que les clés.
        - Tous les éléments dans les ensembles doivent aussi être des clés du dictionnaire.
        """
        if not isinstance(self.digraph, dict):
            raise TypeError("'digraph' doit être un dictionnaire.")

        if not self.digraph or len(self.digraph) < 2:
            raise ValueError("'digraph' doit contenir au moins 2 éléments.")

        keys = list(self.digraph.keys())
        first_key_type = type(keys[0])

        # Vérifie le type uniforme des clés
        for i, key in enumerate(keys):
            if not isinstance(key, first_key_type):
                raise TypeError(
                    f"Toutes les clés de 'digraph' doivent avoir le même type. "
                    f"Clé n°0 = '{first_key_type.__name__}', clé n°{i} = '{type(key).__name__}'"
                )

        key_set = set(self.digraph.keys())

        for key, value in self.digraph.items():
            if not isinstance(value, set):
                raise TypeError(f"La valeur associée à la clé '{key}' doit être un ensemble (set).")

            for element in value:
                if not isinstance(element, first_key_type):
                    raise TypeError(
                        f"Élément invalide dans l'ensemble associé à '{key}': "
                        f"'{element}' est de type '{type(element).__name__}', attendu '{first_key_type.__name__}'."
                    )
                if element not in key_set:
                    raise ValueError(
                        f"L'élément '{element}' dans l'ensemble de la clé '{key}' n'est pas une clé du dictionnaire."
                    )
# ------------------------------------------ FIN INITIALISATION ET VÉRIFICATION ---------------------------------------------------------

    def identify_subgraphs(self, pair):
        """
        Pour une paire de noeuds, détermine de quel subgraph de 'subgraphs' chaque noeud fait partie.
        - Si les deux noeuds appartiennent au même sous-graphe, retourne un entier (l'id du sous-graphe).
        - Sinon, retourne une liste [id1, id2] correspondant à leurs sous-graphes respectifs.
        """
        subgraph_ids = []

        for node in pair:
            for number, subgraph in self.subgraphs.items():
                if node in subgraph:
                    subgraph_ids.append(number)
                    break
            else:
                raise ValueError(f"L'élément {node} n'appartient à aucun sous-graphe de subgraphs :\n{self.subgraphs}")

        if subgraph_ids[0] == subgraph_ids[1]:
            return subgraph_ids[0]
        return subgraph_ids

    def weakly_connected_components(self):
        """
        Modifie 'components' en y stockant toutes les composantes faiblement connexes de 'digraph' et en les calculant
        à l'aide d'un algorithme de Depth-First Search (Généré par ChatGPT). 
        """

        def component_dfs(node, visited, component): # Locale car ne sera utilisée que par cette fonction
            """Algorithme de Depth-First Search (DFS) qui trouve une composante connexe du digraphe à partir d'un noeud"""
            visited.add(node) 
            component.add(node) 
            for neighbor in self.undigraph[node]: # Pour chaque voisin du noeud qui vient d'être visité
                if neighbor not in visited: # Si ce vosin n'a pas déjà été visité
                    component_dfs(neighbor, visited, component) # On réitère l'opération sur ce voisin

        visited = set()
        for node in self.undigraph: 
            if node not in visited:
                component = set() # On crée une nouvelle composante (puisque les précédentes ne contiennent pas ce noeud)
                component_dfs(node, visited, component) # On effectue un DFS pour obtenir la composante
                self.components.append(component)

    def applicate_transitivity(self, subgraph:Dict[Any, Set[Any]]):
        """
        Applique les règles de la transitivité à un sousgraphe de 'digraph' en utilisant un algorithme de Depth-First Search.
        Retourne un sousgraphe de la forme : dict = {noeud:voisins} où si un noeud renvoie un voisin et que le voisin renvoie un 
        autre noeud, alors le noeud renvoie également cet autre noeud (transitivité).
        """
        def dfs(node, visited): 
            for neighbor in subgraph[node]: 
                if neighbor not in visited: 
                    visited.add(neighbor)
                    visited.update(dfs(neighbor, visited)) 
            return visited

        return {node: dfs(node, set()) for node in subgraph}
    # Pour chaque noeud du digraphe, il retourne la liste des éléments trouvés par la fonction décrite plus haut pour ce noeud
    # Note : On ne met pas visited directement en tant que liste car on a besoin de la propriété des ensembles 
    #        (ne réattribue pas un élément qui est déjà dans l'ensemble) pendant l'algorithme.

    def reconstruct_subgraphs(self):
        """
        Modifie 'subgraphs' en y stockant chaque sous-graphe de 'digraph'. La transitivité est
        appliquée à toutes les relations. (ordre des noeuds initial dans le dictionnaire non-préservé)
        """
        # Calculs des composantes de 'digraph'
        self.weakly_connected_components()

        def get_subgraph(component:list):
            """Transforme l'ensemble d'une composante connexe du digraphe en un digraphe structurellement identique au principal"""
            subgraph = {}
            for node in component: # Pour chaque noeud de la composante
                subgraph[node] = {neighbor for neighbor in self.digraph[node]}
                # Si self.digraph[node] est vide, un set() sera quand même attribué à subgraph[node]
                # Le noeud du sous-graphe a les mêmes vosins que dans le digraphe principal
                # Note : Ici, pusique le digraphe est passé comme paramètre et non pas le graphe non-orienté,
                # les sous-graphes des composantes sont de nouveau orientés et respectent les relations du digraphe principal
            return subgraph
        count=1
        for component in self.components:
            subgraph = get_subgraph(component)
            subgraph = self.applicate_transitivity(subgraph) # Application de la transitivité
            self.subgraphs[count] = subgraph
            count += 1

    def invert_digraph(self, digraph:Dict[Any, Set[Any]]):
        """
        Crée le digraphe inverse du digraphe principal : clé -> élément : élément -> clé 
        ce qui permet d'identifier facilement tous les éléments plus grands qu'un autre.
        """ 
        inverted_digraph = defaultdict(set) # Crée un dictionnaire d'ensembles vides
        for node, neighbours in digraph.items():
            for neighbour in neighbours:
                inverted_digraph[neighbour].add(node)

        return inverted_digraph

    def sort_digraph(self, digraph: Dict[Any, Set[Any]], el1: Any, el2: Any):
        """
        Classe les éléments d'un digraphe en niveaux de dissociation (ordre 1, 2, etc.)
        en fonction de deux éléments de référence. Les niveaux sont stockés dans 
        self.diss_levels : un dict {1: set(), 2: set(), ...}.
        Les dissociés communs à el1 et el2 sont ignorés.
        """
        self.dic_s = digraph.copy()
        self.dic_b = self.invert_digraph(digraph)

        self.s_el1 = self.dic_s.get(el1, set())
        self.s_el2 = self.dic_s.get(el2, set())

        self.b_el1 = self.dic_b.get(el1, set())
        self.b_el2 = self.dic_b.get(el2, set())

        # Initialisation du dictionnaire des niveaux
        self.diss_levels = {}
        self.diss_levels[0] =  self.b_el1 | self.b_el2 | self.s_el1 | self.s_el2

        # Niveau 1 : dissociés non communs directs
        diss1 = set()
        for el in self.b_el1 ^ self.b_el2: # dans l'un ou l'autre mais pas les deux 
            diss1.update(self.dic_s.get(el, set()))
        for el in self.s_el1 ^ self.s_el2: # "" ""
            diss1.update(self.dic_b.get(el, set()))

        diss1 -= self.diss_levels[0] | {el1, el2}
        if not diss1:
            return

        self.diss_levels[1] = diss1 
        level = 1
        inferiors_diss = diss1 | self.diss_levels[0] | {el1, el2}

        while True:
            current_diss = self.diss_levels[level]
            next_diss = set()

            for el in current_diss:
                next_diss.update(self.dic_b.get(el, set()))
                next_diss.update(self.dic_s.get(el, set()))

            next_diss -= inferiors_diss

            if not next_diss:
                break

            level += 1
            self.diss_levels[level] = next_diss
            inferiors_diss |= next_diss
        


def prob_pair(digraph:Dict[Any, Set[Any]], pair:Tuple):
    formula = ProbFormula(digraph)
    formula.verify()
    formula.reconstruct_subgraphs()
    subgraph_ids = formula.identify_subgraphs(pair)

# TODO : Gérer le cas 100% et 0%

    if type(subgraph_ids) == int: # S'ils font partie du même sousgraphe
        subgraph = formula.subgraphs[subgraph_ids]
        formula.sort_digraph(subgraph, pair[0], pair[1])

        print(formula.diss_levels)

# EXEMPLES D'UTILISATION       
#digraph = {"a":{"i", "b"}, "i":set(), "b":{"v", "x"}, "v":set(), "x":set()}
#digraph = {"a":{"b","i"}, "b":{"g","c"}, "c":{"x","h"}, "x":{"d"}, "d":{"e"}, "e":{"j","f"}, "f":set(), "g":set(),
#        "h":{"d","m"}, "i":set(), "j":set(), "k":{"f","n"}, "l":{"h"}, "m":set(), "n":set()}
digraph = {"a":{"b","d","i"}, "b":{"e","x"}, "c":set(), "d":set(), "e":set(), "f":{"c","e"}, "g":{"c","k"},
        "h":{"l","e"}, "j":{"h"}, "k":set(), "l":set(), "i":set(), "x":{"c"}}

prob_pair(digraph, ("x", "i"))