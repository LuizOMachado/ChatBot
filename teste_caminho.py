import os
from pathlib import Path

# 1. Descobrir onde o Python acha que está executando
diretorio_atual = Path.cwd() # cwd = Current Working Directory (Diretório de Trabalho Atual)
print(f"O script está rodando no diretório: {diretorio_atual}\n")

# 2. Definir o caminho completo que estamos tentando acessar
caminho_pdfs = diretorio_atual / "pdfs"
print(f"Estou procurando pela pasta de PDFs em: {caminho_pdfs}\n")

# 3. Verificar se a pasta realmente existe nesse caminho
if caminho_pdfs.exists() and caminho_pdfs.is_dir():
    print(f"✔ Ótimo! A pasta '{caminho_pdfs.name}' foi encontrada.\n")

    # 4. Agora, vamos listar os arquivos .pdf dentro dela
    arquivos_encontrados = list(caminho_pdfs.glob("*.pdf"))
    
    if not arquivos_encontrados:
        print("✖ ATENÇÃO: A pasta 'pdfs' existe, mas está vazia ou não contém arquivos com a extensão '.pdf' em minúsculo.")
        print("  Verifique se os arquivos estão realmente lá e se a extensão está correta.")
    else:
        print("✔ Encontrei os seguintes arquivos .pdf na pasta:")
        for arquivo in arquivos_encontrados:
            print(f"  - {arquivo.name}")
else:
    print(f"✖ ERRO CRÍTICO: A pasta '{caminho_pdfs.name}' NÃO foi encontrada no diretório acima.")
    print("  Por favor, verifique se você criou a pasta no lugar certo, ao lado do seu script.")