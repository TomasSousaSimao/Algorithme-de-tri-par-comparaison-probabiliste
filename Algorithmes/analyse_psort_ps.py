from multiprocessing import cpu_count, Process, Queue
import matplotlib.pyplot as plt
import math
import os
import time
import json
from Algorithmes.algo_analyse import MonteCarlo_sort
from CalculProbs.graph_generation import generate_dag

# Ce script est utilisé pour exminer la complexité asymptotique de plusieurs variantes probabilistes
# de l'algorithme de tri par comparaison probabiliste.

def load(path, section=None):
    """Fonction générale pour la lecture des fichiers json"""
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if section :
                    return data.get(section)
                else : return data
        except json.JSONDecodeError:
            raise Exception(f"Erreur : JSON invalide dans {path}")
    else: raise Exception(f"Le chemin {path} n'existe pas. Lecture impossible")

def dump(path, new_data, section=None, allow_creation:bool=False):
    """Fonction générale pour l'encodage des fichiers json"""
    try :
        data = load(path)
    except : data = {}
    if section :
        data[section] = new_data
    else : data = new_data
    if os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    elif not allow_creation : raise Exception(f"Le chemin {path} n'existe pas. Encodage impossible")
    else : 
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

def worker(worker_n_values, real_order, iterations, dag_iterations, queue, priority_prob=0.5):
    for n in worker_n_values:
        comparisons = []
        ct = 0
        while ct < iterations:
            ct += 1
            digraph = generate_dag(real_order, n, info=False)
            comp_nb = MonteCarlo_sort(real_order, digraph, dag_iterations, priority_prob=priority_prob, info=False)
            comparisons.append(comp_nb)
        avg = sum(comparisons) / iterations
        min_c = min(comparisons)
        max_c = max(comparisons)

        # Envoi des résultats à la queue
        queue.put((n, avg, min_c, max_c))

if __name__ == "__main__":

    priority_probs = [0.5, 0.2, 0.0, 0.1, 0.3, 0.4]

    for prob in priority_probs :

        #time_start = time.time()
        prob_str = str(prob).strip(".")
        results_path = f"Algorithmes/results/results_p{prob_str}.json"

        # Paramètres
        n_min = 2
        n_max = 100
        n_step = 1
        iterations = 100 # Nombre de graphes générés pour chaque n
        dag_iterations = 1000 # Nombre d'itérations de Monte Carlo pour chaque tri
        priority_prob = prob 

        real_order = [i for i in range(1, n_max+1)]
        n_values = list(range(n_min, n_max+1, n_step))

        if os.path.exists(results_path): # Si le fichier existe déjà, on demande si on continue ou si on écrase
            with open(results_path, "r", encoding="utf-8") as f:
                try :
                    results = json.load(f)
                    if any(v != 0  for n in n_values for v in results.get(str(n), {}).values()):
                        print(f"Le fichier results_p{prob_str}.json contient déjà des résultats")
                        answer = input("Continuer à partir du dernier n (continue) ou écraser (reset) ? : ").strip().lower()
                        while answer not in {"continue", "reset"}:
                            answer = input("Réponse invalide. Tapez 'continue' ou 'reset' : ").strip().lower()
                        if answer == "continue":
                            last_n = max(
                                int(n)
                                for n in results.keys()
                                if int(n) in n_values and any(v != 0 for v in results.get(n).values())
                            )
                            if last_n == n_max:
                                print("Tous les résultats sont déjà présents. Fin du programme.")
                                exit()
                            n_values = [n for n in n_values if n > last_n]
                            print(f"Reprise à partir de n={last_n+1}")
                        elif answer == "reset": 
                            print("Réinitialisation des résultats")
                            with open(results_path, "w") as f:
                                json.dump({}, f)
                    else : 
                        with open(results_path, "w") as f:
                            json.dump({}, f)
                except json.JSONDecodeError:
                    print("Le fichier results.json est vide ou corrompu. Réinitialisation des résultats")
        
        for n in n_values :
            dump(results_path, {"average": 0, "min": 0, "max": 0}, str(n), allow_creation=True)
        
        nb_workers = cpu_count()
        queue = Queue()

        # Répartition des tâches entre les workers
        n_to_worker = [range(i, len(n_values), nb_workers) for i in range(nb_workers)] # liste de répartition
        
        processes = []
        for i in range(nb_workers):
            worker_n_values = [n_values[j] for j in n_to_worker[i]] # traduction des indices en valeurs de n
            p = Process(target=worker, args=(worker_n_values, real_order, iterations, dag_iterations, queue, priority_prob))
            p.start()
            processes.append(p)
        
        # Lecture des résultats depuis la queue
        finished = 0
        while finished < nb_workers:
            try:
                n, avg, min_c, max_c = queue.get(timeout=1)
                print(f"n={n}: {avg}, {min_c}, {max_c}")
                dump(results_path, {"average": avg, "min": min_c, "max": max_c}, section=str(n))
            except:
                # Si le worker est terminé, on incrémente finished
                finished = sum([not p.is_alive() for p in processes])
        
        # Attente de la fin de tous les processus
        for p in processes:
            p.join()
        results = load(results_path)

        # Préparation des données pour le tracé
        x_values = list(range(n_min, n_max+1, n_step))

        # Trie les n avant de remplir les listes
        sorted_n = sorted(int(n) for n in results.keys())
        avg_comparisons = []
        smallest_comparisons = []
        largest_comparisons = []
        for n in sorted_n:
            n_str = str(n)
            avg_comparisons.append(results[n_str]["average"])
            smallest_comparisons.append(results[n_str]["min"])
            largest_comparisons.append(results[n_str]["max"])

        linearithmic = [math.ceil(n * math.log2(n)) for n in x_values]
        last_val = max(linearithmic[-1], largest_comparisons[-1])
        quadratic = [n**2 for n in x_values]
        linear = [n for n in x_values]

        # Affichage du temps d'exécution
        # time_end = time.time()
        # elapsed = time_end - time_start
        # hours = int(elapsed // 3600)
        # minutes = int((elapsed % 3600) // 60)
        # seconds = elapsed % 60
        #print(f"Temps d'exécution total : {hours}h {minutes}m {seconds:.2f}s")

        # Tracé des résultats
        plt.figure(figsize=(10,6))
        plt.plot(x_values, avg_comparisons, marker='o', label='Moyen')
        plt.plot(x_values, smallest_comparisons, marker='o', color='green', label='Min')
        plt.plot(x_values, largest_comparisons, marker='o', color='red', label='Max')
        plt.plot(x_values, linearithmic, linestyle='--', color='black', label='n log(n)')
        plt.plot(x_values, linear, linestyle='--', color='orange', label='n')
        plt.plot(x_values, quadratic, linestyle='--', color='purple', label='n²')
        plt.xlabel('Nombre d\'éléments (n)')
        plt.ylabel('Nombre de comparaisons')
        plt.title('Nombre de comparaisons en fonction de n')
        plt.grid(True)
        plt.legend()
        plt.xticks(x_values)  # Affiche tous les entiers de n_values sur l'axe x
        plt.ylim(0, last_val + 10)  # Ajuste la limite supérieure de l'axe y
        img_name = f"p{prob}-n{n_max}"
        plt.savefig(f"Résultats/{img_name}.png", dpi=300, bbox_inches='tight')
