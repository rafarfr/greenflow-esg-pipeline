import os
import io
import pandas as pd
from azure.storage.filedatalake import DataLakeServiceClient
from dotenv import load_dotenv

load_dotenv()

def process_bronze_to_silver(file_name):
    try:
        # 1. Conecta ao Data Lake
        conn_str = os.getenv("AZURE_CONNECTION_STRING")
        service_client = DataLakeServiceClient.from_connection_string(conn_str)
        
        # --- LENDO DA BRONZE ---
        print(f"📥 1. Baixando {file_name} da camada Bronze...")
        bronze_client = service_client.get_file_system_client("bronze")
        bronze_file_client = bronze_client.get_file_client(f"landing-zone/{file_name}")
        
        # Lê o arquivo da nuvem para a memória do seu PC (sem salvar no HD)
        downloaded_bytes = bronze_file_client.download_file().readall()
        
        # 2. Transforma os bytes em um DataFrame do Pandas
        df = pd.read_csv(io.BytesIO(downloaded_bytes))
        print("📊 Dados carregados. Linhas encontradas:", len(df))
        
        # --- TRANSFORMANDO (O 'T' do ETL) ---
        print("🧹 2. Limpando e tipando os dados...")
        # Converte a coluna de data (que era texto) para o tipo Datetime real
        df['inicio_operacao'] = pd.to_datetime(df['inicio_operacao'])
        
        # (Opcional) Podemos padronizar os nomes das colunas para maiúsculo, remover nulos, etc.
        # df.columns = [col.upper() for col in df.columns]
        
        # --- SALVANDO NA SILVER ---
        # Converte o DataFrame para o formato Parquet na memória
        parquet_buffer = io.BytesIO()
        df.to_parquet(parquet_buffer, index=False)
        parquet_bytes = parquet_buffer.getvalue()
        
        # Troca a extensão do nome do arquivo de .csv para .parquet
        silver_file_name = file_name.replace(".csv", ".parquet")
        
        print(f"📤 3. Enviando {silver_file_name} para a camada Silver...")
        silver_client = service_client.get_file_system_client("silver")
        
        # Cria a pasta 'usinas_limpas' na Silver, se não existir
        silver_dir_client = silver_client.get_directory_client("usinas_limpas")
        if not silver_dir_client.exists():
            silver_dir_client.create_directory()
            
        silver_file_client = silver_dir_client.get_file_client(silver_file_name)
        
        # Faz o upload
        silver_file_client.create_file()
        silver_file_client.append_data(data=parquet_bytes, offset=0, length=len(parquet_bytes))
        silver_file_client.flush_data(len(parquet_bytes))
        
        print(f"✅ Sucesso! Dados transformados e salvos em: silver/usinas_limpas/{silver_file_name}")

    except Exception as e:
        print(f"❌ Erro no processamento: {e}")

if __name__ == "__main__":
    process_bronze_to_silver("usinas.csv")