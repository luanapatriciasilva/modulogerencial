# Importa a biblioteca fdb
import fdb

# --- PREENCHA COM AS INFORMAÇÕES DO SEU ARQUIVO LOCAL ---

# Caminho completo para ONDE VOCÊ SALVOU o arquivo .fdb no seu computador.
# DICA: Use barras normais '/' ou barras duplas '\\' para evitar erros no Python.
DB_PATH = r'C:\Elmar\E-GestaoPessoal\Dados\201061\FOLHA.FDB' 

# Para conexão local, o usuário e senha padrão quase sempre funcionam.
DB_USER = 'SYSDBA'
DB_PASSWORD = 'masterkey'
# -----------------------------------------------------------

print(f"Tentando conectar ao banco de dados local em: {DB_PATH}")
# Defina o caminho para a sua DLL de 64-bit
# Use 'r' para garantir que o caminho do Windows seja lido corretamente
caminho_dll_64 = r'C:\programação\moduloGerencial\lib\fbclient.dll'

try:
    # A conexão agora é mais simples. Não precisamos de host nem porta.
    con = fdb.connect(
        fb_library_name=caminho_dll_64,  # <-- A LINHA MAIS IMPORTANTE
        database=DB_PATH,                 # <-- Verifique se DB_PATH está com 'r' na frente
        user=DB_USER,                     # <-- Verifique se DB_USER tem 'SYSDBA'
        password=DB_PASSWORD,             # <-- Verifique se DB_PASSWORD tem sua nova senha
        charset='WIN1252'                 # Essencial para acentuação em sistemas brasileiros antigos
    )

    print("\n✅ Conexão local bem-sucedida!")

    cur = con.cursor()

    # Peça o nome de uma tabela real para testar.
    # Ex: "SELECT FIRST 5 NOME_CLIENTE FROM TABELA_DE_CLIENTES"
    # Vou usar um comando genérico que funciona em qualquer banco Firebird
    # para listar as tabelas existentes.
    cur.execute("SELECT rdb$relation_name FROM rdb$relations WHERE rdb$flags = 1")
    
    print("\n--- Tabelas encontradas no banco de dados ---")
    count = 0
    for row in cur:
        # row[0] pega a primeira (e única) coluna do resultado
        # .strip() remove espaços em branco que o Firebird costuma adicionar
        print(f"-> {row[0].strip()}")
        count += 1
        if count >= 10: # Mostra no máximo 10 tabelas
            break
    
    con.close()
    print("\nConexão fechada.")

except Exception as e:
    print("\n❌ FALHA NA CONEXÃO ❌")
    print("\nPossíveis causas:")
    print("1. O caminho para o arquivo .fdb está errado?")
    print("2. O serviço do Firebird não está rodando no seu computador?")
    print("3. A senha do usuário SYSDBA está incorreta?")
    print(f"\nErro técnico: {e}")