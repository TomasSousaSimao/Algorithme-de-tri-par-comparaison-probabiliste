import numpy as np
from typing import Dict, Set, Tuple
from numba import njit

# ATTENTION : Le script suivant n'est pas en mesure de fournir une distribution
# réellement aléatoire d'ordres topologiques car il n'applique pas la méthode
# d'échantillonnage préférentiel (comme expliqué dans le document "Algorithme de tri pas comparaison probabiliste")

# Les dictionnaires d'adjacence pour 'digraph' sont
# remplacés par des matrices d'adjacence. 
# Les objets tels que les dictionnaires, listes et
# ensembles sont remplacés par leur équivalent numpy.

# -------- Fonctions Numba Compilées au premier appel ---------

@njit
def precedes_numba(order:np.ndarray, pairs:np.ndarray, precedence: np.ndarray):
    """ 
    Incrémente 'precedence' en fonction de 'pairs'
    order : shape=(n,), pairs : shape=(m,2), precedence : shape=(m,)
    """
    n = order.shape[0] # équivalent à len(order)
    pos = np.empty(n, dtype=np.int32)
    for i in range(n): # Instantiation de pos
        pos[order[i]] = i

    m = pairs.shape[0] # équivalent à len(pairs)
    # Incrémenter precedence
    for k in range(m):
        a = pairs[k, 0] 
        b = pairs[k, 1]
        if pos[a] < pos[b]:
            precedence[k] += 1

@njit
def randomised_order_numba(adj_matrix:np.ndarray, indeg_init:np.ndarray):
    """
    Trouve un ordre topologique aléatoire du DAG ('adj_matrix')
    adj_matrix : shape=(n, n) int8 (adj_matrix[i,j] == 1 si i->j)
    indeg_init : shape=(n,)
    retourne -> order (np.ndarray int32)
    """
    n = adj_matrix.shape[0] # équivalent à len(adj_matrix)

    # ordre final
    order = np.empty(n, dtype=np.int32)
    
    # copie des degrés entrants (pour permettre la modification)
    indeg = indeg_init.copy()

    zerodegs = np.empty(n, dtype=np.int32)
    # instantiation avec compteur -> plus rapide
    zlen = 0
    for i in range(n):
        if indeg[i] == 0:
            zerodegs[zlen] = i
            zlen += 1

    pos = 0 # également compteur pour les insertions dans 'order'
    # Réutilisation du compteur pour connaître
    # le nombre de dégrés entrants égaux à 0.
    while zlen > 0: 
        # tirage aléatoire d'un éléement de 'zerodegs'
        index = np.random.randint(0, zlen)
        current = zerodegs[index]

        # Swap-delete :
        # Méthode rapide pour supprimer 'current' de 'zerodegs'
        # On échange sa place avec le dernier afin de pouvoir l'ignorer
        # après avoir décrementé zlen
        zerodegs[index] = zerodegs[zlen-1]
        zlen -= 1

        # ajouter à l'ordre grâce au compteur 'pos'
        order[pos] = current
        pos += 1

        for node in range(n):
            if adj_matrix[current, node] != 0: # si 'node' est un voisin
                indeg[node] -= 1
                # Si son degré entrant devient nul,
                # On l'ajoute à 'zerodegs'
                if indeg[node] == 0: 
                    zerodegs[zlen] = node
                    zlen +=1
    
    # Si tous les noeuds n'ont pas été placés, le DAG est cyclique
    if pos < n:
        raise ValueError(f"Le digraphe contient un cycle : {adj_matrix}")
    
    return order

# ------- Classe python non compilée ---------

