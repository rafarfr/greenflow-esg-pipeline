import os
from azure.storage.filedatalake import DataLakeServiceClient
from dotenv import load_dotenv

load_dotenv()

def upload_to_bronze(file_name, source_path):
    try:
        # 1. Conecta
        conn_str = os.getenv("AZURE_CONNECTION_STRING")
        if not conn_str:
            raise ValueError("String de conexão não encontrada no .env")
            
        service_client = DataLakeServiceClient.from_connection_string(conn_str)
        file_system_client = service_client.get_file_system_client(file_system="bronze")
        
        # 2. Define o caminho no lago: bronze/landing-zone/usinas.csv
        directory_name = "landing-zone"
        target_path = f"{directory_name}/{file_name}"
        
        # 3. Garante que a pasta existe
        directory_client = file_system_client.get_directory_client(directory_name)
        if not directory_client.exists():
            directory_client.create_directory()
        
        file_client = directory_client.get_file_client(file_name)
        
        # 4. Upload
        print(f"🚀 Enviando {file_name} para o Azure Data Lake (Bronze)...")
        
        with open(source_path, "rb") as local_file:
            file_content = local_file.read()
            file_client.create_file()
            file_client.append_data(data=file_content, offset=0, length=len(file_content))
            file_client.flush_data(len(file_content))
            
        print(f"✅ Sucesso! Arquivo salvo em: bronze/{target_path}")

    except Exception as e:
        print(f"❌ Erro no upload: {e}")

if __name__ == "__main__":
    # Garante que roda independente de onde o terminal estiver aberto
    base_path = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_path, "data", "usinas.csv")
    
    upload_to_bronze("usinas.csv", csv_path)