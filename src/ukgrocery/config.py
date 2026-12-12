"""Paths, CPI food categories and the commodity drivers mapped to each."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = ROOT / "docs" / "figures"

MM23 = RAW / "mm23.csv"
WB = RAW / "wb_cmo_monthly.xlsx"
FX = RAW / "boe_fx.csv"
AWE = RAW / "kab9.json"

PANEL = PROC / "monthly_panel.csv"
WEIGHTS = PROC / "cpi_weights.csv"

# key -> (COICOP code, label, commodity drivers (World Bank, converted to GBP))
CATEGORIES = {
    "bread_cereals": ("01.1.1", "Bread & cereals", ["wheat", "maize", "rice"]),
    "meat": ("01.1.2", "Meat", ["beef", "chicken", "lamb", "maize", "soybean_meal"]),
    "fish": ("01.1.3", "Fish", ["fish_meal"]),
    "dairy_eggs": ("01.1.4", "Milk, cheese & eggs", ["maize", "soybean_meal"]),
    "oils_fats": ("01.1.5", "Oils & fats", ["palm_oil", "sunflower_oil", "rapeseed_oil", "soybean_oil"]),
    "fruit": ("01.1.6", "Fruit", ["banana", "orange"]),
    "vegetables": ("01.1.7", "Vegetables", ["urea", "dap", "potash"]),
    "sugar_confectionery": ("01.1.8", "Sugar & confectionery", ["sugar", "cocoa"]),
    "food_nec": ("01.1.9", "Other food (sauces, ready meals…)", ["wheat", "soybean_oil", "sugar"]),
    "coffee_tea_cocoa": ("01.2.1", "Coffee, tea & cocoa", ["coffee_arabica", "coffee_robusta", "tea", "cocoa"]),
    "soft_drinks": ("01.2.2", "Soft drinks & juices", ["sugar", "orange"]),
}
AGGREGATES = {"food": ("01.1", "Food"), "food_bev": ("01", "Food & non-alcoholic beverages")}

# World Bank Pink Sheet column -> short name
WB_COLUMNS = {
    "Wheat, US HRW": "wheat", "Maize": "maize", "Rice, Thai 5% ": "rice",
    "Beef **": "beef", "Chicken **": "chicken", "Lamb **": "lamb", "Soybean meal": "soybean_meal",
    "Fish meal": "fish_meal", "Palm oil": "palm_oil", "Sunflower oil": "sunflower_oil",
    "Rapeseed oil": "rapeseed_oil", "Soybean oil": "soybean_oil", "Banana, Europe": "banana", "Orange": "orange",
    "Urea ": "urea", "DAP": "dap", "Potassium chloride **": "potash", "Sugar, world": "sugar", "Cocoa": "cocoa",
    "Coffee, Arabica": "coffee_arabica", "Coffee, Robusta": "coffee_robusta", "Tea, avg 3 auctions": "tea",
    "Natural gas, Europe": "gas_europe", "Crude oil, Brent": "brent",
}
ENERGY = ["gas_europe", "brent"]
FERTILISER = ["urea", "dap", "potash"]
START = "2001-01-01"
