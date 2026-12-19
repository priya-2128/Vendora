Vendora

Smart Sales Insight System: Data-Driven Trend Analysis, Customer Segmentation, and Intelligent Sales Alerts

Vendora is a Python-based tool that merges and cleans uploaded sales CSV files, then analyzes monthly trends, top products, and city-wise performance using Pandas and Matplotlib. It also segments customers by buying scale, suggests products based on their interests, and raises popup alerts for sales dips, restocking needs, and inactive customers.

Features

- Dataset upload and merge: Upload one or more CSV files and combine them automatically
- Data cleaning: Remove duplicates, handle missing values, and fix data types
- Trend analysis: Monthly sales, 3-month moving average, and month-over-month growth
- Product shortlisting: Weighted score using sales, ratings, and growth
- High-sales view:Top products and top cities with bar charts
- Customer segmentation: Low, Medium, and High buying scale using RFM (Recency, Frequency, Monetary)
- Recommendations:Interest-based product suggestions from purchase history
- Smart alerts: Popup reminders for sales dips, low stock on fast sellers, seasonal peaks, and inactive high-value customers
- Extras: Sales forecasting, basket analysis, peak-hour heatmap, discount suggestions, PDF/Excel export
  
 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.x |
| Environment | Google Colab / Jupyter Notebook |
| Data handling | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Machine learning | Scikit-learn |
| Basket analysis | mlxtend |
| UI and alerts | ipywidgets, IPython.display |
| Reporting | openpyxl, ReportLab |
| Optional web version | Streamlit, Plotly |

Project Structure
Vendora/
│
├── data/                 # Sample sales CSV files
├── notebooks/
│   └── vendora.ipynb     # Main Colab notebook
├── src/
│   ├── cleaning.py       # Merge and clean data
│   ├── analysis.py       # Trends, top products, cities
│   ├── segmentation.py   # RFM customer scale
│   ├── recommend.py      # Interest-based suggestions
│   └── alerts.py         # Popup reminder rules
├── reports/              # Exported PDF and Excel files
├── requirements.txt
└── README.md
 Installation

bash
git clone https://github.com/your-username/vendora.git
cd vendora
pip install -r requirements.txt
