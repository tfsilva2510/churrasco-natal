import streamlit as st
import pandas as pd # Biblioteca padrão para manipular tabelas e dados
import os # Biblioteca para interagir com o sistema operacional (verificar se ficheiros existem)
from datetime import datetime

# Configuração da página
st.set_page_config(page_title="Churrasco de Natal", page_icon="🎄")

# Nome do ficheiro onde vamos guardar os dados (formato CSV = planilha separada por vírgulas)
ARQUIVO_DADOS = "dados_churrasco.csv"

# Função para carregar os dados existentes ou criar uma tabela vazia se for o primeiro acesso
def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        return pd.read_csv(ARQUIVO_DADOS)
    else:
        # Cria uma tabela vazia com as colunas definidas
        return pd.DataFrame(columns=["Data_Hora", "Nome", "Presenca", "Opcao_Rateio", "Observacao"])

# Cabeçalho
st.title("🥩 Churrasco de Natal - Noite de 24 🎄")
st.write("Fala pessoal! Vamos reunir a galera na véspera de Natal para comer bem e celebrar.")

st.divider()

# Informações do Evento + Explicação da Votação
st.subheader("📍 Informações e Logística")
st.info("""
* **Data:** 24 de Dezembro
* **Horário:** A partir das 20:00h
* **Local:** Minha casa (Póvoa de Varzim)

**Como vamos dividir os custos? Vote abaixo na sua preferência:**
1. **Vaquinha prévia (Valor fixo):** Estipulamos um valor por pessoa, juntamos o dinheiro antes e compramos o que der com o total arrecadado.
2. **Eu compro e rachamos:** Eu faço as compras completas de carne/bebida, apresento as notas fiscais e dividimos o valor total igualmente por quem for.
3. **Cada um por si (Kit Churrasco):** Cada convidado traz a sua própria carne e a sua própria bebida.
""")

st.divider()

# Formulário de Confirmação + Votação
st.subheader("🗳️ Confirme a presença e vote no formato")

with st.form("formulario_churrasco"):
    nome = st.text_input("Seu Nome:")
    
    vai_ir = st.selectbox("Você vai comparecer?", ["Sim, com certeza!", "Talvez", "Infelizmente não poderei"])
    
    # st.radio cria botões de escolha única (ideal para votações)
    opcao_voto = st.radio(
        "Qual formato você prefere para a comida e bebida?",
        [
            "1. Vaquinha prévia (valor fixo estipulado)",
            "2. Você compra tudo e dividimos a conta depois",
            "3. Cada um leva o seu Kit (Carne + Bebida)"
        ]
    )
    
    obs = st.text_input("Alguma sugestão de valor para a vaquinha ou observação? (Opcional)")
    
    enviado = st.form_submit_button("Enviar Resposta e Voto")

    if enviado:
        if nome.strip() == "":
            st.error("⚠️ Por favor, digite o seu nome antes de enviar!")
        else:
            # 1. Carrega a tabela atual
            df_atual = carregar_dados()
            
            # 2. Cria uma nova linha com os dados preenchidos agora
            nova_linha = pd.DataFrame([{
                "Data_Hora": datetime.now().strftime("%d/%m %H:%M"),
                "Nome": nome,
                "Presenca": vai_ir,
                "Opcao_Rateio": opcao_voto,
                "Observacao": obs
            }])
            
            # 3. Junta a tabela antiga com a nova linha (pd.concat) e salva no ficheiro CSV
            df_atualizado = pd.concat([df_atual, nova_linha], ignore_index=True)
            df_atualizado.to_csv(ARQUIVO_DADOS, index=False)
            
            st.success(f"Boa, {nome}! Presença ('{vai_ir}') e voto registrados com sucesso!")

st.divider()

# Seção de Resultados em Tempo Real
st.subheader("📊 Resultado Parcial da Votação")

# Carrega os dados atualizados para exibir na tela
df_resultados = carregar_dados()

# Verifica se a tabela não está vazia
if not df_resultados.empty:
    # Filtra apenas quem marcou "Sim" ou "Talvez" para não contar voto de quem não vai
    df_validos = df_resultados[df_resultados["Presenca"] != "Infelizmente não poderei"]
    
    if not df_validos.empty:
        # Conta quantos votos cada opção recebeu
        contagem_votos = df_validos["Opcao_Rateio"].value_counts()
        
        # Cria um gráfico de barras automático com a contagem
        st.bar_chart(contagem_votos)
        
        # Mostra quantas pessoas já confirmaram presença
        total_confirmados = len(df_resultados[df_resultados["Presenca"] == "Sim, com certeza!"])
        st.write(f"**Total de confirmados ('Sim'):** {total_confirmados} pessoa(s)")
    else:
        st.write("Ainda não há votos válidos de participantes confirmados.")
else:
    st.write("Nenhum voto registrado ainda. Seja o primeiro a responder acima!")
