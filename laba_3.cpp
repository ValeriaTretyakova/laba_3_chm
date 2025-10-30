#include <iostream>
#include <vector>
#include <cmath>
#include <random>
#include <limits>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <string>
#include <windows.h>

using namespace std;

// Класс для генерации случайных данных
class RandomDataGenerator {
public:
    RandomDataGenerator(double mean_value, double std_deviation)
        : random_engine(static_cast<unsigned>(time(0))), normal_dist(mean_value, std_deviation) {
    }

    double generateValue() {
        return normal_dist(random_engine);
    }

    vector<double> generateDataset(int data_size) {
        vector<double> dataset(data_size);
        for (int i = 0; i < data_size; ++i)
            dataset[i] = normal_dist(random_engine);
        return dataset;
    }

private:
    mt19937 random_engine;
    normal_distribution<> normal_dist;
};

// Класс сглаживающего сплайна
class SmoothingSplineCalculator {
public:
    SmoothingSplineCalculator(const vector<double>& input_data, double smoothing_param, double data_mean)
        : input_data_(input_data), smoothing_param_(smoothing_param), data_mean_(data_mean), 
          data_size_(input_data.size()), smoothed_values_(data_size_, 0.0) {
        calculateSpline();
    }

    double getValue(int index) const {
        if (index < 0) return smoothed_values_.front();
        if (index >= data_size_) return smoothed_values_.back();
        return smoothed_values_[index];
    }

    const vector<double>& getSmoothedValues() const { return smoothed_values_; }

private:
    const vector<double>& input_data_;
    double smoothing_param_;
    double data_mean_;
    int data_size_;
    vector<double> smoothed_values_;

    void calculateSpline() {
        if (smoothing_param_ == 0) {
            smoothed_values_ = input_data_;
            return;
        }

        vector<double> lower_diagonal(data_size_ - 1, -smoothing_param_ / 2);
        vector<double> main_diagonal(data_size_, 1 + smoothing_param_);
        vector<double> upper_diagonal(data_size_ - 1, -smoothing_param_ / 2);
        vector<double> right_side(data_size_, 0.0);

        for (int i = 0; i < data_size_; ++i)
            right_side[i] = (1 - smoothing_param_) * input_data_[i] + smoothing_param_ * data_mean_;

        solveTridiagonalSystem(lower_diagonal, main_diagonal, upper_diagonal, right_side, smoothed_values_);
    }

    void solveTridiagonalSystem(const vector<double>& lower, vector<double>& main,
        const vector<double>& upper, const vector<double>& rhs,
        vector<double>& solution) {
        int system_size = main.size();
        vector<double> modified_upper(system_size, 0.0);
        vector<double> modified_rhs(system_size, 0.0);

        modified_upper[0] = upper[0] / main[0];
        modified_rhs[0] = rhs[0] / main[0];

        for (int i = 1; i < system_size - 1; ++i) {
            double denominator = main[i] - lower[i - 1] * modified_upper[i - 1];
            modified_upper[i] = upper[i] / denominator;
            modified_rhs[i] = (rhs[i] - lower[i - 1] * modified_rhs[i - 1]) / denominator;
        }

        modified_rhs[system_size - 1] = (rhs[system_size - 1] - lower[system_size - 2] * modified_rhs[system_size - 2]) /
            (main[system_size - 1] - lower[system_size - 2] * modified_upper[system_size - 2]);

        solution[system_size - 1] = modified_rhs[system_size - 1];
        for (int i = system_size - 2; i >= 0; --i)
            solution[i] = modified_rhs[i] - modified_upper[i] * solution[i + 1];
    }
};

// Главная функция программы
int main() {
    setlocale(LC_ALL, "Russian");

    // Параметры эксперимента
    const int total_observations = 1824;
    const double expected_mean = 0.93;
    const double standard_deviation = 4.72;

    cout << "Количество наблюдений: " << total_observations << endl;
    cout << "Математическое ожидание: " << expected_mean << endl;
    cout << "Среднее квадратичное отклонение: " << standard_deviation << endl;

    // Генерация исходных данных
    RandomDataGenerator data_generator(expected_mean, standard_deviation);
    vector<double> observations(total_observations);

    cout << "Генерация данных..." << endl;
    for (int i = 0; i < total_observations; ++i) {
        observations[i] = data_generator.generateValue();
    }

    // Сохранение сгенерированных данных
    ofstream rawDataFile("C:\\Users\\DELL\\Desktop\\chm\\results_generated.txt");
    rawDataFile << fixed << setprecision(5);
    for (int i = 0; i < total_observations; ++i) {
        rawDataFile << observations[i] << endl;
    }
    rawDataFile.close();
    cout << "Сгенерированные данные сохранены в файл results_generated.txt" << endl;

    vector<double> weights(total_observations, 1.0);

    // Параметры сглаживания для исследования
    vector<double> smoothing_parameters = { 0.0, 0.4, 0.8, 0.99 };

    // Запись результатов всех сплайнов
    ofstream resultsFile("C:\\Users\\DELL\\Desktop\\chm\\results_w1.txt");
    resultsFile << fixed << setprecision(5);

    // Заголовок файла результатов
    resultsFile << "Index,Original_Value,Weight";
    for (double param : smoothing_parameters)
        resultsFile << ",Smoothing_p=" << param;
    resultsFile << "\n";

    // Вычисление сплайнов для всех параметров сглаживания
    vector<vector<double>> spline_results;
    for (double param : smoothing_parameters) {
        SmoothingSplineCalculator spline(observations, param, expected_mean);
        spline_results.push_back(spline.getSmoothedValues());
        cout << "Рассчитан сплайн для параметра p = " << param << endl;
    }

    // Запись данных в файл
    for (int i = 0; i < total_observations; ++i) {
        resultsFile << i + 1 << "," << observations[i] << "," << weights[i];
        for (const auto& spline_data : spline_results)
            resultsFile << "," << spline_data[i];
        resultsFile << "\n";
    }

    resultsFile.close();
    cout << "\nВсе результаты сглаживания записаны в файл results_w1.txt\n";

    return 0;
}