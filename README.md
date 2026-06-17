# Flu Spread Prediction & Risk Monitoring System

A cloud-based Big Data pipeline that integrates WHO FluNet influenza surveillance data with Open-Meteo weather data to identify seasonal trends, environmental correlations and regional risk levels, presented through an interactive Streamlit dashboard.

# Project Structure
## src
- **preprocessing.py** – Data cleaning, weather API retrieval and dataset merging
- **analysis.py** – Time series analysis, correlation analysis and risk scoring
- **model.py** – Linear Regression and Rolling Average forecasting models
- **dashboard.py** – Interactive Streamlit dashboard
- **upload_to_s3.py** – Uploads processed files to Amazon S3
- **verify_s3.py** – Verifies successful S3 uploads
- **check_data.py** – Dataset validation and integrity checks
- **find_countries.py** – Diagnostic script for country naming inconsistencies

## data
- **raw** – Original WHO FluNet dataset
- **processed** – Cleaned, merged and analysis-ready datasets

## outputs
- **charts** – Generated visualisations and figures
- **tables** – Risk scoring and forecasting outputs

## testing
test_pipeline.py – Pytest suite containing 24 automated tests

## databricks
flu_analysis.ipynb – Databricks notebook used for PySpark analysis

## Configuration files
- **.env** – AWS credentials 
- **.gitignore** – Git exclusion rules
- **requirements.txt** – Python package dependencies
- **README.md** – Project documentation

## Setup Instructions

### 1. Clone the repository

- git clone https://github.com/sabrinaplant/flu-monitoring-system.git
- cd flu-monitoring-system

### 2. Create and activate virtual environment

- python -m venv venv
- venv\Scripts\activate        # Windows
- source venv/bin/activate     # Mac/Linux

### 3. Install dependencies

pip install -r requirements.txt

### 4. Set up AWS credentials
Create a `.env` file in the root directory:

### 5. Download the WHO FluNet dataset
Download `VIW_FNT.csv` from https://www.who.int/tools/flunet and save to `data/raw/`

## Running the Pipeline

Run each script in order:


- **python src/preprocessing.py**
- **python src/analysis.py**
- **python src/model.py**
- **python src/upload_to_s3.py**
- **python src/verify_s3.py**

### Run the dashboard

streamlit run src/dashboard.py


### Run the tests

python -m pytest tests/test_pipeline.py -v

## Data Sources
- WHO FluNet — https://www.who.int/tools/flunet 
- Open-Meteo API — https://open-meteo.com/ 

## Cloud Infrastructure
- Amazon S3 bucket: flu-monitoring-sabrina-2026 (eu-west-2)
- Apache Spark via Databricks Community Edition

