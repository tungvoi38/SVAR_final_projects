from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
FIG_DIR = OUTPUT_DIR / "figures"

EXCEL_FILE = DATA_DIR / "Data_ver_2.xlsx"
SHEET_NAME = "Selected_Raw_AllMonths"

# Nếu NEER/REER tăng = VND lên giá, giữ True. Nếu nguồn định nghĩa ngược lại, đổi False.
FX_INCREASE_IS_APPRECIATION = True

MONTHLY_NEER_ORDER = ["gip_yoy", "doil", "dneer", "dtcpi", "inf"]
MONTHLY_REER_ORDER = ["gip_yoy", "doil", "dreer", "dtcpi", "inf"]
YOY_NEER_ORDER = ["gip_yoy", "yoil", "yneer", "ytcpi", "yinf"]
YOY_REER_ORDER = ["gip_yoy", "yoil", "yreer", "ytcpi", "yinf"]

DEFAULT_LAG = 2
DEFAULT_STEPS = 36
