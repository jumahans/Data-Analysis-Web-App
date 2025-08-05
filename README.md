# Data Analytics Web Application

A modern Django-based web application for effortless data analysis and visualization. Users can upload CSV or Excel files, explore and clean their data, perform EDA, generate interactive plots, and download PDF reports.

## Features

- **User Authentication**: Register, login, and manage your files securely.
- **File Upload**: Upload `.csv` or `.xlsx` datasets.
- **Data Preview**: Instantly see dataset info, summary stats, missing values, and head/tail after upload.
- **Missing Value Handling**: Fill missing values (mean/median/mode), drop rows/columns, or do nothing—user chooses per column.
- **EDA (Exploratory Data Analysis)**: Select columns for basic stats (mean, median, mode) or RFM analysis for sales data.
- **Interactive Plotting**: Choose columns and plot types (bar, histogram, pie, line) and view plots instantly.
- **PDF Report Generation**: Download a PDF summary report for any uploaded file.
- **File Management**: View, analyze, and download all your uploaded files.

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd data-analytics
```

### 2. Install Dependencies
This project uses [Pipenv](https://pipenv.pypa.io/en/latest/):
```bash
pip install pipenv
pipenv install
```
Or use `pip` and `requirements.txt` if you prefer.

### 3. Apply Migrations
```bash
cd app
python manage.py migrate
```

### 4. Create a Superuser (optional)
```bash
python manage.py createsuperuser
```

### 5. Run the Development Server
```bash
python manage.py runserver
```

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Usage

1. **Register/Login** to your account.
2. **Upload** a CSV or Excel file from the dashboard.
3. **Preview** your data and handle missing values as you wish.
4. **Select columns** for EDA and view summary statistics.
5. **Generate plots** for selected columns and plot types.
6. **Download PDF reports** for your files.
7. **Manage your files** from the "My Files" page.

## Project Structure

```
data-analytics/
  app/
    analysis/
      templates/
      static/
      views.py
      models.py
      forms.py
      ...
    manage.py
    db.sqlite3
  Pipfile
  Pipfile.lock
```

## Requirements
- Python 3.8+
- Django 4.x/5.x
- pandas, matplotlib, reportlab, numpy, Pillow
- tailwindcss (via CDN)

## Contact
For questions, suggestions, or support, contact:
- **Hans juma** — <haansjuma@gmail.com>

---
Enjoy effortless data analytics and visualization! 