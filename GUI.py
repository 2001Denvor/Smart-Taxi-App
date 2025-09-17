import tkinter as tk
from tkinter import ttk, messagebox
from pyswip import Prolog

prolog = Prolog()
prolog.consult("taxi_routes.pl") # Read prolog file and Use it as a backend

# Get all cities from prolog file for frontend
cities_set = set()
for e in prolog.query("edge(A,B,_)"):
    cities_set.add(e["A"])
    cities_set.add(e["B"])
cities = sorted([str(c).replace("_", " ").title() for c in cities_set])


# Create GUI

root = tk.Tk()
root.title("Ride Easy Taxi")
root.geometry("1500x750")
root.resizable(False, False)
root.configure(bg="black")

# Create style for elements
style = ttk.Style()
style.theme_use("clam")

# combobox style
style.configure("TCombobox",
                fieldbackground= "gray20",
                background= "gray20",
                foreground= "white",
                font=("Arial", 12))

style.map("TCombobox",
          fieldbackground=[("readonly", "gray20")],
          foreground=[("readonly", "white")])

# button style
style.configure("TButton",
                background= "gray25",
                foreground= "yellow",
                padding= (20, 10),
                borderwidth = 0,
                relief= "flat")

style.map("TButton",
          background= [("active", "gray40")])

# image and top frame style
titleLabel = tk.Label(root, text="Ride Easy Taxi", font=("Arial", 28, "bold"), bg="black", fg="white")
titleLabel.pack(pady=10)
topFrame = tk.Frame(root, bg="black")
topFrame.pack(fill="both", expand=True, padx=20, pady=20)

imgFrame = tk.Frame(topFrame, bg="black", width=350)
imgFrame.pack(side="left", fill="y")
imgFrame.pack_propagate(False)
try:
    taxi_img = tk.PhotoImage(file="taxi.png")
    img_label = tk.Label(imgFrame, image=taxi_img, bg="black")
    img_label.pack(fill="both", expand=True, padx=(0,30))
except Exception:
    img_label = tk.Label(imgFrame, "[Taxi Image]", fg="yellow", bg="black", font=("Arial", 16))
    img_label.pack(fill="both", expand=True)

# Right side frame
controlFrame = tk.Frame(topFrame, bg="black")
controlFrame.pack(side= "left", fill="both", expand=True)

# labels
tk.Label(controlFrame, text="Start City: ", font=("Arial", 12, "bold"), bg="black", fg="white").grid(row=0, column=0, padx=5, pady=5, sticky="w")
tk.Label(controlFrame, text="Destination City: ", font=("Arial", 12, "bold"), bg="black", fg="white").grid(row=1, column=0, padx=5, pady=5, sticky="w")
tk.Label(controlFrame, text="Algorithm: ", bg="black", font=("Arial", 12, "bold"), fg="white").grid(row=2, column=0, padx=5, pady=5, sticky="w")
tk.Label(controlFrame, text="Block Road (City1 - City2): ", font=("Arial", 12, "bold"), bg="black", fg="white").grid(row=3, column=0, padx=5, pady=5, sticky="w")

# variables
startVar = tk.StringVar()
goalVar = tk.StringVar()
algoVar = tk.StringVar(value="BFS")
block1Var = tk.StringVar()
block2Var = tk.StringVar()


# dropdown menus
startMenu = ttk.Combobox(controlFrame, textvariable=startVar, values=cities, state="readonly", width=200)
startMenu.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
goalMenu = ttk.Combobox(controlFrame, textvariable=goalVar, values=cities, state="readonly", width=200)
goalMenu.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
algoMenu = ttk.Combobox(controlFrame, textvariable=algoVar, values=["BFS", "DFS", "A*"], state="readonly", width=200)
algoMenu.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
block1Menu = ttk.Combobox(controlFrame, textvariable=block1Var, values=cities, state="readonly", width=80)
block1Menu.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
block2Menu = ttk.Combobox(controlFrame, textvariable=block2Var, values=cities, state="readonly", width=80)
block2Menu.grid(row=3, column=2, padx=5, pady=5, sticky="ew")

