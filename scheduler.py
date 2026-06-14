import json
from collections import defaultdict, deque
import networkx as nx
import matplotlib.pyplot as plt


class CourseScheduler:

    def __init__(self, data):
        self.courses = {c["id"]: c for c in data["courses"]}
        self.prerequisites = data["prerequisites"]
        self.conflicts = data["conflicts"]
        self.max_per_semester = data["maxCoursesPerSemester"]

        self.graph = defaultdict(list)
        self.conflict_graph = defaultdict(set)

        self.build_prereq_graph()
        self.build_conflict_graph()

    # -----------------------------
    # ساخت گراف پیش نیاز
    # -----------------------------
    def build_prereq_graph(self):
        for pre, course in self.prerequisites:
            self.graph[pre].append(course)

    # -----------------------------
    # ساخت گراف تعارض امتحان
    # -----------------------------
    def build_conflict_graph(self):
        for a, b in self.conflicts:
            self.conflict_graph[a].add(b)
            self.conflict_graph[b].add(a)

    # -----------------------------
    # تشخیص چرخه با DFS
    # -----------------------------
    def detect_cycle(self):

        visited = {c: 0 for c in self.courses}

        def dfs(v):
            if visited[v] == 1:
                return True
            if visited[v] == 2:
                return False

            visited[v] = 1

            for n in self.graph[v]:
                if dfs(n):
                    return True

            visited[v] = 2
            return False

        for c in self.courses:
            if dfs(c):
                return True

        return False

    # -----------------------------
    # مرتب سازی توپولوژیک
    # -----------------------------
    def topological_sort(self):

        indegree = {c: 0 for c in self.courses}

        for u in self.graph:
            for v in self.graph[u]:
                indegree[v] += 1

        queue = deque()

        for c in indegree:
            if indegree[c] == 0:
                queue.append(c)

        order = []

        while queue:
            node = queue.popleft()
            order.append(node)

            for n in self.graph[node]:
                indegree[n] -= 1
                if indegree[n] == 0:
                    queue.append(n)

        return order

    # -----------------------------
    # برنامه ریزی ترم ها
    # -----------------------------
    def plan_semesters(self, order):

        semesters = []
        current = []

        for course in order:

            current.append(course)

            if len(current) == self.max_per_semester:
                semesters.append(current)
                current = []

        if current:
            semesters.append(current)

        return semesters

    # -----------------------------
    # رنگ آمیزی گراف تعارض
    # -----------------------------
    def color_exam_graph(self):

        colors = {}
        timeslot = 0

        for course in self.courses:

            used = set()

            for neighbor in self.conflict_graph[course]:
                if neighbor in colors:
                    used.add(colors[neighbor])

            color = 0
            while color in used:
                color += 1

            colors[course] = color

        return colors

    # -----------------------------
    # نمایش گراف پیش نیاز
    # -----------------------------
    def visualize_prerequisites(self):

        G = nx.DiGraph()

        for c in self.courses:
            G.add_node(c)

        for a, b in self.prerequisites:
            G.add_edge(a, b)

        pos = nx.spring_layout(G)

        nx.draw(
            G,
            pos,
            with_labels=True,
            node_color="lightblue",
            node_size=2000,
            font_size=8,
            arrows=True
        )

        plt.title("Course Prerequisite Graph")
        plt.show()

    # -----------------------------
    # نمایش گراف تعارض امتحان
    # -----------------------------
    def visualize_conflicts(self):

        G = nx.Graph()

        for c in self.courses:
            G.add_node(c)

        for a, b in self.conflicts:
            G.add_edge(a, b)

        pos = nx.spring_layout(G)

        nx.draw(
            G,
            pos,
            with_labels=True,
            node_color="salmon",
            node_size=2000,
            font_size=8
        )

        plt.title("Exam Conflict Graph")
        plt.show()


# -------------------------------------
# اجرای برنامه
# -------------------------------------

def main():

    with open("courses.json") as f:
        data = json.load(f)

    scheduler = CourseScheduler(data)

    print("Checking for cycles...")

    if scheduler.detect_cycle():
        print("Cycle detected in prerequisites!")
        return

    order = scheduler.topological_sort()

    print("\nTopological Course Order:")
    print(order)

    semesters = scheduler.plan_semesters(order)

    print("\nSemester Plan:")
    for i, sem in enumerate(semesters):
        print("Semester", i + 1, ":", sem)

    colors = scheduler.color_exam_graph()

    print("\nExam Timeslots:")
    for course, slot in colors.items():
        print(course, "-> slot", slot)

    print("\nShowing Graphs...")
    scheduler.visualize_prerequisites()
    scheduler.visualize_conflicts()


if __name__ == "__main__":
    main()
