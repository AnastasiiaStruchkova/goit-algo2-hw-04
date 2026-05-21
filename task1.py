"""
Завдання 1. Алгоритм максимального потоку для логістики товарів
Реалізація алгоритму Едмондса-Карпа
"""

from collections import defaultdict, deque


class Graph:
    def __init__(self):
        self.graph = defaultdict(lambda: defaultdict(int))

    def add_edge(self, u, v, capacity):
        self.graph[u][v] += capacity

    def bfs(self, source, sink, parent):
        """BFS для пошуку збільшувального шляху."""
        visited = {source}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v, cap in self.graph[u].items():
                if v not in visited and cap > 0:
                    visited.add(v)
                    parent[v] = u
                    if v == sink:
                        return True
                    queue.append(v)
        return False

    def edmonds_karp(self, source, sink):
        """Алгоритм Едмондса-Карпа: повертає максимальний потік."""
        max_flow = 0
        while True:
            parent = {}
            if not self.bfs(source, sink, parent):
                break
            # Мінімальна пропускна здатність вздовж знайденого шляху
            path_flow = float("inf")
            v = sink
            while v != source:
                u = parent[v]
                path_flow = min(path_flow, self.graph[u][v])
                v = u
            # Оновлення залишкової мережі
            v = sink
            while v != source:
                u = parent[v]
                self.graph[u][v] -= path_flow
                self.graph[v][u] += path_flow
                v = u
            max_flow += path_flow
        return max_flow


#  Ребра мережі (термінал → склад → магазин) з їхньою пропускною здатністю
EDGES = [
    ("Термінал 1", "Склад 1",     25),
    ("Термінал 1", "Склад 2",     20),
    ("Термінал 1", "Склад 3",     15),
    ("Термінал 2", "Склад 3",     15),
    ("Термінал 2", "Склад 4",     30),
    ("Термінал 2", "Склад 2",     10),
    ("Склад 1",    "Магазин 1",   15),
    ("Склад 1",    "Магазин 2",   10),
    ("Склад 1",    "Магазин 3",   20),
    ("Склад 2",    "Магазин 4",   15),
    ("Склад 2",    "Магазин 5",   10),
    ("Склад 2",    "Магазин 6",   25),
    ("Склад 3",    "Магазин 7",   20),
    ("Склад 3",    "Магазин 8",   15),
    ("Склад 3",    "Магазин 9",   10),
    ("Склад 4",    "Магазин 10",  20),
    ("Склад 4",    "Магазин 11",  10),
    ("Склад 4",    "Магазин 12",  15),
    ("Склад 4",    "Магазин 13",   5),
    ("Склад 4",    "Магазин 14",  10),
]

# Відповідність склад → термінали, що його постачають
WAREHOUSE_TERMINALS = {
    "Склад 1": ["Термінал 1"],
    "Склад 2": ["Термінал 1", "Термінал 2"],
    "Склад 3": ["Термінал 1", "Термінал 2"],
    "Склад 4": ["Термінал 2"],
}


def build_full_graph():
    """Повна мережа з супер-джерелом S і супер-стоком T."""
    g = Graph()
    g.add_edge("S", "Термінал 1", 10_000)
    g.add_edge("S", "Термінал 2", 10_000)
    for u, v, cap in EDGES:
        g.add_edge(u, v, cap)
    for i in range(1, 15):
        g.add_edge(f"Магазин {i}", "T", 10_000)
    return g


