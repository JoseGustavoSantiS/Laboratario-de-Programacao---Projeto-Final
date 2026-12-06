# Laboratario-de-Programacao---Projeto-Final
Manipulador de imagens em Python com POO: carrega imagens .jpg/.png locais ou por URL (com download) e aplica filtros (Escala de Cinza, Preto e Branco, Cartoon, Negativo, Contorno e Blurred) via menu interativo no terminal.


# Manipulador de Imagens

Programa em Python, desenvolvido com Programação Orientada a Objetos, que
permite carregar uma imagem (.jpg ou .png) e aplicar filtros sobre ela por
meio de um menu interativo no terminal. Projeto da 3ª avaliação da disciplina
de Laboratório de Programação (UFPI).

## Funcionalidades

- Carrega imagens de um diretório local ou de uma URL pública. No caso de URL,
  o programa faz o download e salva a imagem localmente.
- Aplica os filtros: Escala de Cinza, Preto e Branco, Cartoon, Foto Negativa,
  Contorno e Blurred.
- Salva cada imagem filtrada no diretório atual do programa.
- Lista os arquivos .jpg e .png do diretório corrente.
- Valida as entradas do usuário e trata exceções de entrada, fluxo e saída de dados.

## Menu

1. Informar o caminho da imagem (local ou URL)
2. Escolher o filtro a ser aplicado
3. Listar arquivos de imagens do diretório corrente
4. Sair

## Estrutura do projeto

| Arquivo        | Classe(s)                         | Responsabilidade                                  |
|----------------|-----------------------------------|---------------------------------------------------|
| `imagem.py`    | `Imagem`                          | Representa um arquivo de imagem (.jpg ou .png)    |
| `download.py`  | `Download`                        | Baixa imagens a partir de URLs públicas           |
| `filtros.py`   | Uma classe por filtro             | Aplica o filtro e retorna a imagem filtrada       |
| `principal.py` | `Principal`                       | Integra as classes e exibe o menu interativo      |

## Como executar

```bash
pip install pillow requests
python principal.py
```

## Tecnologias

Python 3, Pillow e Requests.

## Equipe

- Nome 1 (classe X)
- Nome 2 (classe Y)
- ...
