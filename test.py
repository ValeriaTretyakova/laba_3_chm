import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import UnivariateSpline
import pandas as pd

class SmoothingSplineAnalysis:
    """
    Класс для анализа сглаживающих сплайнов
    """
    def __init__(self, n_observations=1824, mean=0.93, std=4.72):
        self.n = n_observations
        self.mean = mean
        self.std = std
        self.x = None
        self.y = None
        self.results = {}
        
    def generate_data(self):
        """Генерация данных по нормальному распределению"""
        np.random.seed(42)  # для воспроизводимости
        self.x = np.arange(self.n)
        self.y = np.random.normal(self.mean, self.std, self.n)
        return self.y
    
    def compute_smoothing_splines(self, p_values=None):
        """Вычисление сглаживающих сплайнов для разных p"""
        if p_values is None:
            p_values = [0, 0.4, 0.8, 0.99]
            
        self.results = {}
        
        for p in p_values:
            if p == 0:
                # Интерполяционный сплайн (p = 0)
                spline = UnivariateSpline(self.x, self.y, s=0)
            else:
                # Сглаживающий сплайн
                s = p * len(self.y) * np.var(self.y)
                spline = UnivariateSpline(self.x, self.y, s=s)
            
            y_smooth = spline(self.x)
            self.results[p] = y_smooth
            
        return self.results
    
    def compute_smoothing_splines_with_weights(self, p_values=None, weights=None):
        """Вычисление сглаживающих сплайнов для разных p с весами"""
        if p_values is None:
            p_values = [0, 0.4, 0.8, 0.99]
            
        if weights is None:
            weights = np.ones_like(self.y)
            
        results = {}
        
        for p in p_values:
            if p == 0:
                # Интерполяционный сплайн (p = 0)
                spline = UnivariateSpline(self.x, self.y, w=weights, s=0)
            else:
                # Сглаживающий сплайн
                s = p * len(self.y) * np.var(self.y)
                spline = UnivariateSpline(self.x, self.y, w=weights, s=s)
            
            y_smooth = spline(self.x)
            results[p] = y_smooth
            
        return results
    
    def analyze_p0_properties(self):
        """Анализ свойств сплайна при p = 0"""
        if 0 not in self.results:
            return None
            
        y_p0 = self.results[0]
        
        analysis = {
            'interpolation_error': np.max(np.abs(self.y - y_p0)),
            'variance_original': np.var(self.y),
            'variance_p0': np.var(y_p0),
            'max_derivative': np.max(np.abs(np.diff(y_p0)))
        }
        
        return analysis
    
    def analyze_weight_effect(self, anomaly_indices=None, anomaly_weight=0.5):
        """Анализ влияния весовых коэффициентов"""
        if anomaly_indices is None:
            anomaly_indices = [100, 500, 900]  # аномальные элементы
            
        weights_normal = np.ones_like(self.y)
        weights_anomaly = np.ones_like(self.y)
        
        for idx in anomaly_indices:
            weights_anomaly[idx] = anomaly_weight
            
        p_test = 0.4
        s = p_test * len(self.y) * np.var(self.y)
        
        spline_normal = UnivariateSpline(self.x, self.y, w=weights_normal, s=s)
        spline_anomaly = UnivariateSpline(self.x, self.y, w=weights_anomaly, s=s)
        
        y_normal = spline_normal(self.x)
        y_anomaly = spline_anomaly(self.x)
        
        weight_effect = {}
        for idx in anomaly_indices:
            weight_effect[idx] = {
                'original': self.y[idx],
                'normal_weight': y_normal[idx],
                'anomaly_weight': y_anomaly[idx],
                'difference': abs(y_normal[idx] - y_anomaly[idx])
            }
            
        return weight_effect
    
    def create_results_table(self, n_display=25):
        """Создание таблицы результатов """
        table_data = []
        
        for i in range(min(n_display, self.n)):
            row = {
                '№': i + 1,
                'Случайная величина': self.y[i],
                'Вес w': 1.0
            }
            
            for p, values in self.results.items():
                row[f'p = {p}'] = values[i]
                
            table_data.append(row)
            
        return pd.DataFrame(table_data)
    
    def create_weight_results_table(self, weights, n_display=25):
        """Создание таблицы результатов с пользовательскими весами"""
        # Вычисляем сплайны с заданными весами
        p_values = [0, 0.4, 0.8, 0.99]
        results_with_weights = self.compute_smoothing_splines_with_weights(p_values, weights)
        
        table_data = []
        
        for i in range(min(n_display, self.n)):
            row = {
                '№': i + 1,
                'Случайная величина': self.y[i],
                'Вес w': weights[i]  # Показываем фактический вес для каждой точки
            }
            
            for p, values in results_with_weights.items():
                row[f'p = {p}'] = values[i]
                
            table_data.append(row)
            
        return pd.DataFrame(table_data)
    
    def plot_all_splines_comparison(self):
        """Построение графика всех сплайнов на одной диаграмме"""
        p_values = [0, 0.4, 0.8, 0.99]
        results = self.compute_smoothing_splines(p_values)
        
        plt.figure(figsize=(14, 8))
        
        # Исходные данные (все 1824 точки)
        plt.scatter(self.x, self.y, alpha=0.2, s=1, color='gray', label='Исходные данные')
        
        # Цвета для сплайнов - красный, голубой, зеленый, оранжевый
        colors = ['red', 'lightblue', 'green', 'orange']
        
        # Рисуем сплайны сплошными линиями
        for (p, y_smooth), color in zip(results.items(), colors):
            if p == 0:
                label = 'Интерполяционный сплайн (p = 0)'
                linewidth = 2.5
            else:
                label = f'Сглаживающий сплайн (p = {p})'
                linewidth = 1.8
            plt.plot(self.x, y_smooth, color=color, linewidth=linewidth, 
                    label=label, alpha=0.8)
        
        # Настройки графика
        plt.xlabel('Номер наблюдения', fontsize=12)
        plt.ylabel('Сгенерированные случайные числа', fontsize=12)
        plt.title(f'Интерполяционный и сглаживающие сплайны\nN={self.n}, M={self.mean}, σ={self.std}', 
                 fontsize=14, fontweight='bold')
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        return results
    
    def plot_weight_comparison(self, weights=None, title_suffix=""):
        """Построение графика с разными весами"""
        if weights is None:
            weights = np.ones_like(self.y)
        
        # Вычисляем сплайны с заданными весами
        p_values = [0, 0.4, 0.8, 0.99]
        results_with_weights = self.compute_smoothing_splines_with_weights(p_values, weights)
        
        # Создаем график
        plt.figure(figsize=(14, 8))
        
        # Исходные данные (все 1824 точки)
        plt.scatter(self.x, self.y, alpha=0.2, s=1, color='gray', label='Исходные данные')
        
        # Подсвечиваем точки с весом 0.5
        special_indices = np.where(weights == 0.5)[0]
        if len(special_indices) > 0:
            plt.scatter(self.x[special_indices], self.y[special_indices], 
                       s=30, color='red', marker='s', alpha=0.8, 
                       label='Точки с весом 0.5')
        
        # Цвета для сплайнов - красный, голубой, зеленый, оранжевый
        colors = ['red', 'lightblue', 'green', 'orange']
        
        # Рисуем сплайны сплошными линиями
        for (p, y_smooth), color in zip(results_with_weights.items(), colors):
            if p == 0:
                label = 'Интерполяционный сплайн (p = 0)'
                linewidth = 2.5
            else:
                label = f'Сглаживающий сплайн (p = {p})'
                linewidth = 1.8
            plt.plot(self.x, y_smooth, color=color, linewidth=linewidth, 
                    label=label, alpha=0.8)
        
        # Настройки графика
        plt.xlabel('Номер наблюдения', fontsize=12)
        plt.ylabel('Сгенерированные случайные числа', fontsize=12)
        plt.title(f'Сглаживающие сплайны {title_suffix}\nN={self.n}, M={self.mean}, σ={self.std}', 
                 fontsize=14, fontweight='bold')
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        return results_with_weights
    
    def print_analysis(self):
        """Вывод анализа результатов"""
        
        print(f"\nПараметры эксперимента:")
        print(f"Количество наблюдений (N): {self.n}")
        print(f"Математическое ожидание (M): {self.mean}")
        print(f"Среднее квадратическое отклонение (σ): {self.std}")
        print(f"Дисперсия исходных данных: {np.var(self.y):.6f}")
        
        # Анализ при p = 0
        p0_analysis = self.analyze_p0_properties()
        if p0_analysis:
            print(f"\nСвойства сплайна при p = 0:")
            print(f"1. Максимальная ошибка интерполяции: {p0_analysis['interpolation_error']:.10f}")
            print("   → Сплайн точно проходит через все точки наблюдения")
            print(f"2. Дисперсия исходных данных: {p0_analysis['variance_original']:.6f}")
            print(f"   Дисперсия при p=0: {p0_analysis['variance_p0']:.6f}")
            print("   → При p=0 сплайн сохраняет всю изменчивость исходных данных")
            print(f"3. Максимальная производная: {p0_analysis['max_derivative']:.6f}")
            print("   → Функция может иметь резкие изменения (следует за шумом)")
    


