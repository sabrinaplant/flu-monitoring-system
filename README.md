# Flu Spread Prediction & Risk Monitoring System

A cloud-based Big Data pipeline that integrates WHO FluNet influenza surveillance data with Open-Meteo weather data to identify seasonal trends, environmental correlations and regional risk levels, presented through an interactive Streamlit dashboard.

![Global weekly influenza cases, 2010–2026](outputs/charts/global_flu_trend.png)
*Global weekly confirmed flu cases, 2010–2026: the flat line in 2020–21 during COVID-19 restrictions, followed by much larger peaks afterwards.*

![Regional risk scores by country](outputs/charts/risk_scores.png)
*Risk score for each of the 20 countries over the last 52 weeks, classed as high, medium or low.*

## Why this project matters

Seasonal flu causes up to 650,000 respiratory deaths worldwide every year, yet most surveillance systems only report raw case counts. This project asks whether combining flu data with weather data in a cloud pipeline can give clearer, more useful risk signals. Key findings across 20 countries (2010–2026):

- An unusual surge in early 2025, consistent with the "immunity debt" effect after COVID-19 restrictions
- A weak negative link between temperature and flu cases (r ≈ −0.26): colder weeks tend to see more flu
- Opposite flu seasons in the northern and southern hemispheres, so risk has to be judged region by region
- Low case counts in some countries, such as Nigeria, reflect under-reporting rather than low risk

A weighted risk score turns this into a simple low / medium / high rating for each country.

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
- **raw** – Original WHO FluNet dataset (not included because of its size, about 31 MB – see step 5 below)
- **processed** – Cleaned, merged and analysis-ready datasets (included, so the dashboard runs straight away)

## outputs
- **charts** – Generated visualisations and figures
- **tables** – Risk scoring and forecasting outputs

## testing
test_pipeline.py – Pytest suite containing 24 automated tests

## databricks
flu_analysis.ipynb – Databricks notebook used for PySpark analysis

## Configuration files
- **.env** – AWS credentials (you create this yourself – it is **not** included in the repository)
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

### 4. Set up AWS credentials (only needed for the S3 upload step)
Create a `.env` file in the root directory with your own AWS details:

```
AWS_ACCESS_KEY_ID=your-access-key-id
AWS_SECRET_ACCESS_KEY=your-secret-access-key
AWS_REGION=eu-west-2
S3_BUCKET_NAME=your-bucket-name
```

Never commit this file – it is listed in `.gitignore`. Everything except `upload_to_s3.py` and `verify_s3.py` runs without AWS.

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

## Demo
A demo video of the dashboard was recorded for the module but is not stored in this repository because of its size.
