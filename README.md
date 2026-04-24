# Data Cleaning Flask App

A web application for uploading, previewing, and cleaning CSV/Excel datasets with customizable options.

## Features

- **Data Preview**: View dataset statistics, column types, missing values, and visualizations before cleaning.
- **Customizable Cleaning**: Choose options like removing duplicates, handling missing values, text cleaning, outlier removal.
- **Progress Tracking**: Real-time progress bar during cleaning.
- **API Endpoints**: REST API for programmatic data cleaning.
- **Upload History**: Track past uploads and cleanings.
- **Advanced Cleaning Rules**: Regex-based text cleaning, data type conversions.
- **Export Options**: Download cleaned data in CSV, Excel, or JSON formats.

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `python app.py`
3. Open http://localhost:5000

## Usage

1. Upload a file and click "Preview Data" to see stats and charts.
2. Select cleaning options and upload to clean the data.
3. Download the cleaned file in your preferred format.
4. View history at /history.

## API

POST /api/clean
- Body: {"data": [...], "options": {...}}
- Returns cleaned data as JSON.