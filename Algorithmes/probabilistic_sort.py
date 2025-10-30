from typing import Dict, List, Any, Set
import time
from itertools import permutations
import random
from CalculProbs.graph_generation import generate_dag
from CalculProbs.prob_grand import computate_probs
from CalculProbs.probs_by_components import calculate_probs_with_subgraphs
from CalculProbs.opt_randomised3 import estimate_probs

# Ceci est le script principal utilisé pour effectuer le fonctionnement de l'algorithme de tri probabiliste pour un
# DAG. Il peut être exécuté en local, mais pour les expérimentations, d'autres scriptes ont été utilisés qui 
# appelent ce script afin de paralleliser le processus et de l'effectuer pour un grand nombre de DAGs.

class ProbsAlgo:
    """
    Algorythme de tri par comparaison utilisant une méthode probabiliste pour choisir ses compairaisons
    """
    def __init__(self, real_order:List[Any], digraph:Dict[Any, Set[Any]], comparison_series:bool=False, priority_prob:float=0.5, info:bool=True):
        self.info = info
        if self.info :
            self.start_time = time.time()
            print("Initialisation des variables")
        self.real_order = real_order
        self.digraph = digraph
        self.verify_real_order()
        self.pairs = self.init_pairs()
        self.comparison_series = comparison_series
        self.already_compared = self.init_already_compared()
        self.probabilities = self.init_probabilities()
        self.priority_prob = priority_prob
        if self.info :
            print("Début du tri probabiliste \n")

    def verify_real_order(self):
        """
        Vérifie que 'real_order' est une liste d'éléments de même type et que chaque clé et valeur de 'digraph' 
        est un élément de 'real_order'
        """
        if not isinstance(self.real_order, list):
            raise TypeError("'real_order' doit être une liste")

        if not self.real_order:
            raise ValueError("'real_order' ne doit pas être vide")

        # Vérifie que tous les éléments sont du même type que le premier
        first_type = type(self.real_order[0])
        if not all(isinstance(elem, first_type) for elem in self.real_order):
            raise TypeError(
                "Tous les éléments de 'real_order' doivent être du même type")

        # Rassemble tous les noeuds du graphe
        all_nodes = set(self.digraph.keys())
        for neighbors in self.digraph.values():
            all_nodes.update(neighbors)

        if not all(node in self.real_order for node in all_nodes):
            raise ValueError("Tous les noeuds du graphe doivent apparaître dans 'real_order'")

    def init_already_compared(self):
        """
        Crée une liste de noeuds qui commence vide dans laquelle seront stockés les noeuds
        déjà comparés.
        (Seulement dans le cas de series de comparaisons)
        """
        if self.comparison_series:
            return []
        else : None


    def init_probabilities(self):
        """
        Crée le dictionnaire de probabilités dans lequel seront stockées les probabilités retournées
        par l'algorythme de calcul de probabilités choisi.
        """
        return {}

    def init_pairs(self):
        """
        Genère toutes les paires de noeuds existantes dans le digraphe (a, b et b, a sont distincts).
        Retourne une liste de tuples de la forme : [(noeud, noeud)].
        """
        values = list(self.digraph.keys())
        pairs = list(permutations(values, 2))
        return pairs

    def closest_to_half(self):
        """
        Retourne la ou les paires de noeuds de 'results' dont la probabilité retournée est la plus proche de "priority_prob" (0.5 par défaut).
        """

        # Si on effectue des séries de comparaisons
        if self.comparison_series :
            min_diff = 1  # Valeur initiale au dessus de la valeur maximale (0.5)
            closest_nodes = []
            for nodes, prob in self.probabilities.items():
                if not self.already_compared[nodes[0]] and not self.already_compared[nodes[1]] and prob != 0 and prob != 1 :
                    diff = abs(prob - self.priority_prob)  # Distance à priority_prob
                    if diff < min_diff :
                        min_diff = diff
                        closest_nodes = [nodes]
                    elif diff == min_diff:
                        closest_nodes.append(nodes)  # Ajouter une autre clé ayant la même distance
            return closest_nodes
        # Si on n'effectue pas des séries de comparaisons
        else :
            min_diff = 1
            closest_nodes = []
            for nodes, prob in self.probabilities.items():
                if prob != 0 and prob != 1 : # Exclusions des cas limites
                    diff = abs(prob - self.priority_prob)  # Distance à priority_prob
                    if diff == 0 :
                        closest_nodes = [nodes]
                        break # On a besoin d'une seule paire
                    elif diff < min_diff:
                        min_diff = diff
                        closest_nodes = [nodes]
            return closest_nodes
        
    def compare(self):
        """
        Effectue une (ou plusieurs si 'comparisons_series' = True) comparaisons et modifie 'digraph' avec l'information
        récupèrée. Identifie les comparaisons à faire avec 'closest_to_half'.
        """
        nodes_to_compare = self.closest_to_half() # Récupération des noeuds à comparer
        if not nodes_to_compare:
            return
        
        # Par défaut on choisit de comparer la première paire de la liste
        pair = nodes_to_compare[0]
        
        index1 = self.real_order.index(pair[0])
        index2 = self.real_order.index(pair[1])
        if self.info :
            print(f"\nComparaison de '{pair[0]}' et de '{pair[1]}' car P({pair[0]},{pair[1]}) = {self.probabilities.get(pair)}\n")
        if index1 < index2:
            self.digraph[pair[0]].add(pair[1])
            if self.info :
                print(f"'{pair[0]}' vient avant '{pair[1]}' dans l'ordre réel\n")
        elif index1 > index2:
            self.digraph[pair[1]].add(pair[0])
            if self.info :
                print(f"'{pair[1]}' vient avant '{pair[0]}' dans l'ordre réel\n")
        else : # Ils ne devraient jamais être égaux
            raise IndexError(
                f"Les deux élément de la paire '{pair}' ont le même index :'{index1}' dans l'ordre réel :'{self.real_order}'"
                f"Peut-être est-ce le même élément ? Ou real_order est incorrect ?"
            )
        
        if self.comparison_series:
            self.already_compared.extend(pair[0], pair[1])
            self.compare()
    
    def all_orders_probs(self, verification:bool=True):
        """
        Cacule la pobabilité que le premier noeud d'une paire précède le deuxième noeud de la paire dans l'ordre topologique correct
        d'un digraphe fourni, pour toutes les paires de 'pairs'. Pour cela, parcourt (presque) tous les ordres topologiques possibles
        du digraphe. 
        Modifie 'probabilities' ainsi : {(paire de noeuds):probabilité de précédence du premier noeud par rapport au deuxième}
        """
        self.probabilities = computate_probs(self.digraph, self.pairs, verification)

    def subgraphs_probs(self, verification:bool=True):
        """
        Calcule la probabilité que le premier noeud d'une paire précède le deuxième noeud de la paire dans l'ordre topologique correct 
        d'un digraphe fourni, pour toutes les paires de 'pairs'. Pour cela, divise le digraph et sous-graphes faiblement connexes et
        parcourt tous leurs ordres topologiques possibles. Puis concatène les données obtenues pour calculer les probabilités.
        Modifie 'probabilities' ainsi : {(paire de noeuds):probabilité de précédence du premier noeud par rapport au deuxième}
        """
        self.probabilities = calculate_probs_with_subgraphs(self.digraph, self.pairs, verification)

    def estimated_probs(self, iterations:int=1000, verification:bool=False):
        self.probabilities = estimate_probs(self.digraph, iterations=iterations, verification=verification, n_jobs=1)

    def verify_solution(self):
        """
        Vérifie si le digraphe a été résolu (un seul ordre topologique restant). Pour cela détermine si toutes les probabilités
        de 'probabilities' sont égales à 0.0 ou à 1.0.
        Retourne 'True' si c'est le cas, 'False' sinon.
        """
        for probability in self.probabilities.values():
            if probability != 0.0 and probability != 1.0:
                return False
        # Si toutes les probabilités sont 0.0 ou 1
        return True
    
    def return_solution(self):
        """
        Retourne le seul et bon ordre topologique de 'digraph' résolu sous la forme : [noeud]
        """
        # Calcul du degré d'entrée de chaque noeud
        in_degree = {node: 0 for node in self.digraph}
        for neighbors in self.digraph.values():
            for neighbor in neighbors:
                in_degree[neighbor] += 1

        # Initialisation de la "file" avec les noeuds de degré d'entrée nul
        queue = [node for node in self.digraph if in_degree[node] == 0]
        order = []

        while queue:
            node = queue.pop(0) 
            order.append(node)
            for neighbor in self.digraph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        return order
          