# Blocked road section
blockedLabel = tk.Label(controlFrame, text="Blocked Roads: ", font=("Arial", 12, "bold"), bg="black", fg="white")
blockedLabel.grid(row=4, column=0, columnspan=3, padx=5, pady=(10,0), sticky="nw")
blockedText = tk.Text(controlFrame, height=5, width=70,  font=("Arial", 12, "bold"), bg="black", fg="yellow", wrap="none")
blockedText.grid(row=5, column=0, columnspan=3, padx=5, pady=(10), sticky="ew")
blockedText.configure(state = 'disabled')
# Create GUI functions

def show_result(path, cost=None):
    result_text.delete("1.0", tk.END)
    path_display = [p.replace("_", " ").title() for p in path]
    result_text.insert(tk.END, f"Path: {' -> '.join(path_display)}\n")
    if cost is not None:
        result_text.insert(tk.END, f"Distance: {cost}km\n")
        avgSpeed = 50
        time = round(cost/ avgSpeed, 2)
        result_text.insert(tk.END, f"Estimated Time: {time} hours\n")

def find_path():
    start = startVar.get().lower().replace(" ", "_")
    goal = goalVar.get().lower().replace(" ", "_")
    alg = algoVar.get()
    try:
        if alg == "BFS":
            query = f"shortest_bfs_path({start},{goal}, Path, Cost)"
        elif alg == "DFS":
            query = f"shortest_dfs_path({start},{goal}, Path, Cost)"
        else:
            query = f"astar({start},{goal},Path, Cost)"
        result = next(prolog.query(query))
        path = result["Path"]
        cost = result.get("Cost", None)
        show_result(path, cost)
    except StopIteration:
        messagebox.showerror("Error", "No path found!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def blocked_display():
    blocked_facts = list(prolog.query("blocked(A,B)"))
    pairs = []
    for b in blocked_facts:
        a = str(b['A']).replace('_', ' ').title()
        bb = str(b['B']).replace('_', ' ').title()
        pair = f"{a} - {bb}"
        pairs.append(pair)

    blockedText.configure(state='normal')
    blockedText.delete('1.0', tk.END)
    if pairs:
        for p in sorted(set(pairs)):
            blockedText.insert(tk.END, p + "\n")
    else:
        blockedText.insert(tk.END, "No blocked roads. \n")
    blockedText.configure(state='disabled')


def block_road_gui():
    try:
        city1 = block1Var.get().lower().replace(" ", "_")
        city2 = block2Var.get().lower().replace(" ", "_")
        if city1 == "" or city2 == "":
            messagebox.showerror("Error", "Select both cities to block the road")
            return
        list(prolog.query(f"block_road({city1},{city2})"))
        messagebox.showinfo("Blocked", f"Road between {city1.replace('_',' ').title()} and {city2.replace('_', ' ').title()} blocked!")
        block1Var.set("")
        block2Var.set("")
        blocked_display()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def clear_blocks_gui():
    list(prolog.query("clear_blocked_roads"))
    blocked_display()
    result_text.delete("1.0", tk.END)
    block1Var.set("")
    block2Var.set("")
    messagebox.showinfo("Cleared", "All blocked roads cleared!")

# create buttons
btnFrame = tk.Frame(controlFrame,  bg="black")
btnFrame.grid(row=7,column=0, columnspan=3, pady=10)

ttk.Button(btnFrame, text="Find Path", command=find_path).pack(side="left", padx=10)
ttk.Button(btnFrame, text="Block Path", command=block_road_gui).pack(side="left", padx=10)
ttk.Button(btnFrame, text="Clear Path", command=clear_blocks_gui).pack(side="left", padx=10)

# output frame
result_text = tk.Text(controlFrame, height=8, width=70, font=("Arial", 12, "bold"), bg="gray15", fg="white", wrap="word")
result_text.grid(row=8, column=0, columnspan=3, padx=10, pady=(20,0), sticky="nsew")

controlFrame.grid_rowconfigure(8,weight=1)
controlFrame.columnconfigure(1, weight=1)

root.mainloop()
