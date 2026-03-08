# 🌱 GreenFlow ESG: Data Engineering & AI Pipeline

## 🎯 Overview
An end-to-end Data Engineering and Artificial Intelligence pipeline built on **Microsoft Azure**. This project ingests raw ESG (Environmental, Social, and Governance) power plant data, processes it through a Medallion Architecture (Bronze, Silver, Gold), and serves it to an AI-powered ESG Analyst Chatbot using the **Retrieval-Augmented Generation (RAG)** pattern.

## 🏗️ Architecture & Technologies

1. **Ingestion (Bronze Layer):** - Uploads raw `.csv` data to Azure Data Lake Storage Gen2.
   - Script: `ingestao_bronze.py`
2. **Processing & Cleaning (Silver Layer):** - Reads data, casts data types using `pandas`, and saves it as highly optimized `.parquet` files.
   - Script: `processamento_silver.py`
3. **AI Refinement (Gold Layer):** - Transforms tabular data into rich text context to feed the AI Knowledge Base.
   - Script: `processamento_gold.py`
4. **AI Chatbot (RAG Application):** - Uses **Azure OpenAI (gpt-4o-mini)** to answer complex investor queries based exclusively on the Gold layer data.
   - Script: `chatbot_esg.py`

## 🛠️ Tech Stack
* **Language:** Python
* **Cloud:** Microsoft Azure (Data Lake Storage Gen2, Azure AI Foundry)
* **Libraries:** `azure-storage-file-datalake`, `openai`, `pandas`, `pyarrow`, `python-dotenv`
* **Formats:** CSV, Parquet

## 🚀 How to Run
1. Clone the repository.
2. Create a `.env` file with your Azure credentials (Data Lake Connection String, Azure OpenAI Endpoint, and API Key).
3. Run the pipeline sequentially from Bronze to Gold.
4. Run `python chatbot_esg.py` to chat with your data!