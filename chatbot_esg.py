import os
import io
import pandas as pd
from azure.storage.filedatalake import DataLakeServiceClient
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

def conversar_com_dados(pergunta):
    try:
        # --- 1. LER DA CAMADA GOLD ---
        print("📥 1. Lendo a base de conhecimento ESG da nuvem...")
        conn_str = os.getenv("AZURE_CONNECTION_STRING")
        service_client = DataLakeServiceClient.from_connection_string(conn_str)
        
        gold_client = service_client.get_file_system_client("gold")
        gold_file = gold_client.get_file_client("base_conhecimento/usinas_conhecimento.parquet")
        
        df = pd.read_parquet(io.BytesIO(gold_file.download_file().readall()))
        memoria_ia = " ".join(df['contexto_ia'].tolist())
        
        # --- 2. CONECTAR AO CÉREBRO (Maneira Oficial) ---
        print("🧠 2. Conectando ao Azure OpenAI...")
        ai_client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),  
            api_version="2024-12-01-preview", # Atualizado conforme sua tela
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )
        
        # --- 3. A MÁGICA DO RAG ---
        print(f"\n👤 Investidor: {pergunta}")
        print("🤖 Analista ESG está pensando...\n")
        
        resposta = ai_client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
            messages=[
                {"role": "system", "content": f"Você é um Analista de Dados ESG sênior. Responda às perguntas dos investidores baseando-se EXCLUSIVAMENTE nestes dados: {memoria_ia}. Se a resposta não estiver nos dados, diga que não sabe."},
                {"role": "user", "content": pergunta}
            ],
            temperature=0.1
        )
        
        print(f"✅ Resposta: {resposta.choices[0].message.content}\n")

    except Exception as e:
        print(f"❌ Erro na execução do Chatbot: {e}")

if __name__ == "__main__":
    minha_pergunta = "Faça um resumo de todas as usinas solares da base." + " Qual é a usina mais antiga da nossa base e em qual latitude/longitude ela fica?"
    conversar_com_dados(minha_pergunta)