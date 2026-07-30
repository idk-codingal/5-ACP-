import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os

class StationeryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stationery Order Management App")
        self.root.geometry("900x650")
        self.root.resizable(False, False)

        # Currency state (True = USD, False = INR)
        self.use_usd = True
        self.exchange_rate = 83.0  # 1 USD ≈ 83 INR

        # Stationery items: (name, price_usd)
        self.items = [
            ("Notebook (A4)", 2.50),
            ("Ballpoint Pens (pack of 10)", 3.20),
            ("Pencils (HB, pack of 12)", 1.80),
            ("Eraser (soft)", 0.75),
            ("Ruler (30 cm)", 1.20),
            ("Highlighter (set of 4)", 4.50),
            ("Sticky Notes (pack)", 2.00),
            ("Folder (A4, plastic)", 1.50),
            ("Calculator (basic)", 8.90),
            ("Geometry Set", 5.60),
        ]

        self.quantity_vars = []
        self.row_frames = []

        self.setup_ui()

    def setup_ui(self):
        # Canvas with background image (fallback to solid color if image missing)
        self.canvas = tk.Canvas(self.root, width=900, height=650, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Try to load a background image; otherwise use a soft color
        try:
            # Place any image named "stationery_bg.jpg" next to the script
            bg_img = Image.open("stationery_bg.jpg").resize((900, 650), Image.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(bg_img)
            self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        except Exception:
            self.canvas.configure(bg="#e8f0fe")

        # Main content frame (semi-transparent look via bg)
        main_frame = ttk.Frame(self.canvas, padding=20)
        self.canvas.create_window(450, 325, window=main_frame, width=860, height=600)

        # Style configuration for themed ttk widgets
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", font=("Segoe UI", 11))
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"), foreground="#1e3a8a")
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TRadiobutton", font=("Segoe UI", 10))
        style.configure("TEntry", font=("Segoe UI", 10))

        # Header
        ttk.Label(main_frame, text="Stationery Order Management", style="Header.TLabel").pack(pady=(0, 10))

        # Currency switch
        currency_frame = ttk.Frame(main_frame)
        currency_frame.pack(fill="x", pady=5)
        ttk.Label(currency_frame, text="Currency:").pack(side="left", padx=(0, 10))
        self.currency_var = tk.StringVar(value="USD")
        ttk.Radiobutton(currency_frame, text="USD ($)", variable=self.currency_var,
                        value="USD", command=self.switch_currency).pack(side="left", padx=5)
        ttk.Radiobutton(currency_frame, text="INR (₹)", variable=self.currency_var,
                        value="INR", command=self.switch_currency).pack(side="left", padx=5)

        # Scrollable items area
        items_container = ttk.Frame(main_frame)
        items_container.pack(fill="both", expand=True, pady=10)

        canvas_items = tk.Canvas(items_container, height=320, highlightthickness=0)
        scrollbar = ttk.Scrollbar(items_container, orient="vertical", command=canvas_items.yview)
        self.items_frame = ttk.Frame(canvas_items)

        self.items_frame.bind("<Configure>", lambda e: canvas_items.configure(scrollregion=canvas_items.bbox("all")))
        canvas_items.create_window((0, 0), window=self.items_frame, anchor="nw")
        canvas_items.configure(yscrollcommand=scrollbar.set)

        canvas_items.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Header row
        header = ttk.Frame(self.items_frame)
        header.pack(fill="x", pady=(0, 5))
        ttk.Label(header, text="#", width=4).pack(side="left")
        ttk.Label(header, text="Item", width=35).pack(side="left", padx=5)
        ttk.Label(header, text="Price", width=12).pack(side="left", padx=5)
        ttk.Label(header, text="Quantity", width=10).pack(side="left", padx=5)

        # Generate stationery rows using enumerate()
        for index, (name, price_usd) in enumerate(self.items, start=1):
            self.create_item_row(index, name, price_usd)

        # Total and buttons
        bottom = ttk.Frame(main_frame)
        bottom.pack(fill="x", pady=15)

        self.total_label = ttk.Label(bottom, text="Total: $0.00", font=("Segoe UI", 13, "bold"))
        self.total_label.pack(side="left")

        ttk.Button(bottom, text="Calculate Total", command=self.calculate_total).pack(side="right", padx=5)
        ttk.Button(bottom, text="Clear All", command=self.clear_all).pack(side="right", padx=5)
        ttk.Button(bottom, text="Place Order", command=self.place_order).pack(side="right", padx=5)

    def create_item_row(self, index, name, price_usd):
        row = ttk.Frame(self.items_frame)
        row.pack(fill="x", pady=3)
        self.row_frames.append(row)

        ttk.Label(row, text=str(index), width=4).pack(side="left")
        ttk.Label(row, text=name, width=35).pack(side="left", padx=5)

        # Price label (will update on currency switch)
        price_lbl = ttk.Label(row, text=self.format_price(price_usd), width=12)
        price_lbl.pack(side="left", padx=5)
        # Store reference for later update
        price_lbl.price_usd = price_usd

        qty_var = tk.StringVar(value="0")
        self.quantity_vars.append((qty_var, price_usd, price_lbl))
        entry = ttk.Entry(row, textvariable=qty_var, width=8, justify="center")
        entry.pack(side="left", padx=5)

    def format_price(self, price_usd):
        # Ternary expression to switch between USD and INR
        return f"${price_usd:.2f}" if self.use_usd else f"₹{price_usd * self.exchange_rate:.2f}"

    def switch_currency(self):
        self.use_usd = self.currency_var.get() == "USD"
        for _, price_usd, price_lbl in self.quantity_vars:
            price_lbl.config(text=self.format_price(price_usd))
        self.calculate_total()

    def validate_quantity(self, value):
        # Validate with .isdigit()
        return value == "" or value.isdigit()

    def calculate_total(self):
        total_usd = 0.0
        for qty_var, price_usd, _ in self.quantity_vars:
            qty_str = qty_var.get().strip()
            if not self.validate_quantity(qty_str):
                messagebox.showerror("Invalid Input", "Quantity must be a non-negative whole number.")
                return
            qty = int(qty_str) if qty_str else 0
            total_usd += qty * price_usd

        # Ternary for display
        total_text = f"Total: ${total_usd:.2f}" if self.use_usd else f"Total: ₹{total_usd * self.exchange_rate:.2f}"
        self.total_label.config(text=total_text)

    def clear_all(self):
        for qty_var, _, _ in self.quantity_vars:
            qty_var.set("0")
        self.calculate_total()

    def place_order(self):
        self.calculate_total()
        order_lines = []
        for i, (qty_var, price_usd, _) in enumerate(self.quantity_vars):
            qty_str = qty_var.get().strip()
            if qty_str and qty_str.isdigit() and int(qty_str) > 0:
                qty = int(qty_str)
                name = self.items[i][0]
                line_total = qty * price_usd
                price_str = self.format_price(price_usd)
                total_str = self.format_price(line_total)
                order_lines.append(f"{name} × {qty} @ {price_str} = {total_str}")

        if not order_lines:
            messagebox.showinfo("Empty Order", "Please enter quantities for at least one item.")
            return

        summary = "\n".join(order_lines)
        messagebox.showinfo("Order Placed", f"Your order has been recorded:\n\n{summary}\n\n{self.total_label.cget('text')}")

if __name__ == "__main__":
    root = tk.Tk()
    app = StationeryApp(root)
    root.mainloop()