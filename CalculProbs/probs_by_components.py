#coding:utf-8
from typing import Dict, Any, Set, List
import math
from itertools import permutations
import multiprocessing
from functools import partial
from CalculProbs.prob_grand import ProbCalculation, generate_pairs

# ATTENTION : Le script ci-dessous n'a pas été utilisé avec les versions récentes d'autres scripts 
# avec lesquels il doit collaborer. Il risque donc de ne pas fonctionner comme attendu. De plus, le 
# multiprocessing utilisé est incompatible avec celui utilisé dans d'autres fichiers.
# Le script conserve néanmoins de l'intérêt d'un point de vue théorique.


class ProbsByComponents(ProbCalculation):
    def __init__(self, digraph:Dict[Any, Set[Any]], examinated_pairs:List[tuple], verification:bool=True):
        super().__init__(digraph, examinated_pairs, verification=verification, optimisation=False)

        # Supression des attributs inutiles 
        names = ["precedence", "order", "orders_ct", "visited", "in_deg"]
        for name in names:
            if hasattr(self, name): delattr(self, name)

        self.undigraph = self.init_undigraph()
        self.components = self.init_components()
        self.subgraphs = self.init_subgraphs()
        self.subgraphs_to_calculate = self.init_subgraphs_to_calculate()
        self.subgraphs_pairs = self.init_subgraphs_pairs()
        self.subgraphs_indeg = self.init_subgraphs_indeg()
        self.subgraphs_precedences = self.init_subgraphs_precedences()
        self.subgraphs_posrates = self.init_subgraphs_posrates()
        self.subgraphs_orders = self.init_subgraphs_orders()
        self.subgraphs_visiteds = self.init_subgraphs_visiteds()
        self.subgraphs_orders_cts = self.init_subgraphs_orders_cts()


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
    
    def init_subgraphs_to_calculate(self):
        """
        Crée l'ensemble d'entiers 'subgraphs_to_calculate' qui stockera les entiers renvoyant aus sousgraphes de 'subgraphs'
        que l'on souhaite parcourir dans le calcul de probabilités. subgraphs_to_calculate = {entier}
        Retourne un ensemble vide.
        """
        return set()
    
    def init_subgraphs_pairs(self):
        """
        Crée le dictionnaire 'subgraphs_pairs' qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs' 
        renverra une liste de toutes les paires d'éléments du sousgraphe en question. subgraphs_pairs = {entier:[paire]}
        Retourne un dictionnaire vide.
        """
        return {}
    
    def init_subgraphs_indeg(self):
        """
        Crée le dictionnaire 'subgraphs_indeg' qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs' 
        renverra un dictionnaire indiquant le degré entrant de chaque noeud du sousgraphe. subgraphs_indeg = {entier:{noeud:indeg}}
        Retourne un dictionnaire vide.
        """
        return {}
    
    def init_subgraphs_precedences(self):
        """
        Crée le dictionnaire 'subgraphs_precedences' qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs'
        renverra un dictionnaire avec des tuples comme clés et qui renvoient le nombre de fois où le premier noeud du tuple
        était avant le deuxième dans les ordres topologiques analysés jusque-là (avec 'precedes()' appelé dans 'backtracking_algo()').
        subgraphs_precedence = {entier:{tuple:entier}}
        Retourne un dictionnaire vide.
        """
        return {}
    
    def init_subgraphs_posrates(self):
        """
        Crée le dictionnaire 'subgraphs_posrates' qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs'
        renverra un dictionnaire de dictionnaires dont les clés sont des noeuds et dont les dictionnaires contiennent des entiers
        comme clés et valeurs. Les clés représentent une position d'ordre topologique et les valeurs le nombre de fois où l'élément y 
        a été. subgraphs_posrates = {entier: {noeud: {entier,entier} } }
        Retourne un dictionnaire vide 
        """
        return {}
    
    def init_subgraphs_orders(self):
        """
        Crée le dictionnaire 'subgraphs_orders'qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs'
        renverra une liste indiquant un ordre topologique du sousgraphe. Utile dans 'backtracking_algo()'.
        subgraphs_orders = {entier:liste}
        Retourne un dictionnaire vide
        """
        return {}

    def init_subgraphs_visiteds(self):
        """
        Crée le dictionnaire 'subgraphs_visiteds'qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs'
        renverra une liste indiquant les noeuds déjà parcourus par'backtracking_algo()'.
        subgraphs_visiteds = {entier:liste}
        Retourne un dictionnaire vide
        """
        return {}
    
    def init_subgraphs_orders_cts(self):
        """
        Crée le dictionnaire 'subgraphs_orders_cts'qui pour chaque entier renvoyant à un sousgraphe spécifique de 'subgraphs'
        renverra un entier indiquant le nombre d'ordres topologiques déjà parcourus par 'backtracking_algo'.
        subgraphs_orders_cts = {entier:entier}
        Retourne un dictionnaire vide
        """
        return {}

    def identify_subgraph(self, node):
        """
        Pour un noeud, détermine de quel subgraph de 'subgraphs' il fait partie.
        Retourne le subgraph en question.
        """
        for number, subgraph in self.subgraphs.items():
            if node in subgraph:
                return number
        # Si la fonction a continué jusqu'ici c'est qu'il y avait une erreur      
        raise ValueError(f"L'élément {node} n'appartient à aucun sous-graphe de subgraphs : \n {self.subgraphs}")

    def weakly_connected_components(self):
        """
        Modifie 'components' en y stockant toutes les composantes faiblement connexes de 'digraph' et en les calculant
        à l'aide d'un algorythme de Depth-First Search (Généré par ChatGPT). 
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

    def prepare_subgraphs(self):
        """
        Trouve les sousgraphes importants à parcourir dans 'subgraphs'  afin de calculer toutes les probabilités demandées.
        Modifie 'subgraphs_to_calculate' en y stockant l'entier renvoyant aux sousgraphes en question dans 'subgraphs'.
        En fonction de 'subgraphs_to_calculate':
        Modifie 'subgraphs_pairs' 
        Modifie 'subgraphs_indeg' 
        Modifie 'subgraphs_precedences'
        Modifie 'subgraphs_posrates'
        Modifie 'subgraphs_orders' 
        Modifie 'subgraphs_visiteds' 
        Modifie 'subgraphs_orders_cts' 
        """
        for pair in self.pairs :
            for node in pair : 
                self.subgraphs_to_calculate.add(self.identify_subgraph(node))

        for number in self.subgraphs_to_calculate:

            # Modification de 'subgraphs_pairs'
            self.subgraphs_pairs[number] = []
            for pair in self.pairs:
                if pair[0] in self.subgraphs[number].keys() and pair[1] in self.subgraphs[number].keys():
                    self.subgraphs_pairs[number].append(pair)
            
            # Modification de 'subgraphs_indeg' 
            self.subgraphs_indeg[number] = {node: 0 for node in self.subgraphs[number]}
            for node in self.subgraphs[number]:
                for neighbor in self.subgraphs[number][node]:
                    self.subgraphs_indeg[number][neighbor] += 1

            # Modification de 'subgraphs_precedences'
            self.subgraphs_precedences[number] = {pair:0 for pair in self.subgraphs_pairs[number]}
            # Modification de 'subgraphs_posrates'
            self.subgraphs_posrates[number] = {node: {position:0 for position in range(1, len(self.subgraphs[number])+1)} for node in self.subgraphs[number]}

            # Modification de 'subgraphs_orders'
            self.subgraphs_orders[number] = []
            # Modification de 'subgraphs_visiteds'
            self.subgraphs_visiteds[number] = []
            # Modification de 'subgraphs_orders_cts'
            self.subgraphs_orders_cts[number] = 0  

    def increment_posrates(self, order:list, posrates:Dict[Any,Dict[int,int]]):
        """
        Incrémente 'posrates' en fonction de 'order' afin de compter le nombre
        de fois où chaque élément de posrates a été à une certaine position pour chaque
        'order'.
        Retourne 'posrates'
        """
        for element in posrates:
            position = order.index(element) + 1
            posrates[element][position] += 1
        return posrates

    def backtracking_algo(self, subgraph:int):
        """
        Redéfinition de la fonction de même nom de la classe mère afin de stocker également les informations supplémentaires
        dans 'subgraphs_posrates' et modifier des informations spécifiques à un seul sous-graphe plutôt que le digraphe en entier.
        Utilise 'subgraphs_orders' et 'subgraphs_visiteds' pour le calcul.
        Modifie 'subgraphs_precedences', 'subgraphs_posrates' et 'subgraphs_orders_cts'.
        """
        complete_order = True
        # Pour chaque noeud, si son degré est 0 (obligatoire si on ne veut pas être obligés de retourner en arrière dans un digraphe
        # acyclique) et que l'algorithme ne l'a pas encore "visité".
        # Alors : On le visite, et on le rajoute à order qui décrit le trajet effectué par l'algorithme
        for node in self.subgraphs[subgraph]:
            if self.subgraphs_indeg[subgraph][node] == 0 and node not in self.subgraphs_visiteds[subgraph]:
                self.subgraphs_visiteds[subgraph].append(node)
                self.subgraphs_orders[subgraph].append(node)

        # Puis, on baisse le dégré entrant de tous les voisins
                for neighbor in self.subgraphs[subgraph][node]:
                    self.subgraphs_indeg[subgraph][neighbor] -= 1

        # On relance la fonction à l'intérieur d'elle-même pour continuer à ajouter des sommets
        # La subtilité, c'est que quand tous les noeuds viennent d'être ajoutés, alors cette fonction est appelée,
        # Puis on rentre dans le niveau récursif inférieur mais puisque tous les noeuds sont visités, la boucle for ne
        # fait rien donc complete_order reste vrai et l'ordre topologique est ajoutée à la liste. Puis la fonction se
        # finit et seulement ensuite, la partie qui dévisite le noeud et rechange le degré des voisins arrive afin de pouvoir
        # continuer à trouver des ordres.
                self.backtracking_algo(subgraph=subgraph)

                self.subgraphs_visiteds[subgraph].remove(node)
                self.subgraphs_orders[subgraph].pop()
                for neighbor in self.subgraphs[subgraph][node]:
                    self.subgraphs_indeg[subgraph][neighbor] += 1

                complete_order = False

        if complete_order :
            self.subgraphs_precedences[subgraph] = self.precedes(self.subgraphs_orders[subgraph], self.subgraphs_pairs[subgraph], self.subgraphs_precedences[subgraph])
            self.subgraphs_posrates[subgraph] = self.increment_posrates(self.subgraphs_orders[subgraph], self.subgraphs_posrates[subgraph])
            self.subgraphs_orders_cts[subgraph] += 1
            print(self.subgraphs_orders[subgraph])

    def browse_subgraph(self, subgraph:int):
        """
        Appele 'backtracking_algo' et retourne ses résultats.
        Retourne 'subgraph', 'precedences', 'posrates' et orders_cts'
        """
        self.backtracking_algo(subgraph)
        return (
            subgraph, 
            self.subgraphs_precedences[subgraph],
            self.subgraphs_posrates[subgraph],
            self.subgraphs_orders_cts[subgraph]
            )
    
    def prob_be_x(self, posrate, order_ct):
        """
        Crée un dictionnaire de dictionnaires (probs_be_x_dict) qui pour chaque noeud :
        pour chaque position que peut prendre ce noeud (de 1 à len(graphe)+1) renvoie la probabilité qu'il la prenne.
        Renvoie un dictionnaire de la forme : {noeud: {position:probabilité} }
        """
        # Instantiation initiale 
        prob_be_x_dict = {node : {position : 0 for position in range(1, len(posrate)+1)} for node in posrate}
        # Ajout des valeurs
        for node in posrate:
            for position in range(1, len(posrate)+1) : # Pour chaque position que peut prendre l'élément
                frequence_dict = posrate[node]
                prob_be_x_dict[node][position] = frequence_dict[position]/order_ct
        return prob_be_x_dict
    
    def prob_a_before(self, dict1, dict2):
        """
        Calcule la probabilité que l'élément auquel est assossié le dictionnaire de probabilités dict1 vienne avant l'élément auquel
        est assossié dict2 dans le bon ordre topologique du digraphe. (Probabilité que a vienne avant b)
        Ceci est la fonction la plus importante du scripte. Pour des explications supplémentaires concernant la fonction, 
        se reférer au document Word "Calcul de Probabilités avec Sousgraphes" assossié.
        """
        n1 = len(dict1)
        n2 = len(dict2)
        combinaisons = math.factorial(n1+n2)/(math.factorial(n1)*math.factorial(n2))

        # Initialisation du dictionnaire sans les probabilités
        compl_dict1 = {x : {m : 0 for m in range(1, n2+1)} for x in range(1, n1+1)} # Le mettre en attribut pour ne pas le recalculer à chaque fois

        # Implémentation des probabilités dans le dictionnaire
        for x in compl_dict1:
            for m in compl_dict1[x]:
                combs_els_beforex = math.factorial(x-1+n2-m)/(math.factorial(x-1)*math.factorial(n2-m))
                combs_els_afterx = math.factorial(n1-x+m)/(math.factorial(n1-x)*math.factorial(m))
                compl_dict1[x][m] = (combs_els_beforex*combs_els_afterx)/combinaisons
                if compl_dict1[x][m] > 1 :
                    print(f"Dans 'prob_a_before', x={x}, m={m} :")
                    raise ValueError(f"Une probabilité de plus de 100% a été calculée :{compl_dict1[x][m]}")
                
        # Note : La somme des probabilités de chaque sous dict de compl_dict1 est à chaque fois en dessous de 1. Cela est normal et 
        # dû au fait que les cas non-importants où il y a 0 éléments (m=0) après x ne sont pas calculés.
        
        # Fonction qui calcule la probabilité que le deuxième élément soit l'un des m restants :
        def second_in_m(dict2, n2, m):
            prob = 0
            for i in range(n2-m+1, n2+1):
                prob += dict2[i]
            return prob

        # Calcul de la probabilité pour chaque x
        probability_forx_dict = {x:0 for x in compl_dict1}
        for x in compl_dict1:
            for m in compl_dict1[x]:
                sub_prob = second_in_m(dict2, n2, m)
                result = compl_dict1[x][m]*sub_prob
                probability_forx_dict[x] += result

        # Addition pondèrée de toutes ces probabilités
        result_prob = 0
        for x, prob in probability_forx_dict.items():
            result_prob += prob*dict1[x]
        
        return result_prob

    def calculate_probs(self):
        """
        Calcule la probabilité qu'un élément précède un autre dans chaque tuple de 'pairs' à l'aide des informations
        stockés dans 'precedence'. 
        Modifie 'results' de la forme : {(paire de noeuds:probabilité de précédence)}
        """

        if not hasattr(self, "subgraphs_results"):
            raise AttributeError(
                f"'{self}' n'a pas d'attribut 'subraphs_results' alors qu'il devrait pour appeler calculate_probs."
            )

        # Dictionnaires utiles pour le print informatif
        inverteds = {}
        in_same_sg = {}
        in_different_sg = {}

        for pair in self.pairs :    
            # Si la probabilité pour la paire opposée a déjà été calculée :
            inversed_pair = pair[::-1]
            if inversed_pair in self.results and self.results[inversed_pair] is not None:
                # Si l'inverse a été calculé, on calcule la probabilité pour la paire facilement
                self.results[pair] = 1 - self.results[inversed_pair]
                inverteds[pair] = self.results[pair]
            else :
                subgraph0 = self.identify_subgraph(pair[0])
                dic_count0, coords_dict0, perms_ct0 = self.subgraphs_results[subgraph0]
                if pair[1] in self.subgraphs[subgraph0] : # Si les deux élément font partie de la même composante
                    self.results[pair] = dic_count0[pair]/perms_ct0
                    in_same_sg[pair] = self.results[pair]
                else :
                    # Si les deux éléments appartiennent à une composante différente
                    subgraph1 = self.identify_subgraph(pair[1])
                    _, coords_dict1, perms_ct1 = self.subgraphs_results[subgraph1]

                    probs_be_x_dict0 = self.prob_be_x(coords_dict0, perms_ct0) # Les instancier en dehors de la fonction pour ne pas les refaire à chaque fois
                    probs_be_x_dict1 = self.prob_be_x(coords_dict1, perms_ct1)

                    result = self.prob_a_before(probs_be_x_dict0[pair[0]], probs_be_x_dict1[pair[1]])
                    self.results[pair] = result
                    in_different_sg[pair] = result

        return inverteds, in_same_sg, in_different_sg

def calculate_probs_with_subgraphs(digraph:Dict[Any, Set[Any]], examinated_pairs:List[tuple], verification:bool=True):
    """
    Calcule la probabilité que le premier noeud d'une paire précède le deuxième noeud de la paire dans l'ordre topologique correct 
    d'un digraphe fourni, pour toutes les paires de 'pairs'. Pour cela, divise le digraph et sous-graphes faiblement connexes et
    parcourt tous leurs ordres topologiques possibles. Puis concatène les données obtenues pour calculer les probabilités.
    Retourne un dictionnaire de la forme : {(paire de noeuds):probabilité de précédence du premier noeud par rapport au deuxième}
    """
    calculation = ProbsByComponents(digraph, examinated_pairs, verification)

    print("Séparation du digraphe en plusieurs sous-graphes")
    calculation.reconstruct_subgraphs()
    print("Les sous-graphes du digraphe sont :")
    for number, subgraph in calculation.subgraphs.items():
        print(f"Sous-graphe n°{number}: {subgraph}")

    print("\nVérification des sous-graphes à parcourir")
    calculation.prepare_subgraphs()
    print(f"Les sous-graphes à parcourir sont :")
    for number in calculation.subgraphs_to_calculate:
        print(f"Sous-graphe n°{number}: {calculation.subgraphs[number]}")

    print("\n Calcul des ordres topologiques des différents sous-graphes\n")
    # Calcul en multiprocessing de tous les ordres topologiques de chaque sous-graphe
    with multiprocessing.Pool() as pool:
        subgraphs_results = pool.map(calculation.browse_subgraph, calculation.subgraphs_to_calculate)
    calculation.subgraphs_results = {subgraph: (precedence, posrate, orders_ct) for subgraph, precedence, posrate, orders_ct in subgraphs_results}

    print("\nRésultats des calculs des sous-graphes:\n")
    for subgraph in calculation.subgraphs_results :
        print(f"Sous-graphe n°{subgraph} :")
        print(f"Fois où un élément a été devant un autre (Précédence): \n {calculation.subgraphs_results[subgraph][0]}")
        print(f"Fois où un élément est placé à un certain endroit (Fréquence): \n {calculation.subgraphs_results[subgraph][1]}")
        print(f"Nombre d'ordres topologiques : {calculation.subgraphs_results[subgraph][2]} \n")

    print("Calcul des probabilités")
    inverteds, in_same_sg, in_different_sg = calculation.calculate_probs()
    print("Probabilités calculées dans les cas : \n")
    print(f"Éléments dans le même sous-graphe : \n {in_same_sg} \n")
    print(f"Éléments dans un sous-graphe différent : \n {in_different_sg}")
    print(f"Élements dont la probabilité inverse avait déjà été calculée : \n {inverteds} \n")
    print("Fin du calcul de probabilités")

    return calculation.results



#digraph = {"a": {"b"}, "b":{"e"}, "c":{"d", "f"}, "d":set(), "e":set(), "f":set()}
#examinated_pairs = generate_pairs(digraph)


# EXEMPLE D'UTILISATION
# if __name__ == '__main__':
#     results = calculate_probs_with_subgraphs(digraph, examinated_pairs)
#     print("----------------RÉSULTATS-------------")
#     print("(arrondis à trois chiffres après la virgule)")
#     for tupl in results :
#         print(f"Prob : {tupl} = {round(results[tupl], 3)}")