def probabilistic_sort(real_order:List[Any], digraph:Dict[Any, Set[Any]], comparison_series:bool=False):
    """
    Trie des éléments par comparaison en utilisant une séléction probabiliste des éléments à comparer.
    Version non-optimiséé.
    """
    calculation = ProbsAlgo(real_order, digraph, comparison_series)

    Sorted = False
    steps_count = 1
    while not Sorted:
        print(f"-------------ÉTAPE N°{steps_count}------------")
        if steps_count == 1:
            calculation.all_orders_probs()
        else : calculation.all_orders_probs(verification=False)
        print(calculation.probabilities)
        Sorted = calculation.verify_solution()
        if Sorted : break # pour sortir plus vite
        calculation.compare()
        steps_count += 1
    print("Fin du tri \n")
    print(f"La solution est : {calculation.return_solution()}")
    print(f"L'ordre utilisé est : {real_order}")

    end_time = time.time() 
    run_time = end_time - calculation.start_time
    # Formatage : minutes, secondes, millisecondes
    minutes = int(run_time // 60)
    seconds = int(run_time % 60)
    milliseconds = int((run_time - int(run_time)) * 1000)
    print(f"Temps d'exécution : {minutes} min {seconds} s {milliseconds:03d} ms")
    return digraph

def opt_probabilistic_sort(real_order:List[Any], digraph:Dict[Any, Set[Any]], comparison_series:bool=False):
    """
    !!! Toujours appeler avec if __name__=='__main__': car contient du multiprocessing !!!
    Trie des éléments par comparaison en utilisant une séléction probabiliste des éléments à comparer.
    Version optimisée.
    """
    calculation = ProbsAlgo(real_order, digraph, comparison_series)

    Sorted = False
    steps_count = 1
    while not Sorted:
        print(f"-------------ÉTAPE N°{steps_count}------------")
        if steps_count == 1: # On n'effectue la vérification des données que la première fois
            calculation.subgraphs_probs()
        else : calculation.subgraphs_probs(verification=False)
        print(calculation.probabilities)
        Sorted = calculation.verify_solution()
        if Sorted : break # pour sortir plus vite
        calculation.compare()
        steps_count += 1
    print("Fin du tri \n")
    print(f"La solution est : {calculation.return_solution()}")
    print(f"L'ordre utilisé est : {real_order}")

    end_time = time.time() 
    run_time = end_time - calculation.start_time
    # Formatage : minutes, secondes, millisecondes
    minutes = int(run_time // 60)
    seconds = int(run_time % 60)
    milliseconds = int((run_time - int(run_time)) * 1000)
    print(f"Temps d'exécution : {minutes} min {seconds} s {milliseconds:03d} ms")
    return digraph

def MonteCarlo_sort(real_order:List[str], digraph:Dict[str, Set[str]], iterations:int, priority_prob:float=0.5, comparison_series:bool=False, info:bool=True):
    """
    Trie des éléments en utilisant la méthode de Monte-Carlo
    """
    initial_order = [element for element in digraph]
    calculation = ProbsAlgo(real_order, digraph, comparison_series, priority_prob=priority_prob, info=info)

    Sorted = False
    steps_count = 1
    while not Sorted:
        if info :
            print(f"-------------ÉTAPE N°{steps_count}------------")
        if steps_count == 1:
            calculation.estimated_probs(iterations=iterations, verification=True)
        else : calculation.estimated_probs(iterations=iterations)
        if info :
            probs_arrondies = {k: round(v, 2) for k, v in calculation.probabilities.items()}
            print(f"probabilités obtenues : {probs_arrondies}")
        Sorted = calculation.verify_solution()
        if Sorted : break # pour sortir plus vite
        calculation.compare()
        if info :
            print(f"digraph actuel : {calculation.digraph}")
        steps_count += 1
    if info :
        print("Fin du tri \n")
        print(f"L'ordre initial était : {initial_order}")
        print(f"La solution est : {calculation.return_solution()}")
        print(f"L'ordre utilisé est : {real_order}")
        print(f"Le tri a été effectué en {steps_count} comparaisons")

    if info :
        end_time = time.time() 
        run_time = end_time - calculation.start_time
        # Formatage : minutes, secondes, millisecondes
        minutes = int(run_time // 60)
        seconds = int(run_time % 60)
        milliseconds = int((run_time - int(run_time)) * 1000)
        print(f"Temps d'exécution : {minutes} min {seconds} s {milliseconds:03d} ms")
    return steps_count
# ----------------------------------------------------------------------- VARIABLES ---------------------------------------------------------------------------------



# Pour utiliser prob_grand
#sorted_digraph = probabilistic_sort(order_used, digraph)

# Pour utiliser probs_by_components
# if __name__=='__main__': 
#     sorted_digraph = opt_probabilistic_sort(order_used, digraph)

# Pour utiliser estimate_probs
# comp_nb = MonteCarlo_sort(real_order, digraph)

