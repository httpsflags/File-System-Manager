import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import core
import workers

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File System Manager")
        self.geometry("1000x650")
        self.configure(bg="#2b2b2b")
        
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#2b2b2b")
        style.configure("TLabel", background="#2b2b2b", foreground="#ffffff")
        style.configure("TButton", padding=6)
        style.configure("Treeview", background="#3c3f41", foreground="#ffffff", fieldbackground="#3c3f41")
        style.configure("Treeview.Heading", background="#45494a", foreground="#ffffff")
        
        self.selected_duplicates = {}
        
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.dup_frame = ttk.Frame(self.notebook)
        self.storage_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dup_frame, text="  Duplicate Finder  ")
        self.notebook.add(self.storage_frame, text="  Storage Analyzer  ")
        
        self.setup_dup_tab()
        self.setup_storage_tab()
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill='x', padx=10, pady=(0, 5))
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status_var).pack(padx=10, pady=(0, 10))

    def setup_dup_tab(self):
        btn_frame = ttk.Frame(self.dup_frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="Browse", command=self.select_dir_dup).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Scan", command=self.start_dup_scan).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_selected).pack(side='left', padx=5)
        self.dup_path_var = tk.StringVar()
        ttk.Entry(btn_frame, textvariable=self.dup_path_var, width=70).pack(side='left', padx=5, fill='x', expand=True)
        
        tree_frame = ttk.Frame(self.dup_frame)
        tree_frame.pack(expand=True, fill='both')
        self.dup_tree = ttk.Treeview(tree_frame, columns=('Path', 'Size'), show='headings', selectmode='extended')
        self.dup_tree.heading('Path', text='File Path')
        self.dup_tree.heading('Size', text='Size (MB)')
        self.dup_tree.column('Path', width=800)
        self.dup_tree.column('Size', width=120, anchor='e')
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.dup_tree.yview)
        self.dup_tree.configure(yscrollcommand=vsb.set)
        self.dup_tree.pack(side='left', expand=True, fill='both')
        vsb.pack(side='right', fill='y')
        self.dup_tree.bind('<<TreeviewSelect>>', self.on_dup_select)

    def setup_storage_tab(self):
        btn_frame = ttk.Frame(self.storage_frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="Browse", command=self.select_dir_storage).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Analyze", command=self.start_storage_scan).pack(side='left', padx=5)
        self.storage_path_var = tk.StringVar()
        ttk.Entry(btn_frame, textvariable=self.storage_path_var, width=70).pack(side='left', padx=5, fill='x', expand=True)
        
        tree_frame = ttk.Frame(self.storage_frame)
        tree_frame.pack(expand=True, fill='both')
        cols = ('Directory', 'Size (MB)')
        self.storage_tree = ttk.Treeview(tree_frame, columns=cols, show='headings')
        self.storage_tree.heading('Directory', text='Directory Path')
        self.storage_tree.heading('Size (MB)', text='Size (MB)')
        self.storage_tree.column('Directory', width=800)
        self.storage_tree.column('Size (MB)', width=120, anchor='e')
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.storage_tree.yview)
        self.storage_tree.configure(yscrollcommand=vsb.set)
        self.storage_tree.pack(side='left', expand=True, fill='both')
        vsb.pack(side='right', fill='y')

    def select_dir_dup(self):
        p = filedialog.askdirectory()
        if p:
            self.dup_path_var.set(p)

    def select_dir_storage(self):
        p = filedialog.askdirectory()
        if p:
            self.storage_path_var.set(p)

    def gui_update(self, update_type, *args):
        if update_type == "dup_progress":
            current, total = args
            if total > 0:
                self.progress_var.set((current / total) * 100)
                self.status_var.set(f"Scanning duplicates: {current}/{total}")
        elif update_type == "dup_done":
            self.progress_var.set(100)
            self.finish_dup_scan(args[0])
        elif update_type == "storage_progress":
            current, total = args
            if total > 0:
                self.progress_var.set((current / total) * 100)
                self.status_var.set(f"Analyzing storage: {current}/{total}")
        elif update_type == "storage_done":
            self.progress_var.set(100)
            self.finish_storage_scan(args[0])

    def start_dup_scan(self):
        path = self.dup_path_var.get()
        if not os.path.isdir(path):
            return
        self.dup_tree.delete(*self.dup_tree.get_children())
        self.selected_duplicates = {}
        self.status_var.set("Initializing scan...")
        worker = workers.DuplicateWorker(target_func=core.scan_duplicates, args=(path,), gui_update_func=self.gui_update)
        worker.start()

    def finish_dup_scan(self, duplicates):
        self.status_var.set(f"Found {len(duplicates)} duplicate sets.")
        self.progress_var.set(0)
        for h, paths in duplicates.items():
            self.dup_tree.insert('', 'end', values=(f"Duplicate Set: {h[:16]}...", ""), tags=('header',))
            for p in paths:
                size = os.path.getsize(p) / (1024*1024)
                self.dup_tree.insert('', 'end', values=(p, f"{size:.2f}"), tags=('file', h))
            self.dup_tree.insert('', 'end', values=("", ""))

    def on_dup_select(self, event):
        sel = self.dup_tree.selection()
        for item in sel:
            tags = self.dup_tree.item(item, 'tags')
            if tags and 'file' in tags:
                hash_id = tags[1]
                path = self.dup_tree.item(item, 'values')[0]
                if hash_id not in self.selected_duplicates:
                    self.selected_duplicates[hash_id] = []
                if path not in self.selected_duplicates[hash_id]:
                    self.selected_duplicates[hash_id].append(path)

    def delete_selected(self):
        if not self.selected_duplicates:
            return
        if not messagebox.askyesno("Confirm Delete", "Permanently delete selected duplicate files?"):
            return
        count = 0
        for hash_id, paths in self.selected_duplicates.items():
            for p in paths:
                try:
                    os.remove(p)
                    count += 1
                except Exception:
                    pass
        messagebox.showinfo("Complete", f"Deleted {count} files.")
        self.selected_duplicates = {}

    def start_storage_scan(self):
        path = self.storage_path_var.get()
        if not os.path.isdir(path):
            return
        self.storage_tree.delete(*self.storage_tree.get_children())
        self.status_var.set("Initializing analysis...")
        worker = workers.StorageWorker(target_func=core.scan_storage, args=(path,), gui_update_func=self.gui_update)
        worker.start()

    def finish_storage_scan(self, sizes):
        self.status_var.set(f"Analysis complete. Processed {len(sizes)} directories.")
        self.progress_var.set(0)
        sorted_sizes = sorted(sizes.items(), key=lambda x: x[1], reverse=True)
        for path, size in sorted_sizes[:100]:
            size_mb = size / (1024*1024)
            self.storage_tree.insert('', 'end', values=(path, f"{size_mb:.2f}"))
