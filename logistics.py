import tkinter as tk
from tkinter import messagebox, ttk


def calculate_kpis():
    try:
        # 1. حساب زمن الدورة اللوجستية (OCT)
        t_proc    = float(entry_proc.get() or 0)
        t_assemb  = float(entry_assemb.get() or 0)
        t_transit = float(entry_transit.get() or 0)
        t_deliv   = float(entry_deliv.get() or 0)

        if any(v < 0 for v in [t_proc, t_assemb, t_transit, t_deliv]):
            raise ValueError("لا يمكن أن تكون قيم الوقت سالبة")

        oct_result = t_proc + t_assemb + t_transit + t_deliv
        lbl_oct_res.config(text=f"{oct_result:.2f} يوم")

        # 2. حساب معدل الالتزام بمواعيد التسليم (OTD)
        q_on_time = float(entry_q_ontime.get() or 0)
        q_total   = float(entry_q_total.get() or 0)

        if q_total == 0:
            raise ValueError("إجمالي الشحنات لا يمكن أن يكون صفراً")
        if q_on_time > q_total:
            raise ValueError("عدد الشحنات في الوقت لا يمكن أن يتجاوز الإجمالي")

        otd_result = (q_on_time / q_total) * 100
        lbl_otd_res.config(text=f"{otd_result:.2f} %")

        # 3. حساب تكلفة المخزون تحت العبور (Inventory In-Transit Cost)
        cargo_val    = float(entry_value.get() or 0)
        holding_rate = float(entry_holding.get() or 0) / 100
        transit_cost = cargo_val * holding_rate * (t_transit / 365)
        lbl_cost_res.config(text=f"{transit_cost:.2f} $")

        # 4. حساب الانبعاثات الكربونية (Carbon Footprint)
        fuel_qty = float(entry_fuel.get() or 0)
        ef_dict  = {
            "برّي (شاحنات)": 2.68,
            "سكك حديدية":    0.85,
            "بحري":          0.45,
        }
        ef         = ef_dict.get(combo_mode.get(), 2.68)
        co2_result = fuel_qty * ef
        lbl_co2_res.config(text=f"{co2_result:.2f} كغم CO2")

    except ValueError as e:
        messagebox.showerror(
            "خطأ في الإدخال",
            f"يرجى التأكد من إدخال أرقام صحيحة:\n{e}"
        )


def reset_fields():
    for entry in all_entries:
        entry.delete(0, tk.END)
    combo_mode.current(0)
    for lbl in result_labels:
        lbl.config(text="-")


# ── النافذة الرئيسية ───────────────────────────────────────────────────────
root = tk.Tk()
root.title("برنامج حساب المؤشرات اللوجستية ونماذج النقل (2026)")
root.geometry("660x700")
root.configure(bg="#f4f6f9")
root.resizable(False, False)

# ── العنوان الرئيسي ────────────────────────────────────────────────────────
lbl_title = tk.Label(
    root,
    text="نظام قياس المؤشرات اللوجستية (KPIs)",
    font=("Arial", 16, "bold"),
    bg="#2c3e50",
    fg="white",
    pady=12,
)
lbl_title.pack(fill=tk.X)

# ── الإطار الرئيسي مع شريط تمرير ──────────────────────────────────────────
container = tk.Frame(root, bg="#f4f6f9")
container.pack(fill=tk.BOTH, expand=True)

canvas = tk.Canvas(container, bg="#f4f6f9", highlightthickness=0)
scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

main_frame = tk.Frame(canvas, bg="#f4f6f9", padx=20, pady=10)
canvas_window = canvas.create_window((0, 0), window=main_frame, anchor="nw")

def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))

def on_canvas_configure(event):
    canvas.itemconfig(canvas_window, width=event.width)

main_frame.bind("<Configure>", on_frame_configure)
canvas.bind("<Configure>", on_canvas_configure)

# ── دالة مساعدة: إنشاء حقل إدخال ─────────────────────────────────────────
def create_input_field(parent, label_text, row):
    lbl = tk.Label(parent, text=label_text, font=("Arial", 10), bg="white", anchor="e")
    lbl.grid(row=row, column=1, sticky="e", pady=5, padx=(5, 10))
    entry = tk.Entry(parent, font=("Arial", 10), justify="center", width=15,
                     relief="solid", bd=1)
    entry.grid(row=row, column=0, pady=5, padx=(10, 5), sticky="w")
    return entry

# ── القسم الأول: مؤشرات الوقت والالتزام ──────────────────────────────────
frame_time = tk.LabelFrame(
    main_frame,
    text=" 1. مدخلات مؤشرات الوقت والالتزام ",
    font=("Arial", 11, "bold"),
    bg="white",
    padx=10,
    pady=10,
)
frame_time.pack(fill=tk.X, pady=(5, 3))
frame_time.columnconfigure(0, weight=1)
frame_time.columnconfigure(1, weight=1)