class ProbEstimation:
    """ Classe pour organiser les esstimations de probabilités """

    def __init__(self, digraph: Dict[str, Set[str]], verification: bool = True, info:bool = False):
        
        self.info = info

        # Mappage de noeuds str vers des entiers -> plus rapide à traiter
        self.node_to_int = {node: i for i, node in enumerate(digraph.keys())}
        self.int_to_node = {i: node for node, i in self.node_to_int.items()}

        n = len(self.node_to_int)
        # Création de la matrice d'adjacence pour représenter le DAG
        # shape=(n,n), dtype=(int8)
        # 1 si a->b, 0 sinon
        self.adj_matrix = np.zeros((n, n), dtype=np.int8)
        for node, neighbors in digraph.items():
            inode = self.node_to_int[node]
            for nb in neighbors:
                ineighbor = self.node_to_int[nb]
                self.adj_matrix[inode, ineighbor] = 1

        # dégrés entrants
        self.indeg = np.zeros(n, dtype=np.int32)
        for node in range(n):
            # Somme de chaque colonne = degré entrant de chaque noeud
            # np.sum renvoie numpy scalar -> il faut caster en int
            self.indeg[node] = int(self.adj_matrix[:, node].sum())

        # toutes les paires a != b
        values = list(range(n))
        pairs = []
        for a in values:
            for b in values:
                if a != b:
                    pairs.append((a, b))
        self.pairs = np.array(pairs, dtype=np.int32)

        self.precedence = np.zeros(self.pairs.shape[0], dtype=np.int64)
        self.browsed_orders = set() # TODO: éventuellement réfléchir à un moyen de l'éviter
        self.orders_ct = 0

        if verification:
            self.verify_acyclism()

    def verify_acyclism(self):
        """ Vérifie si le digraphe est acyclique """ 

        visited = set()
        rec_stack = set() # pile de récursion

        def dfs(node):
            if node in rec_stack:
                return False
            if node in visited:
                return True
            visited.add(node)
            rec_stack.add(node)
            for neighbor in self.adj_matrix[node].nonzero()[0]: # retourne tous les voisins du noeud
                if not dfs(neighbor):
                    return False
            # Enlever le noeud de la pile de récursion
            # en sortant de la branche
            rec_stack.remove(node) 
            return True
        
        for node in range(self.adj_matrix.shape[0]): # n
            if node not in visited :
                if not dfs(node):
                    raise Exception(f"Le digraphe donné n'est pas acyclique : {self.adj_matrix}")
                
    def randomised_order(self):
        """ Appelle 'randomised_order_numba' """
        # Instancie un ordre topologique aléatoire du DAG
        order = randomised_order_numba(self.adj_matrix, self.indeg)
        # array de précédences local -> permet la parallelisation
        local_precedence = np.zeros(self.pairs.shape[0], dtype=np.int64)
        precedes_numba(order, self.pairs, local_precedence)
        return tuple(int(node) for node in order), local_precedence
    
    def computate_orders(self, iterations:int, early_stop:bool = True, n_jobs:int = 1):
        """ Itère sur un nombre défini de DAGs ('iterations') et incrémente 'precedence' en conséquence """
        # Limite de stagnation calculée dynamiquement
        stagnation_limit = 10 * self.adj_matrix.shape[0]
        stagnation = 0

        if n_jobs == 1 :
            for  i in range(iterations):
                order, local_precedence = self.randomised_order()
                self.orders_ct += 1
                if early_stop :
                    previous_size = len(self.browsed_orders)
                    self.browsed_orders.add(order)
                    self.precedence += local_precedence
                    if len(self.browsed_orders) == previous_size:
                        stagnation += 1
                    else:
                        stagnation = 0
                    if stagnation >= stagnation_limit:
                        if self.info:
                            print(f"Arrêt anticipé après {self.orders_ct} itérations : {len(self.browsed_orders)} ordres uniques trouvés.")
                        break
        else :
            # TODO : Permettre le multiprocessing en interne
            raise Exception("Le multiprocessing en interne n'est pas supporté pour l'instant")

    def computate_results(self):
        """ Calcule les résultats en fonction de 'precedence' et 'orders_ct' et les retourne """
        if self.orders_ct == 0:
            raise ValueError("Aucun ordre topologique trouvé.")
        results = {}
        for k in range(self.pairs.shape[0]):
            a = int(self.pairs[k, 0])
            b = int(self.pairs[k, 1])
            if self.precedence[k] > 0:
                results[(self.int_to_node[a], self.int_to_node[b])] = float(self.precedence[k] / self.orders_ct)
        return results
    
# ------- Fonction utilitaire ------------

def estimate_probs(digraph:Dict[str, Set[str]], iterations:int = 1000,
                   verification:bool = True, n_jobs:int = 1, info:bool = False):
    """ Estime les probabilités de précédence entre tous les éléments d'un DAG avec Monte-Carlo """
    calc = ProbEstimation(digraph, verification, info)
    calc.computate_orders(iterations, n_jobs=n_jobs)
    return calc.computate_results()
            

