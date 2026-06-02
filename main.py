import fdb
from fastapi import FastAPI
import os
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import datetime # Vamos manter, embora o 'hoje' não seja usado no filtro

app = FastAPI()

# --- CONFIGURAÇÃO DO CORS (Não mudar) ---
origins = [
    "http://localhost:5173",
    "http://localhost:5174"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CAMINHOS E CONFIGURAÇÕES (Não mudar) ---
DIRETORIO_DO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
PASTA_LIB = os.path.join(DIRETORIO_DO_SCRIPT, 'lib')
CAMINHO_DA_DLL = os.path.join(PASTA_LIB, 'fbclient.dll')

# --- SUAS CONFIGURAÇÕES DE BANCO (Não mudar) ---
DB_PATH = r'C:\Elmar\E-GestaoPessoal\Dados\201061\FOLHA.FDB'
DB_USER = 'SYSDBA'
DB_PASSWORD = 'masterkey'

# --- FUNÇÃO DE CONEXÃO (Não mudar) ---
def conectar_banco():
    """Cria e retorna uma conexão com o banco de dados."""
    try:
        return fdb.connect(
            database=DB_PATH,
            user=DB_USER,
            password=DB_PASSWORD,
            charset='WIN1252',
            fb_library_name=CAMINHO_DA_DLL
        )
    except Exception as e:
        print(f"ERRO AO CONECTAR NO BANCO: {e}")
        return None

# --- ROTAS DA API ---

@app.get("/")
def rota_principal():
    return {"mensagem": "API do Módulo Gerencial está no ar!"}

# --- ROTA DE INDICADORES (AGORA COM FILTRO FIXO) ---
@app.get("/api/indicadores-financeiros")
def buscar_indicadores_financeiros():
    con = conectar_banco()
    if not con:
        return {"erro": "Não foi possível conectar ao banco."}

    try:
        # 1. Definimos o mês e ano fixos para o teste
        mes_alvo = 1
        ano_alvo = 2025

        NOME_DA_TABELA_FINANCEIRA_AQUI = 'FOLHA'

        # 3. Criamos a consulta SQL COM O FILTRO WHERE
        query = f"""
            SELECT
                SUM(TOTALVENCIMENTOS),
                SUM(TOTALDESCONTOS),
                SUM(VALORLIQUIDO)
            FROM {NOME_DA_TABELA_FINANCEIRA_AQUI}
            WHERE
                EXTRACT(MONTH FROM DT_PAGAMENTO) = ? AND
                EXTRACT(YEAR FROM DT_PAGAMENTO) = ?
        """

        cur = con.cursor()
        
        # Passamos os nossos parâmetros fixos (mes_alvo, ano_alvo)
        cur.execute(query, (mes_alvo, ano_alvo)) 
        
        resultado = cur.fetchone()
        
        if resultado:
            indicadores = {
                "valorBruto": resultado[0] or 0,
                "totalDescontos": resultado[1] or 0,
                "valorLiquido": resultado[2] or 0
            }
            return indicadores
        else:
            return {"valorBruto": 0, "totalDescontos": 0, "valorLiquido": 0}

    except Exception as e:
        print(f"ERRO NA CONSULTA DE INDICADORES: {e}")
        return {"erro": str(e)}
    finally:
        if con:
            con.close()

# --- Rotas de Inspeção (Não mudar) ---
@app.get("/api/tabelas")
def buscar_tabelas():
    con = conectar_banco()
    if not con:
        return {"erro": "Não foi possível conectar ao banco."}
    
    try:
        cur = con.cursor()
        cur.execute("SELECT rdb$relation_name FROM rdb$relations WHERE rdb$flags = 1")
        lista_de_tabelas = [row[0].strip() for row in cur]
        return {"tabelas": lista_de_tabelas}
    except Exception as e:
        return {"erro": str(e)}
    finally:
        if con:
            con.close()

@app.get("/api/colunas/{nome_da_tabela}")
def buscar_colunas(nome_da_tabela: str):
    con = conectar_banco()
    if not con:
        return {"erro": "Não foi possível conectar ao banco."}

    query = f"""
        SELECT RDB$FIELD_NAME 
        FROM RDB$RELATION_FIELDS 
        WHERE RDB$RELATION_NAME = '{nome_da_tabela.upper()}'
        ORDER BY RDB$FIELD_POSITION
    """
    
    try:
        cur = con.cursor()
        cur.execute(query)
        lista_de_colunas = [row[0].strip() for row in cur]
        
        if not lista_de_colunas:
            return {"aviso": f"Nenhuma coluna encontrada para a tabela '{nome_da_tabela}'. Verifique se o nome está correto."}
            
        return {"tabela": nome_da_tabela, "colunas": lista_de_colunas}
    except Exception as e:
        return {"erro": str(e)}
    finally:
        if con:
            con.close()

