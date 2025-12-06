import tkinter as tk

root = tk.Tk()

root.title("Первая программа с GUI")
root.geometry("600x400")
root.configure(bg="#2b2b2b")
root.resizable(width = False, height = False)

label = tk.Label(root, text = "Привет мир!")
label.pack(pady = 20)

edit = tk.Entry(root, width = 50)
edit.pack(pady = 20)

def button_on_click():
    txt = edit.get()
    label.config(text = f"Кнопку нажали! {txt}")

btn = tk.Button(root, text = "Нажми меня!", command = button_on_click)
btn.pack(pady = 20)
#btn.grid(row = 0, column= 0)
#btn.place(x = , y = )

cb = tk.Checkbutton(root, text = "Выбери меня!")
cb.pack(pady = 20)

root.mainloop()