entry_proc    = create_input_field(frame_time, "وقت معالجة الطلب (بالأيام):", 0)
entry_assemb  = create_input_field(frame_time, "وقت التجميع والتجهيز (بالأيام):", 1)
entry_transit = create_input_field(frame_time, "وقت العبور / النقل الإجمالي (بالأيام):", 2)
entry_deliv   = create_input_field(frame_time, "وقت التسليم النهائي (بالأيام):", 3)
entry_q_ontime = create_input_field(frame_time, "عدد الشحنات المسلمة في وقتها:", 4)
entry_q_total  = create_input_field(frame_time, "إجمالي عدد الشحنات:", 5)

# ── القسم الثاني: التكلفة والبيئة ─────────────────────────────────────────
frame_cost = tk.LabelFrame(
    main_frame,
    text=" 2. مدخلات التكلفة والبيئة ",
    font=("Arial", 11, "bold"),
    bg="white",
    padx=10,
    pady=10,
)
frame_cost.pack(fill=tk.X, pady=3)
frame_cost.columnconfigure(0, weight=1)
frame_cost.columnconfigure(1, weight=1)

entry_value   = create_input_field(frame_cost, "إجمالي قيمة الشحنة ($):", 0)
entry_holding = create_input_field(frame_cost, "تكلفة الاحتفاظ بالمخزون السنوية (%):", 1)
entry_fuel    = create_input_field(frame_cost, "كمية الوقود المستهلكة (لتر):", 2)

lbl_mode = tk.Label(
    frame_cost,
    text="نمط النقل (لحساب انبعاثات الكربون):",
    font=("Arial", 10),
    bg="white",
    anchor="e",
)
lbl_mode.grid(row=3, column=1, sticky="e", pady=5, padx=(5, 10))

combo_mode = ttk.Combobox(
    frame_cost,
    values=["برّي (شاحنات)", "سكك حديدية", "بحري"],
    font=("Arial", 10),
    width=13,
    state="readonly",
)
combo_mode.current(0)
combo_mode.grid(row=3, column=0, pady=5, padx=(10, 5), sticky="w")

# ── أزرار الحساب وإعادة الضبط ─────────────────────────────────────────────
btn_frame = tk.Frame(main_frame, bg="#f4f6f9")
btn_frame.pack(fill=tk.X, pady=12)

btn_calc = tk.Button(
    btn_frame,
    text="احسب المؤشرات اللوجستية",
    font=("Arial", 12, "bold"),
    bg="#27ae60",
    fg="white",
    command=calculate_kpis,
    cursor="hand2",
    relief="flat",
    padx=10,
    pady=6,
)
btn_calc.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(5, 0))

btn_reset = tk.Button(
    btn_frame,
    text="إعادة تعيين",
    font=("Arial", 12),
    bg="#e74c3c",
    fg="white",
    command=reset_fields,
    cursor="hand2",
    relief="flat",
    padx=10,
    pady=6,
)
btn_reset.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

# ── القسم الثالث: النتائج ──────────────────────────────────────────────────
frame_res = tk.LabelFrame(
    main_frame,
    text=" مخرجات الأداء اللوجستي (KPIs) ",
    font=("Arial", 11, "bold"),
    bg="#e8f4f8",
    padx=10,
    pady=10,
)
frame_res.pack(fill=tk.X, pady=(3, 10))
frame_res.columnconfigure(0, weight=1)
frame_res.columnconfigure(1, weight=1)

def create_result_label(parent, label_text, row):
    lbl = tk.Label(
        parent,
        text=label_text,
        font=("Arial", 10, "bold"),
        bg="#e8f4f8",
        anchor="e",
    )
    lbl.grid(row=row, column=1, sticky="e", pady=6, padx=(5, 10))
    lbl_res = tk.Label(
        parent,
        text="-",
        font=("Arial", 11, "bold"),
        fg="#c0392b",
        bg="#e8f4f8",
        anchor="w",
        width=18,
    )
    lbl_res.grid(row=row, column=0, sticky="w", pady=6, padx=(10, 5))
    return lbl_res

lbl_oct_res  = create_result_label(frame_res, "زمن الدورة اللوجستية الإجمالي (OCT):", 0)
lbl_otd_res  = create_result_label(frame_res, "معدل الالتزام بالتسليم في الوقت (OTD):", 1)
lbl_cost_res = create_result_label(frame_res, "تكلفة المخزون تحت العبور:", 2)
lbl_co2_res  = create_result_label(frame_res, "البصمة الكربونية المقدرة للشحنة:", 3)

# ── قوائم لإعادة الضبط ────────────────────────────────────────────────────
all_entries   = [entry_proc, entry_assemb, entry_transit, entry_deliv,
                 entry_q_ontime, entry_q_total, entry_value, entry_holding, entry_fuel]
result_labels = [lbl_oct_res, lbl_otd_res, lbl_cost_res, lbl_co2_res]

# ── تشغيل التطبيق ──────────────────────────────────────────────────────────
root.mainloop()