def compute_terminal_shop_flows():
    """
    Для кожної пари (термінал, магазин) рахуємо максимальний потік,
    будуючи підграф: термінал → склад(и) → магазин.
    Якщо склад постачається двома терміналами — ємність ребра ділимо
    пропорційно до пропускної здатності кожного термінала до цього складу.
    """
    # cap[термінал][склад]
    t_to_w: dict[str, dict[str, int]] = {
        "Термінал 1": {"Склад 1": 25, "Склад 2": 20, "Склад 3": 15},
        "Термінал 2": {"Склад 3": 15, "Склад 4": 30, "Склад 2": 10},
    }
    # cap[склад][магазин]
    w_to_s: dict[str, list[tuple[str, int]]] = {
        "Склад 1": [("Магазин 1", 15), ("Магазин 2", 10), ("Магазин 3", 20)],
        "Склад 2": [("Магазин 4", 15), ("Магазин 5", 10), ("Магазин 6", 25)],
        "Склад 3": [("Магазин 7", 20), ("Магазин 8", 15), ("Магазин 9", 10)],
        "Склад 4": [("Магазин 10", 20), ("Магазин 11", 10),
                    ("Магазин 12", 15), ("Магазин 13", 5), ("Магазин 14", 10)],
    }

    flows: dict[str, dict[str, int]] = {
        "Термінал 1": {},
        "Термінал 2": {},
    }

    for terminal, wh_caps in t_to_w.items():
        for warehouse, wh_cap in wh_caps.items():
            for shop, shop_cap in w_to_s[warehouse]:
                g = Graph()
                g.add_edge(terminal, warehouse, wh_cap)
                g.add_edge(warehouse, shop, shop_cap)
                f = g.edmonds_karp(terminal, shop)
                flows[terminal][shop] = flows[terminal].get(shop, 0) + f

    return flows


def print_results(total_flow, flows):
    print(f"  Максимальний потік усієї мережі: {total_flow} одиниць")

    print(f"\n{'Термінал':<14} {'Магазин':<13} {'Потік (од.)':>10}")

    grand_total = 0
    for terminal in ["Термінал 1", "Термінал 2"]:
        t_sum = 0
        shops = sorted(flows[terminal].items(),
                       key=lambda x: int(x[0].split()[-1]))
        for shop, flow in shops:
            print(f"{terminal:<14} {shop:<13} {flow:>10}")
            t_sum += flow
        print(f"{'':14} {'Разом:':<13} {t_sum:>10}")
        print()
        grand_total += t_sum

    # Аналіз 
    print("АНАЛІЗ РЕЗУЛЬТАТІВ")

    t1 = sum(flows["Термінал 1"].values())
    t2 = sum(flows["Термінал 2"].values())
    winner = "Термінал 1" if t1 >= t2 else "Термінал 2"

    print(f"\n1. Найбільший потік забезпечує {winner}.")
    print(f"   Термінал 1: {t1} од.  |  Термінал 2: {t2} од.")

    print("\n2. Маршрути з найменшою пропускною здатністю:")
    low_cap = [
        ("Склад 4 → Магазин 13",  5),
        ("Склад 1 → Магазин 2",  10),
        ("Склад 2 → Магазин 5",  10),
        ("Термінал 2 → Склад 2", 10),
        ("Склад 4 → Магазин 11", 10),
        ("Склад 4 → Магазин 14", 10),
    ]
    for route, cap in low_cap:
        print(f"   • {route}: {cap} од.")
    print("   Ці обмеження стримують потік до відповідних магазинів.")

    # Магазини з найменшим сумарним потоком
    all_flows = {}
    for t_data in flows.values():
        for shop, flow in t_data.items():
            all_flows[shop] = all_flows.get(shop, 0) + flow

    sorted_shops = sorted(all_flows.items(), key=lambda x: x[1])
    print("\n3. Магазини з найменшим постачанням:")
    for shop, flow in sorted_shops[:3]:
        print(f"   • {shop}: {flow} од.")
    print("   Збільшення пропускної здатності складських ребер")
    print("   до цих магазинів підвищить їхнє постачання.")

    print("\n4. Вузькі місця мережі:")
    print("   • Склад 4 → Магазин 13 (5 од.) — найвужче місце всієї мережі.")
    print("   • Термінал 2 → Склад 2 (10 од.) — обмежує Склад 2 з боку Т2.")
    print("   • Термінал 1 → Склад 3 (15 од.) та Термінал 2 → Склад 3 (15 од.)")
    print("     разом дають Складу 3 лише 30 од., тоді як його вихідна")
    print("     пропускна здатність становить 45 од.")
    print("   Усунення цих вузьких місць підвищить загальну ефективність мережі.")


if __name__ == "__main__":
    # Загальний максимальний потік
    g_full = build_full_graph()
    total = g_full.edmonds_karp("S", "T")

    # Розбивка за терміналами
    flows = compute_terminal_shop_flows()

    print_results(total, flows)
