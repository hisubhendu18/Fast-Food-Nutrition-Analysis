"""
Fast-Food Nutritional Profiling & Menu Health Benchmarking
=========================================================
Analyzes 515 menu items across eight fast-food chains.

Run:
    python nutrition_analysis.py

Input:
    fastfood.csv

Generated files:
    outputs/FastFood_Nutrition_Benchmark.xlsx
    outputs/charts/*.png
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


class FastFoodNutritionAnalyzer:
    """Load, clean, analyze, visualize, and export fast-food nutrition data."""

    NUMERIC_COLUMNS = [
        "calories", "cal_fat", "total_fat", "sat_fat", "trans_fat",
        "cholesterol", "sodium", "total_carb", "fiber", "sugar",
        "protein", "vit_a", "vit_c", "calcium",
    ]

    REQUIRED_COLUMNS = {"restaurant", "item", "calories", "protein"}

    def __init__(self, csv_path="fastfood.csv", output_dir="outputs"):
        self.csv_path = Path(csv_path)
        self.output_dir = Path(output_dir)
        self.charts_dir = self.output_dir / "charts"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.charts_dir.mkdir(parents=True, exist_ok=True)
        self.data = None
        self.reports = {}
        sns.set_theme(style="whitegrid", context="notebook")

    @staticmethod
    def min_max_scale(series, invert=False):
        """Scale values to 0–1; optionally give lower values higher scores."""
        values = pd.to_numeric(series, errors="coerce")
        minimum, maximum = values.min(), values.max()

        if pd.isna(minimum) or pd.isna(maximum) or maximum == minimum:
            scaled = pd.Series(0.0, index=values.index)
        else:
            scaled = (values - minimum) / (maximum - minimum)

        return 1 - scaled if invert else scaled

    def load_and_clean(self):
        """Read the CSV, validate columns, clean text/numbers, and add features."""
        if not self.csv_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.csv_path}. "
                "Place fastfood.csv beside nutrition_analysis.py."
            )

        data = pd.read_csv(self.csv_path)
        data.columns = data.columns.astype(str).str.strip()
        data = data.loc[
            :, ~data.columns.str.contains(r"^Unnamed", case=False, na=False)
        ]

        missing_columns = self.REQUIRED_COLUMNS - set(data.columns)
        if missing_columns:
            raise ValueError(
                "The dataset is missing required columns: "
                + ", ".join(sorted(missing_columns))
            )

        for column in ["restaurant", "item", "salad"]:
            if column in data.columns:
                data[column] = data[column].astype("string").str.strip()

        for column in self.NUMERIC_COLUMNS:
            if column in data.columns:
                data[column] = pd.to_numeric(data[column], errors="coerce")

        data = data.dropna(subset=["restaurant", "item"]).copy()

        if "calories" not in data:
            raise ValueError("The dataset must contain a calories column.")
        if "protein" not in data:
            raise ValueError("The dataset must contain a protein column.")

        data["protein_per_100kcal"] = np.where(
            data["calories"] > 0,
            data["protein"] / data["calories"] * 100,
            0,
        ).round(2)

        if "cal_fat" in data.columns:
            data["fat_calorie_share_pct"] = np.where(
                data["calories"] > 0,
                data["cal_fat"] / data["calories"] * 100,
                0,
            ).round(2)

        data["is_salad_item"] = np.where(
            data["item"].str.contains("salad", case=False, na=False),
            "Salad",
            "Non-Salad",
        )

        self.data = data
        print(
            f"[INFO] Loaded {len(data)} menu items across "
            f"{data['restaurant'].nunique()} chains."
        )
        return data

    def run_analyses(self):
        """Create menu, nutrition, protein-efficiency, risk, and wellness reports."""
        if self.data is None:
            raise RuntimeError("Run load_and_clean() before run_analyses().")

        data = self.data
        reports = {}

        reports["01_Menu_Variety"] = (
            data.groupby("restaurant", as_index=False)
            .agg(
                Total_Items=("item", "count"),
                Unique_Items=("item", "nunique"),
                Salad_Options=("is_salad_item", lambda values: (values == "Salad").sum()),
            )
            .sort_values("Total_Items", ascending=False)
        )

        available_top_columns = [
            col for col in
            ["restaurant", "item", "calories", "total_fat", "protein", "sodium"]
            if col in data.columns
        ]
        reports["02_Top_Calorie_Items"] = data.nlargest(
            10, "calories"
        )[available_top_columns].copy()

        aggregate_columns = {
            "Item_Count": ("item", "count"),
            "Avg_Calories": ("calories", "mean"),
            "Median_Calories": ("calories", "median"),
        }
        for column, output_name in [
            ("protein", "Avg_Protein_g"),
            ("total_fat", "Avg_Total_Fat_g"),
            ("sugar", "Avg_Sugar_g"),
            ("sodium", "Avg_Sodium_mg"),
            ("protein_per_100kcal", "Protein_Per_100kcal"),
        ]:
            if column in data.columns:
                aggregate_columns[output_name] = (column, "mean")

        chain_summary = (
            data.groupby("restaurant", as_index=False)
            .agg(**aggregate_columns)
            .round(2)
            .sort_values("Avg_Calories", ascending=False)
        )
        reports["03_Chain_Macro_Summary"] = chain_summary

        if "sugar" in data.columns:
            sugar_columns = [
                col for col in ["restaurant", "item", "sugar", "total_carb", "calories"]
                if col in data.columns
            ]
            reports["04_Top_Sugar_Items"] = data.nlargest(
                10, "sugar"
            )[sugar_columns].copy()

        salad_aggregates = {"Item_Count": ("item", "count")}
        for column, output_name in [
            ("calories", "Avg_Calories"),
            ("total_fat", "Avg_Total_Fat_g"),
            ("total_carb", "Avg_Carbs_g"),
            ("protein", "Avg_Protein_g"),
            ("sodium", "Avg_Sodium_mg"),
            ("protein_per_100kcal", "Protein_Per_100kcal"),
        ]:
            if column in data.columns:
                salad_aggregates[output_name] = (column, "mean")

        reports["05_Salad_vs_Regular"] = (
            data.groupby("is_salad_item", as_index=False)
            .agg(**salad_aggregates)
            .round(2)
        )

        if {"Avg_Calories", "Avg_Protein_g"}.issubset(chain_summary.columns):
            lean = chain_summary[
                ["restaurant", "Item_Count", "Avg_Calories", "Avg_Protein_g"]
            ].copy()
            lean["Low_Calorie_Norm"] = self.min_max_scale(
                lean["Avg_Calories"], invert=True
            )
            lean["High_Protein_Norm"] = self.min_max_scale(
                lean["Avg_Protein_g"]
            )
            lean["Lean_Protein_Index"] = (
                (lean["Low_Calorie_Norm"] + lean["High_Protein_Norm"]) / 2 * 100
            ).round(2)
            reports["06_Lean_Protein_Rank"] = (
                lean.drop(columns=["Low_Calorie_Norm", "High_Protein_Norm"])
                .sort_values("Lean_Protein_Index", ascending=False)
            )

        risk_columns = [
            col for col in
            ["calories", "total_fat", "sat_fat", "trans_fat", "cholesterol", "sodium"]
            if col in data.columns
        ]
        if risk_columns:
            risk_data = data.copy()
            normalized = pd.DataFrame(index=risk_data.index)
            for column in risk_columns:
                values = risk_data[column].fillna(risk_data[column].median())
                normalized[column] = self.min_max_scale(values)
            risk_data["Health_Risk_Score"] = (
                normalized.mean(axis=1) * 100
            ).round(2)
            risk_output_columns = [
                col for col in
                ["restaurant", "item"] + risk_columns + ["Health_Risk_Score"]
                if col in risk_data.columns
            ]
            reports["07_Highest_Risk_Items"] = (
                risk_data.nlargest(15, "Health_Risk_Score")[risk_output_columns]
                .copy()
            )

        negative_columns = [
            col for col in ["calories", "total_fat", "sugar", "sodium"]
            if col in data.columns
        ]
        positive_columns = [
            col for col in ["fiber", "protein", "vit_a", "vit_c", "calcium"]
            if col in data.columns
        ]
        score_columns = negative_columns + positive_columns

        if score_columns:
            chain_means = data.groupby("restaurant")[score_columns].mean()
            chain_means = chain_means.fillna(chain_means.median())
            score_matrix = pd.DataFrame(index=chain_means.index)

            for column in negative_columns:
                score_matrix[f"{column}_score"] = self.min_max_scale(
                    chain_means[column], invert=True
                )
            for column in positive_columns:
                score_matrix[f"{column}_score"] = self.min_max_scale(
                    chain_means[column]
                )

            score_matrix["Overall_Wellness_Score"] = (
                score_matrix.mean(axis=1) * 100
            ).round(2)
            reports["08_Chain_Wellness_Rank"] = (
                score_matrix.reset_index()
                .sort_values("Overall_Wellness_Score", ascending=False)
                .round(2)
            )

        self.reports = reports
        return reports

    def save_visualizations(self):
        """Save three PNG charts based on the generated reports."""
        if not self.reports:
            raise RuntimeError("Run run_analyses() before saving visualizations.")

        if "03_Chain_Macro_Summary" in self.reports:
            macros = self.reports["03_Chain_Macro_Summary"]
            if {"Avg_Calories", "Protein_Per_100kcal"}.issubset(macros.columns):
                ordered = macros.sort_values("Avg_Calories", ascending=False)
                fig, ax1 = plt.subplots(figsize=(11, 6))
                sns.barplot(
                    data=ordered, x="restaurant", y="Avg_Calories",
                    color="#4C72B0", alpha=0.85, ax=ax1
                )
                ax1.set_ylabel("Average Calories (kcal)")
                ax1.set_xlabel("Fast-Food Chain")
                ax1.tick_params(axis="x", rotation=35)

                ax2 = ax1.twinx()
                ax2.plot(
                    range(len(ordered)),
                    ordered["Protein_Per_100kcal"].to_numpy(),
                    color="#DD8452", marker="o", linewidth=2.5
                )
                ax2.set_ylabel("Protein per 100 kcal (g)")
                ax2.grid(False)
                ax1.set_title("Average Calories vs. Protein Density")
                fig.tight_layout()
                fig.savefig(
                    self.charts_dir / "calories_vs_protein_density.png",
                    dpi=300, bbox_inches="tight"
                )
                plt.close(fig)

        if "07_Highest_Risk_Items" in self.reports:
            top_risk = self.reports["07_Highest_Risk_Items"].head(10).copy()
            if not top_risk.empty:
                top_risk["Label"] = (
                    top_risk["item"].astype(str) + " (" +
                    top_risk["restaurant"].astype(str) + ")"
                )
                fig, ax = plt.subplots(figsize=(11, 6))
                sns.barplot(
                    data=top_risk, y="Label", x="Health_Risk_Score",
                    hue="restaurant", dodge=False, palette="flare", ax=ax
                )
                ax.set_title("Top 10 Menu Items by Composite Health-Risk Score")
                ax.set_xlabel("Health-Risk Score (0–100)")
                ax.set_ylabel("")
                ax.legend(title="Chain", loc="lower right")
                fig.tight_layout()
                fig.savefig(
                    self.charts_dir / "top_10_health_risk_items.png",
                    dpi=300, bbox_inches="tight"
                )
                plt.close(fig)

        if "08_Chain_Wellness_Rank" in self.reports:
            wellness = self.reports["08_Chain_Wellness_Rank"]
            if not wellness.empty:
                fig, ax = plt.subplots(figsize=(10, 5))
                sns.barplot(
                    data=wellness, x="restaurant", y="Overall_Wellness_Score",
                    hue="restaurant", palette="crest", legend=False, ax=ax
                )
                for container in ax.containers:
                    ax.bar_label(container, fmt="%.1f", padding=3)
                ax.set_title("Overall Menu Nutritional Wellness Score")
                ax.set_xlabel("Fast-Food Chain")
                ax.set_ylabel("Wellness Score (0–100)")
                ax.set_ylim(0, 100)
                ax.tick_params(axis="x", rotation=35)
                fig.tight_layout()
                fig.savefig(
                    self.charts_dir / "chain_wellness_ranking.png",
                    dpi=300, bbox_inches="tight"
                )
                plt.close(fig)

        print(f"[INFO] Charts saved in: {self.charts_dir}")

    def export_excel(self, filename="FastFood_Nutrition_Benchmark.xlsx"):
        """Export each analysis report to a separate Excel worksheet."""
        if not self.reports:
            raise RuntimeError("Run run_analyses() before exporting the report.")

        output_path = self.output_dir / filename
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            for sheet_name, report in self.reports.items():
                report.to_excel(
                    writer, sheet_name=sheet_name[:31], index=False
                )
        print(f"[INFO] Excel report saved to: {output_path}")


def main():
    analyzer = FastFoodNutritionAnalyzer()
    analyzer.load_and_clean()
    reports = analyzer.run_analyses()

    print("\n--- CHAIN MACRONUTRIENT SUMMARY ---")
    print(reports["03_Chain_Macro_Summary"].to_string(index=False))

    if "08_Chain_Wellness_Rank" in reports:
        print("\n--- OVERALL CHAIN WELLNESS RANKING ---")
        print(
            reports["08_Chain_Wellness_Rank"][
                ["restaurant", "Overall_Wellness_Score"]
            ].to_string(index=False)
        )

    analyzer.save_visualizations()
    analyzer.export_excel()


if __name__ == "__main__":
    main()
