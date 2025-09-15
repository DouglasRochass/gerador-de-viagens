import os
from flask import Flask, request, render_template
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI


app = Flask(__name__)
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

# Inicializa o modelo de linguagem
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0, google_api_key=GOOGLE_API_KEY)


#Função para gerar roteiro de viagem
def gerar_roteiro(origem, destino, duracao, orcamento, interesses):

    #Template para o prompt
    template = """
    Aja como um agente de viagens experiente e criativo.
    A sua tarefa é criar um roteiro de viagem **breve e direto ao ponto

    Informações da Viagem:
    - Origem:  {origem}
    - Destino: {destino}
    - Duração: {duracao} dias
    - Orçamento: R$ {orcamento}
    - Interesses Principais: {interesses}

    Por favor, crie um roteiro dia a dia para esta viagem.
    Para cada dia, inclua:
    - Uma sugestão de atividade para a manhã.
    - Uma sugestão de atividade para a tarde.
    - Uma sugestão para o jantar.
    - Uma sugestão de acomodação (hotel, pousada, etc.)
    - Uma dica local ou curiosidade sobre o destino.

    O resultado deve ser descontraido, bem organizado e fácil de ler.

     IMPORTANTE: Formate toda a sua resposta final usando tags HTML.
    - Use <h2> para os títulos dos dias (Ex: <h2>Dia 1: Chegada em Roma</h2>).
    - Use <h3> para as seções (Ex: <h3>Manhã: Coliseu</h3>).
    - Use <p> para as descrições.
    - Use <strong> para destacar palavras importantes.

    OBS: Quero resposta curta e direta, não precisa explicar o que está fazendo.
    """

    prompt = ChatPromptTemplate.from_template(template)

    chain = prompt | llm | StrOutputParser()
    
    roteiro_pronto = chain.invoke({"origem": origem, "destino": destino, "duracao": duracao, "orcamento": orcamento, "interesses": interesses})

    return roteiro_pronto


@app.route('/')
def home():
    """Página inicial que exibe o formulário."""
    return render_template('index.html')

# Rota para a página de resultados ("/gerar_roteiro")
@app.route('/gerar_roteiro', methods=['POST'])
def gerar():
    
    # Recebe os dados do formulário
    origem = request.form['origem']
    destino = request.form['destino']
    duracao = request.form['duracao']
    orcamento = request.form['orcamento']
    interesses = request.form['interesses']

    # Mostra uma mensagem no terminal
    print(f"A gerar roteiro de {origem} para {destino}...")

    # Função que gera o roteiro de viagem
    roteiro_final = gerar_roteiro(origem, destino, duracao, orcamento, interesses)

    #Remover marcações de código
    if "```html" in roteiro_final:
        roteiro_final = roteiro_final.replace("```html", "")
    if "```" in roteiro_final:
        roteiro_final = roteiro_final.replace("```", "")

    # Exibe o roteiro na página de resultados
    return render_template('roteiro.html', roteiro_gerado=roteiro_final, destino_titulo=destino)

if __name__ == '__main__':
    app.run()