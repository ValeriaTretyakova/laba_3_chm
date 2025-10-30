import pandas as pd
import matplotlib.pyplot as plt

filename = r"C:\\Users\\DELL\\Desktop\\chm\\results_w1.txt"

# Читаем файл с разными параметрами для надежности
try:
    df = pd.read_csv(filename, sep=",", encoding='utf-8')
except:
    df = pd.read_csv(filename, sep=",", encoding='cp1251')

print("Прочитано строк:", len(df))
print("Все столбцы:", df.columns.tolist())

# Автоматически определяем столбцы для графика (исключаем № и w)
columns_to_plot = [col for col in df.columns if col not in ['#', 'w']]
print("Столбцы для графика:", columns_to_plot)

# Строим график
plt.figure(figsize=(12, 6))

colors = ['gold', 'red', 'lightblue', 'green', 'orange']

for i, column in enumerate(columns_to_plot):
    if i < len(colors):  # Защита от выхода за пределы массива цветов
        plt.plot(df[column], label=column, color=colors[i], linewidth=1.5)
    else:
        plt.plot(df[column], label=column, linewidth=1.5)

plt.title("График с весами наблюдений w=1")
plt.xlabel("Номер наблюдения")
plt.ylabel("Сгенерированные случайные числа")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.show()