# Fast-Food Nutritional Profiling & Menu Health Benchmarking

A Python data analytics project that explores the nutritional profile of **515 fast-food menu items across 8 restaurant chains**. It compares calories, fats, sugar, sodium, protein, and selected micronutrients, then creates summary rankings, charts, and an Excel report.

## Project objectives

- Compare menu size and variety across restaurant chains.
- Identify menu items with the highest calories and sugar.
- Compare average calories, protein, fat, sugar, and sodium by chain.
- Calculate protein density (protein grams per 100 calories).
- Compare salad and non-salad items using item names.
- Calculate a lean-protein index and a composite health-risk score.
- Create an overall chain wellness score using available nutrition fields.
- Export analysis tables to Excel and charts to PNG files.

## Dataset

The file `fastfood.csv` contains **515 rows and 17 columns**. The eight chains are Taco Bell, Subway, Burger King, McDonald's, Arby's, Sonic, Dairy Queen, and Chick-fil-A.

Main fields include:

| Column | Meaning |
|---|---|
| `restaurant` | Fast-food chain |
| `item` | Menu item name |
| `calories` | Total calories |
| `cal_fat`, `total_fat`, `sat_fat`, `trans_fat` | Fat-related measurements |
| `cholesterol`, `sodium` | Cholesterol and sodium |
| `total_carb`, `fiber`, `sugar` | Carbohydrate, fiber, and sugar |
| `protein` | Protein amount |
| `vit_a`, `vit_c`, `calcium` | Selected micronutrient values |
| `salad` | Original dataset category field |

The source dataset has missing values in some nutrition fields, especially micronutrients. The analysis handles missing numeric values where required for composite scoring. The original CSV is included without changing its records.

## Key findings from this dataset

The following figures are based on the supplied dataset and the analysis calculations:

- **Menu size:** Taco Bell has the most items (115), followed by Subway (96) and Burger King (70). Chick-fil-A has 27.
- **Average calories:** McDonald's has the highest chain average (640.35 kcal), while Chick-fil-A has the lowest (384.44 kcal).
- **Average protein:** McDonald's has the highest average protein (40.30 g per item).
- **Protein density:** Chick-fil-A has the highest average protein density in the calculated chain summary (9.58 g per 100 kcal).
- **Average total fat:** Sonic has the highest chain average (37.64 g).
- **Wellness score:** Subway ranks first in the project's composite score (68.72). This is an exploratory, dataset-relative score, not a medical or official nutrition rating.

## Tools and libraries

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- OpenPyXL

## Project structure

```text
fast-food-nutrition-analysis/
├── fastfood.csv
├── nutrition_analysis.py
├── README.md
├── requirements.txt
├── .gitignore
└── outputs/                 # Created when the script runs
    ├── FastFood_Nutrition_Benchmark.xlsx
    └── charts/
        ├── calories_vs_protein_density.png
        ├── top_10_health_risk_items.png
        └── chain_wellness_ranking.png
```

## Installation and run

### 1. Install Python

Install Python 3.10 or newer. During installation on Windows, select **Add Python to PATH**.

### 2. Open the project folder in Command Prompt

```bash
cd path\to\fast-food-nutrition-analysis
```

### 3. Install the required libraries

```bash
python -m pip install -r requirements.txt
```

### 4. Run the analysis

```bash
python nutrition_analysis.py
```

The program reads `fastfood.csv`, prints summary tables, creates three charts in `outputs/charts/`, and exports an Excel workbook to `outputs/`.

## GitHub upload guide (Windows)

1. Sign in to [GitHub](https://github.com/).
2. Click **New repository**.
3. Enter the repository name: `fast-food-nutrition-analysis`.
4. Choose **Public** or **Private**, then click **Create repository**.
5. Open Command Prompt and move into this project folder:

```bash
cd path\to\fast-food-nutrition-analysis
```

6. Run these commands one by one:

```bash
git init
git add .
git commit -m "Add fast-food nutrition analysis project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/fast-food-nutrition-analysis.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. If Git asks you to sign in, complete the browser authentication prompt.

### If Git says `remote origin already exists`

Use:

```bash
git remote set-url origin https://github.com/YOUR-USERNAME/fast-food-nutrition-analysis.git
git push -u origin main
```

### If Git is not installed

Install Git for Windows from [git-scm.com](https://git-scm.com/download/win), reopen Command Prompt, and retry the commands.

## Outputs

After a successful run:

- `outputs/FastFood_Nutrition_Benchmark.xlsx` — multi-sheet Excel report.
- `outputs/charts/calories_vs_protein_density.png` — average calories and protein density by chain.
- `outputs/charts/top_10_health_risk_items.png` — ten menu items with the highest calculated risk scores.
- `outputs/charts/chain_wellness_ranking.png` — composite wellness score by chain.

## Notes and limitations

- The risk and wellness scores are exploratory comparisons calculated from this dataset; they are not clinical assessments.
- The salad category is inferred from the menu item name because the original `salad` field is not useful for distinguishing salad items in this dataset.
- Missing values can affect averages and rankings. The script uses median filling for the composite risk/wellness calculations where needed.
