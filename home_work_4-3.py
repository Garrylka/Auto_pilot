import tkinter as tk

root = tk.Tk()
root.title("UAS Control Module")
root.geometry("600x400")
root.configure(bg="#2b2b2b") #

# Настройка пропорций колонок
root.grid_columnconfigure(0, weight=4)
root.grid_columnconfigure(1, weight=6)
root.grid_rowconfigure(0, weight=1)     # Растягиваем по высоте

#Фреймы
control_frame = tk.Frame(root, bg="#3c3c3c", relief=tk.RAISED, borderwidth=2)
log_frame = tk.Frame(root, bg="#2b2b2b", relief=tk.SUNKEN, borderwidth=2)

# Размещение фреймов
control_frame.grid(row=0, column=0, sticky="nsew")
log_frame.grid(row=0, column=1, sticky="nsew")

#Элементы управления
status_label = tk.Label(control_frame, text="Статус: DISARMED", font=("Arial", 10), fg="white", bg="#3c3c3c")
status_label.pack(pady = 10)
#Кнопка проверки
btn_check = tk.Button(control_frame, text="1. Проверка систем", bg="#505050", fg="white")
btn_check.pack(pady = 10, fill="x")
#Кнопка Арминга
btn_arm = tk.Button(control_frame, text="2. ARM", bg="red", fg="white")
btn_arm.pack(pady = 10, fill="x")


# Добавление Listbox
listbox = tk.Listbox(log_frame, bg="#bbbbbb")
listbox.pack(side="left", fill="both", expand=True)

# Скроллбар для списка
scrollbar = tk.Scrollbar(log_frame, orient=tk.VERTICAL, command=listbox.yview)
scrollbar.pack(side="right", fill="y")

# Связываем список со скроллом
listbox.config(yscrollcommand=scrollbar.set)

# Заполняем список
#for i in range(30):
#    listbox.insert(tk.END, f"Элемент {i+1}")

# Имитация данных с сенсоров
battery_cells = [4.15, 4.20, 3.50, 4.18] # 3.50 - это сбойная ячейка

def check_systems():
    system_ok = True

    for voltage in battery_cells:
        if voltage < 4.0:
            #print(f"Low voltage: {voltage}")
            listbox.insert(tk.END, f"Low voltage: {voltage}")
            system_ok = False
        else:
            #print("Cell OK")
            listbox.insert(tk.END, "Cell OK")

    if system_ok:
        status_label.config(text = "Статус: ГОТОВ К АРМИНГУ")
    else:
        status_label.config(text = "Статус: ОШИБКА БАТАРЕИ")

btn_check.config(command = check_systems)

root.mainloop()

'''
Чек-лист для самопроверки по этапу
control_frame расположен слева, log_frame — справа.
Соотношение ширины фреймов примерно 40% / 60%.
Кнопки выстроены вертикально, не в одну линию.
Между кнопками есть отступы (pady).
status_label имеет отступы и не прилипает к краю.
В log_frame добавлен Listbox.
'''