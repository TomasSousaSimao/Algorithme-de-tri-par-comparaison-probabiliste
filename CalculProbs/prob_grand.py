#coding:utf-8
from typing import Dict, Any, Set, List, Tuple, Optional
from itertools import permutations

# ATTENTION : Le script ci-dessous n'a pas été utilisé avec les versions récentes d'autres scripts 
# avec lesquels il doit collaborer. Il risque donc de ne pas fonctionner comme attendu. 
# Le script conserve néanmoins de l'intérêt d'un point de vue théorique.

class ProbCalculation:
    """
    Classe qui gère le calcul de probabilités en parcourant tous les ordres topologiques
    possibles du digraphe.
    """

    def __init__(self, digraph:Dict[Any, Set[Any]], examinated_pairs:List[tuple], verification:bool=True, optimisation:bool=True):
        self.digraph = digraph
        self.pairs = examinated_pairs
        if verification:
            self.verify_digraph()
            self.verify_acyclism()
            self.verify_pairs()
            self.pairs_in_digraph()
        self.optimisation = optimisation
        self.opt_digraph = self.init_opt_digraph()
        self.in_deg = self.init_in_deg()
        self.precedence = self.init_precedence()
        self.visited = self.init_visited()
        self.order = self.init_order()
        self.orders_ct = 0
        self.results = self.init_results()

    def verify_acyclism(self):
        """Vérifie si le digraphe fourni est acyclique ou non"""

        print("Vérification de l'acyclisme du digraphe :")

        visited = set()     # Ensemble des noeuds déjà complètement explorés
        rec_stack = set()   # Ensemble des noeuds dans la pile de récursion

        # digraph = {"a": {"b"}, "b": {"c"}, "c": {"a"}, "d": {"e"}, "e": set()}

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
        Vérifie que 'digraph' est un dictionnaires avec des ensembles pour valeurs. De plus tous les éléments dans
        les ensembles et les clés du dictionnaire doivent avoir le même type
        """
        if not isinstance(self.digraph, dict):
            raise TypeError("'digraph' doit être un dictionnaire.")

        if not self.digraph or len(self.digraph)<2:
            raise ValueError("'digraph' doit contenir au moins 2 éléments")

        keys = list(self.digraph.keys())
        first_key_type = type(keys[0])

        for i, key in enumerate(keys):
            if not isinstance(key, first_key_type):
                raise TypeError(
                    f"Toutes les clés de 'digraph' doivent avoir le même type. "
                    f"Clé n°0 = '{first_key_type.__name__}', clé n°{i} = '{type(key).__name__}'"
                )

        for key, value in self.digraph.items():
            if not isinstance(value, set):
                raise TypeError(f"La valeur associée à la clé '{key}' doit être un ensemble (set).")

            for element in value:
                if not isinstance(element, type(key)):
                    raise TypeError(
                        f"Élément invalide dans l'ensemble associé à '{key}': "
                        f"'{element}' est de type '{type(element).__name__}', attendu '{type(key).__name__}'."
                    )
    def verify_pairs(self):
        """
        Vérifie que 'pairs' contient une liste de tuples avec deux éléments chacun et contenant le même type d'éléments
        """
        if not isinstance(self.pairs, list):
            raise TypeError("'examinated_pairs' doit être une liste de tuples.")

        if not all(isinstance(pair, tuple) for pair in self.pairs):
            raise TypeError("Tous les éléments de 'examinated_pairs' doivent être des tuples.")

        if not all(len(pair) == 2 for pair in self.pairs):
            raise ValueError("Tous les tuples doivent contenir exactement 2 éléments.")

        if not self.pairs:
            raise ValueError("La liste de 'examinated_pairs' doit contenir au moins un tuple")

        first_types = tuple(type(el) for el in self.pairs[0])

        for i, pair in enumerate(self.pairs[1:], start=1):
            if tuple(type(el) for el in pair) != first_types:
                raise TypeError(
                    f"Le tuple à l'index '{i}' n'a pas les mêmes types d'éléments que le premier tuple : attendu '{first_types}', trouvé '{tuple(type(el) for el in pair)}'."
                )
            
    def pairs_in_digraph(self):
        """
        Vérifie que tous les éléments de 'pairs' sont des clés de 'digraph'
        """
        for pair in self.pairs:
            for element in pair:
                if element not in self.digraph.keys():
                    raise ValueError(f"L'élément {element} de la paire {pair} de 'examinated_pairs' ne fait pas partie du digraphe")

    def init_opt_digraph(self):
        """
        Applique une méthode d'optimisation déduite du constat fait avec 'simul_probas.py' :
        "La probabilité qu'un noeud précède un autre dans un ordre topologique ne dépend PAS du nombre
        de noeuds du graphe orienté"
        Ainsi, si certains noeuds isolés, non-pertinents pour le calcul sont enlevés, cela ne change pas les 
        probabilités relatives aux autres noeuds. De plus, les probabilités de ces noeuds mêmes sont simples 
        à calculer (voir la méthode precedes()).
        Retourne un digraphe (de la forme : dict = {noeud:voisins}) semblable à 'self.digraph' mais sans 
        les noeuds isolés (i.e. dont le degré entrant et sortant est nul).
        """
        if self.optimisation:
            # Imaginons le digraphe suivant : digraph = {"a" : ["b", "c"], "b" : [], "c" : ["e"], "d" : [], "e" : []}
            opt_digraph = {}
            for element in self.digraph: # Pour chaque élément du digraphe : "a", "b", "c", "d", "e"
                if self.digraph[element] != set(): # S'il renvoie un ensemble non-vide : "a", "c"
                    opt_digraph[element] = self.digraph[element] # On l'ajoute également comme clé du nouveau graphe avec la même liste de retour
            # Le nouveau graphe actuel serait donc : opt_digraph = {"a" : ["b", "c"], "c" : ["e"]}

            for element in self.digraph: # pour chaque élément du digraphe : "a", "b", "c", "d", "e" 
                if self.digraph[element] != set(): # S'il renvoie un ensemble non-vide : "a", "c"        
                    for sub_element in self.digraph[element]: # Pour chaque élement de cette liste : D'abord : "b", "c" Et ensuite : "e"
                        if sub_element not in opt_digraph : # Si l'élément n'est pas encore dans le nouveau graphe : D'abord : "b" Et ensuite "e"
                                opt_digraph[sub_element] = set() # On l'ajoute avec un ensemble vide
            # Le nouveau graphe devient alors : opt_digraph = {"a" : ["b", "c"], "c" : ["e"], "b" : [], "e" : []}

            # On ne fait pas les deux dans la même boucle for pour pas que l'un ne détruise le travail de l'autre
            # Et ainsi (respecter la condition "not in opt_digraph")
            return opt_digraph
        else : return self.digraph

    def init_in_deg(self):
        """
        Indique le dégré entrant (soit le nombre d'arcs arrivant vers un sommet) de chaque sommet du digraphe.
        Retourne un dictionnaire de la forme : {noeud:dégré entrant}
        """
        in_deg = {node: 0 for node in self.digraph}
        for node in self.digraph:
            for neighbor in self.digraph[node]:
                in_deg[neighbor] += 1
        return in_deg
    
    def init_precedence(self):
        """
        Crée le dictionnaire 'precedence' dont les valeurs commencent à zéro et indiquent pour chaque paire
        de noeuds le nombre de fois où le premier noeud était avant le deuxième dans les ordres topologiques
        analysés jusque-là (avec 'precedes()' appelé dans 'backtracking_algo()').
        Retourne un dictionnaire de la forme : {(paire de noeuds):0}
        """
        return {tupl : 0 for tupl in self.pairs}
    
    def init_visited(self):
        """
        Crée la liste 'visited' qui indiquera quels noeuds ont été parcourus pas 'backtracking_algo' en les stockant.
        Retourne une liste vide
        """
        return []
    
    def init_order(self):
        """
        Crée la liste de tuples 'order' qui est vide initiallement et qui changera en permanence au cours de 
        'backtracking_algo'. Indique un ordre topologique possible du digraphe.
        """
        return []
    
    def init_results(self):
        """
        Crée le dictionnaire 'results' qui a pour clés chaque tuple de 'pairs' et pour valeurs 0. Il sera modifié
        à la fin du Calcul pour stocker les résultats.
        """
        return {pair:None for pair in self.pairs}

    def precedes(self, order:list=None, pairs:List[tuple]=None, precedence:Optional[Dict[Tuple, int]]=None):
        """
        Identifie quel noeud précède quel noeud parmi une liste de paires de noeuds donnée ('self.pairs')
        par rapport à un ordre topologique précis ('order').
        Incrémente 'self.precedence' en conséquence.
        """
        if not any((order, pairs, precedence)):
            for pair in self.pairs:    
                if pair[0] in self.order and pair[1] in self.order: # Car certains éléments ont été enlevés par l'optimisation
                    index1 = self.order.index(pair[0])
                    index2 = self.order.index(pair[1])
                    # Si element1 est avant element2 dans la liste
                    if index1 < index2 : self.precedence[pair] += 1
                # (nombre d'éléments suivant celui qui est dans la liste + 1)/(nombre d'éléments de la liste + 1)
                elif pair[0] in self.order and pair[1] not in self.order :
                        self.precedence[pair] += ((len(self.order)+1) - (self.order.index(pair[0])+1)) / (len(self.order)+1)
                elif pair[0] not in self.order and pair[1] in self.order :
                        self.precedence[pair] += ((len(self.order)+1) - (self.order.index(pair[1])+1)) / (1 + len(self.order))
                # Le cas (else où les deux ne sont pas dans order ne sera gèré qu'à la fin)
        else :
            # Même code avec les variables facultatives
            for pair in pairs:    
                if pair[0] in order and pair[1] in order:
                    index1 = order.index(pair[0])
                    index2 = order.index(pair[1])
                    if index1 < index2 : precedence[pair] += 1
                elif pair[0] in order and pair[1] not in order :
                        precedence[pair] += ((len(order)+1) - (order.index(pair[0])+1)) / (len(order)+1)
                elif pair[0] not in order and pair[1] in order :
                        precedence[pair] += ((len(order)+1) - (order.index(pair[1])+1)) / (1 + len(order))
            return precedence


    def backtracking_algo(self):
        """
        Parcourt tous les ordres topologiques de 'opt_digraph' et actualise le dictionnaire 'precedence' en appelant la
        méthode 'precedes()' à chaque nouvel ordre (stocké dans 'order') trouvé. 
        """
        complete_order = True
        # Pour chaque noeud, si son degré est 0 (obligatoire si on ne veut pas être obligés de retourner en arrière dans un digraphe
        # acyclique) et que l'algorithme ne l'a pas encore "visité".
        # Alors : On le visite, et on le rajoute à order qui décrit le trajet effectué par l'algorithme
        for node in self.opt_digraph:
            if self.in_deg[node] == 0 and node not in self.visited:
                self.visited.append(node)
                self.order.append(node)

        # Puis, on baisse le dégré entrant de tous les voisins
                for neighbor in self.opt_digraph[node]:
                    self.in_deg[neighbor] -= 1

        # On relance la fonction à l'intérieur d'elle-même pour continuer à ajouter des sommets
        # La subtilité, c'est que quand tous les noeuds viennent d'être ajoutés, alors cette fonction est appelée,
        # Puis on rentre dans le niveau récursif inférieur mais puisque tous les noeuds sont visités, la boucle for ne
        # fait rien donc complete_order reste vrai et l'ordre topologique est ajoutée à la liste. Puis la fonction se
        # finit et seulement ensuite, la partie qui dévisite le noeud et rechange le degré des voisins arrive afin de pouvoir
        # continuer à trouver des ordres.
                self.backtracking_algo()

                self.visited.remove(node)
                self.order.pop()
                for neighbor in self.opt_digraph[node]:
                    self.in_deg[neighbor] += 1

                complete_order = False

        if complete_order :
            self.precedes() # Actualisation de 'precedence'
            self.orders_ct += 1 # Augmentation du nombre d'ordres trouvés 
            print(self.order)

        
    def computate_results(self):
        """
        Calcule la probabilité qu'un élément précède un autre dans chaque tuple de 'pairs' à l'aide des informations
        stockés dans 'precedence'. 
        Modifie 'results' de la forme : {(paire de noeuds:probabilité de précédence)}
        """
        if self.orders_ct == 0:
            raise ValueError(
            "Aucun ordre topologique n'a été trouvé. Vérifiez le digraphe, les paires."
            "Peut-être backtracking_algo n'as pas été effectué ?"
            )

        for pair in self.pairs :
            if self.precedence[pair] > 0.0 :
                self.results[pair] = (self.precedence[pair]/self.orders_ct)               
            elif self.precedence[pair] == 0.0 :
                inversed_pair = pair[::-1]
                if inversed_pair in self.pairs:
                    if self.precedence[inversed_pair] == 0.0 : # Alors les deux éléments ont été enlevés de opt_digraph
                        self.results[pair] = 0.5
                        self.results[inversed_pair] = 0.5 # Ne sert techniquement à rien 
                    elif self.precedence[inversed_pair] == self.orders_ct : # Normal, l'un était plus grand que l'autre
                        self.results[pair] = 0.0
                        self.results[inversed_pair] = 1 # Ne sert techniquement à rien
                    else : # Anormal, il ne devrait pas y avoir d'autre cas
                        raise Exception(
                            f"Un cas de précédences anormal est survenu entre la paire '{pair}' et la paire '{inversed_pair}'"
                            "Informations utiles à la résolution du problème :"
                            f"Précédences dans : \n Paire '{pair}' = {self.precedence[pair]}, \n Paire '{inversed_pair}' = {self.precedence[inversed_pair]}"
                            f"Nombre d'ordres topologiques en tout : {self.orders_ct}"
                            f"Résultat escompté pour chaque paire : \n Paire '{pair} : {self.precedence[pair]/self.orders_ct}'"
                            f"Paire '{inversed_pair} : {self.precedence[inversed_pair]/self.orders_ct}"
                        )
                else: self.results[pair] = 0.5

def computate_probs(digraph:Dict[Any, Set[Any]], examinated_pairs:List[tuple], verification:bool=True, optimisation:bool=True):
    """
    Cacule la pobabilité que le premier noeud d'une paire précède le deuxième noeud de la paire dans l'ordre topologique correct
    d'un digraphe fourni, pour une liste de plusieurs paires. Pour cela, parcourt tous les ordres topologiques possibles du digraphe.
    (Ou presque tous si optimisation=True)
    Retourne un dictionnaire de la forme : {(paire de noeuds):probabilité de précédence du premier noeud par rapport au deuxième}
    """
    calculation = ProbCalculation(digraph, examinated_pairs, verification, optimisation)
    print("Calcul de tous les ordres topologiques : \n")
    calculation.backtracking_algo()
    print("\nCalcul des probabilités..\n")
    calculation.computate_results()
    print("Fin du calcul de probabilités")
    return calculation.results

def generate_pairs(dictionary):
    """
    Genère toutes les paires possibles à comparer
    a, b et b, a sont distincts. Utile pour tester des digraphes.
    """
    values = list(dictionary.keys())
    pairs = list(permutations(values, 2))
    return pairs

# EXEMPLE D'UTILISATION
# digraph = {"8": set(), "6": set(), "3": set(), "2": set(), "7": set(), "10": set(), "5": set(), "1": {"3", "4", "5", "6", "7", "8"}, "9": set(), "4": set()}
# examinated_pairs = generate_pairs(digraph)
# results = computate_probs(digraph, examinated_pairs)
# print("--------------RESULTATS-------------")
# print(results)