def main():
    """Основная функция выполнения задания"""
    
    # Создание экземпляра анализа с новыми параметрами
    analyzer = SmoothingSplineAnalysis(
        n_observations=1824,
        mean=0.93,
        std=4.72
    )
    
    # Генерация данных
    data = analyzer.generate_data()
    print(f"Сгенерировано {len(data)} наблюдений")
    
    # Вычисление сплайнов
    print("\nВычисление сглаживающих сплайнов...")
    p_values = [0, 0.4, 0.8, 0.99]  
    results = analyzer.compute_smoothing_splines(p_values)
    
    # Создание таблицы результатов (w=1.0)
    print("\nТАБЛИЦА РЕЗУЛЬТАТОВ (первые 25 значений) - Веса w=1.0:")
    results_table = analyzer.create_results_table(25)
    print(results_table.to_string(index=False, float_format='%.6E'))
    
    # ГРАФИК 1: Все сплайны с весом 1.0
    print("\nГРАФИК 1: Интерполяционный и сглаживающие сплайны (все веса w=1.0)")
    
    analyzer.plot_all_splines_comparison()
    
    # Анализ и вывод результатов
    analyzer.print_analysis()
    
    # ГРАФИК 2: С весами w = 0.5 для выбранных точек
    print("\nГРАФИК 2: Сглаживающие сплайны с весами w=0.5 для выбранных наблюдений")
    
    # Устанавливаем вес 0.5 только для выбранных точек
    target_indices = [99, 499, 899]
    weights_custom = np.ones_like(analyzer.y)
    for idx in target_indices:
        weights_custom[idx] = 0.5
    
    results_custom = analyzer.plot_weight_comparison(weights_custom, "(w=0.5 для точек 100, 500, 900)")
    
    # ТАБЛИЦА РЕЗУЛЬТАТОВ с w=0.5
    print("\nТАБЛИЦА РЕЗУЛЬТАТОВ (первые 110 значений) - С весами w=0.5 для выбранных точек:")
    weight_results_table = analyzer.create_weight_results_table(weights_custom, 110)
    print(weight_results_table.to_string(index=False, float_format='%.6E'))
    


if __name__ == "__main__":
    main()