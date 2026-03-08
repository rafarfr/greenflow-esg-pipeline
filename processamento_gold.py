import os
import io
import pandas as pd
from azure.storage.filedatalake import DataLakeServiceClient
from dotenv import load_dotenv

load_dotenv()

def process_silver_to_gold(file_name):
    try:
        # 1. Conecta ao Data Lake
        conn_str = os.getenv("AZURE_CONNECTION_STRING")
        service_client = DataLakeServiceClient.from_connection_string(conn_str)
        
        # --- LENDO DA SILVER ---
        print("📥 1. Lendo dados limpos da camada Silver...")
        silver_client = service_client.get_file_system_client("silver")
        silver_file_client = silver_client.get_file_client(f"usinas_limpas/{file_name}")
        
        downloaded_bytes = silver_file_client.download_file().readall()
        df = pd.read_parquet(io.BytesIO(downloaded_bytes))
        
        # --- TRANSFORMANDO PARA IA (GOLD) ---
        print("🧠 2. Criando a Base de Conhecimento para a Inteligência Artificial...")
        
        # Criamos uma frase natural para o LLM entender os dados da usina
        df['contexto_ia'] = df.apply(
            lambda row: f"A usina {row['usina']} é uma instalação de energia {row['tipo']} "
                        f"com capacidade de {row['capacidade_mw']} MW. "
                        f"Está localizada nas coordenadas {row['latitude']}, {row['longitude']} "
                        f"e iniciou suas operações em {row['inicio_operacao'].strftime('%d/%m/%Y')}.", 
            axis=1
        )
        
        # Filtramos apenas o que importa para a IA (ID, Nome e o Contexto)
        df_gold = df[['id', 'usina', 'contexto_ia']]
        
        # --- SALVANDO NA GOLD ---
        gold_buffer = io.BytesIO()
        df_gold.to_parquet(gold_buffer, index=False)
        gold_bytes = gold_buffer.getvalue()
        
        print("📤 3. Enviando a base de conhecimento para a camada Gold...")
        gold_client = service_client.get_file_system_client("gold")
        
        # Cria a pasta 'base_conhecimento'
        gold_dir_client = gold_client.get_directory_client("base_conhecimento")
        if not gold_dir_client.exists():
            gold_dir_client.create_directory()
            
        # Salva o arquivo final
        gold_file_name = "usinas_conhecimento.parquet"
        gold_file_client = gold_dir_client.get_file_client(gold_file_name)
        
        gold_file_client.create_file()
        gold_file_client.append_data(data=gold_bytes, offset=0, length=len(gold_bytes))
        gold_file_client.flush_data(len(gold_bytes))
        
        print(f"✅ Sucesso! Dados prontos para a IA em: gold/base_conhecimento/{gold_file_name}")

    except Exception as e:
        print(f"❌ Erro no processamento Gold: {e}")

if __name__ == "__main__":
    process_silver_to_gold("usinas.parquet")