import numpy as np
from typing import Dict, Set
from numba import njit

# Ce script contient peu de commentaires car il se base sur d'autres pototypes. 
# Pour accéder à certains commentaires, le fichier 'biaised_randomised_order' est intéressant à consulter.

# -------- Fonctions Numba Compilées ---------

@njit
def precedes_numba(order:np.ndarray, pairs:np.ndarray, precedence: np.ndarray):
    """ 
    Incrémente 'precedence' en fonction de 'pairs'
    order : shape=(n,), pairs : shape=(m,2), precedence : shape=(m,)
    """
    n = order.shape[0] 
    pos = np.empty(n, dtype=np.int32)
    for i in range(n):
        pos[order[i]] = i

    m = pairs.shape[0] 
    for k in range(m):
        a = pairs[k, 0] 
        b = pairs[k, 1]
        if pos[a] < pos[b]:
            precedence[k] += 1

@njit
def randomised_order_numba(adj_matrix:np.ndarray, indeg_init:np.ndarray):
    """
    Tire un ordre topologique aléatoire du DAG + log probabilité
    """
    n = adj_matrix.shape[0]
    order = np.empty(n, dtype=np.int32)
    indeg = indeg_init.copy()

    zerodegs = np.empty(n, dtype=np.int32)
    zlen = 0
    for i in range(n):
        if indeg[i] == 0:
            zerodegs[zlen] = i
            zlen += 1

    pos = 0
    log_prob = 0.0
    while zlen > 0:
        index = np.random.randint(0, zlen)
        log_prob -= np.log(zlen)   # additionner log(1/zerodegs)
        current = zerodegs[index]

        zerodegs[index] = zerodegs[zlen-1]
        zlen -= 1

        order[pos] = current
        pos += 1

        for node in range(n):
            if adj_matrix[current, node] != 0:
                indeg[node] -= 1
                if indeg[node] == 0: 
                    zerodegs[zlen] = node
                    zlen +=1
    
    if pos < n:
        raise ValueError(f"Le digraphe contient un cycle : {adj_matrix}")
    
    return order, log_prob


# ------- Classe python ---------

class ProbEstimation:
    """ Classe pour organiser les estimations de probabilités """

    def __init__(self, digraph: Dict[str, Set[str]], verification: bool = True, info:bool = False):
        
        self.info = info
        self.node_to_int = {node: i for i, node in enumerate(digraph.keys())}
        self.int_to_node = {i: node for node, i in self.node_to_int.items()}

        n = len(self.node_to_int)
        self.adj_matrix = np.zeros((n, n), dtype=np.int8)
        for node, neighbors in digraph.items():
            inode = self.node_to_int[node]
            for nb in neighbors:
                ineighbor = self.node_to_int[nb]
                self.adj_matrix[inode, ineighbor] = 1

        self.indeg = np.zeros(n, dtype=np.int32)
        for node in range(n):
            self.indeg[node] = int(self.adj_matrix[:, node].sum())

        values = list(range(n))
        pairs = []
        for a in values:
            for b in values:
                if a != b:
                    pairs.append((a, b))
        self.pairs = np.array(pairs, dtype=np.int32)

        self.precedence = np.zeros(self.pairs.shape[0], dtype=np.float64)
        self.weight_sum = 0.0
        self.orders_ct = 0

        if verification:
            self.verify_acyclism()

    def verify_acyclism(self):
        """ Vérifie si le digraphe est acyclique """ 
        visited = set()
        rec_stack = set()
        def dfs(node):
            if node in rec_stack:
                return False
            if node in visited:
                return True
            visited.add(node)
            rec_stack.add(node)
            for neighbor in self.adj_matrix[node].nonzero()[0]:
                if not dfs(neighbor):
                    return False
            rec_stack.remove(node) 
            return True
        
        for node in range(self.adj_matrix.shape[0]): 
            if node not in visited :
                if not dfs(node):
                    raise Exception(f"Le digraphe donné n'est pas acyclique : {self.adj_matrix}")
                
    def randomised_order(self):
        """ Retourne un ordre + sa pondération """
        order, log_prob = randomised_order_numba(self.adj_matrix, self.indeg)
        local_precedence = np.zeros(self.pairs.shape[0], dtype=np.int64)
        precedes_numba(order, self.pairs, local_precedence)
        weight = np.exp(-log_prob)  # calcul de l'exponentielle pour obtenir p(X)
        return tuple(int(node) for node in order), local_precedence, weight
    
    def computate_orders(self, iterations:int):
        """ Monte Carlo pondéré """
        for  i in range(iterations):
            order, local_precedence, weight = self.randomised_order()
            self.orders_ct += 1
            self.precedence += local_precedence * weight
            self.weight_sum += weight

    def computate_results(self):
        if self.orders_ct == 0:
            raise ValueError("Aucun ordre topologique trouvé.")
        results = {}
        for k in range(self.pairs.shape[0]):
            a = int(self.pairs[k, 0])
            b = int(self.pairs[k, 1])
            if self.precedence[k] > 0:
                results[(self.int_to_node[a], self.int_to_node[b])] = float(self.precedence[k] / self.weight_sum)
        return results
    

# ------- Fonction utilitaire ------------

def estimate_probs(digraph:Dict[str, Set[str]], iterations:int = 1000,
                   verification:bool = True, n_jobs:int = 1, info:bool = False):
    """ Estime les probabilités de précédence entre tous les éléments d'un DAG avec Monte-Carlo pondéré """
    calc = ProbEstimation(digraph, verification, info)
    calc.computate_orders(iterations)
    return calc.computate_results()
