# Vietnam SVAR notebooks

Bộ notebook này tách script `run_vietnam_svar.py` thành các phần nhỏ:

1. `00_environment_check.ipynb` – kiểm tra môi trường và file dữ liệu.
2. `01_data_preparation_and_eda.ipynb` – đọc dữ liệu, tạo biến, thống kê mô tả và biểu đồ.
3. `02_stationarity_and_lag_selection.ipynb` – kiểm định ADF/KPSS và chọn độ trễ VAR.
4. `03_var_svar_irf_fevd.ipynb` – ước lượng VAR/SVAR, IRF và FEVD.
5. `04_forecasting_to_2030.ipynb` – dự báo đến 2030 và khôi phục biến level.
6. `05_export_report.ipynb` – gom kết quả thành Excel report.

## Cách tạo môi trường bằng venv

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name vietnam-svar --display-name "Python (vietnam-svar)"
jupyter notebook
```

## Cách tạo môi trường bằng conda

```bash
conda env create -f environment.yml
conda activate vietnam-svar
python -m ipykernel install --user --name vietnam-svar --display-name "Python (vietnam-svar)"
jupyter notebook
```

## Thứ tự chạy

Chạy lần lượt từ `00` đến `05`. Các output sẽ nằm trong thư mục `outputs/`.

## Dữ liệu đầu vào

Đặt file `vietnam_svar_merged_dataset_max_years(1).xlsx` cùng thư mục với notebook. File này đã được copy sẵn vào folder khi tạo bộ notebook trong sandbox.
