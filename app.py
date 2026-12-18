import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_gsheets import GSheetsConnection

# Configuração da página
st.set_page_config(page_title="Churrasco de Natal", page_icon="🎄")

# Conecta com a Planilha Google configurada nos Secrets
conn = st.connection("gsheets", type=GSheetsConnection)

# --- FUNÇÕES DE SUPORTE ---

def carregar_dados():
    df = conn.read(worksheet=0, ttl=0)
    return df.dropna(how="all")

def salvar_dados(df_atualizado):
    conn.update(worksheet=0, data=df_atualizado)

# --- INTERFACE PRINCIPAL ---

st.title("🥩 Churrasco de Natal - Noite de 24 🎄")
st.write("Fala pessoal! Vamos reunir a galera na véspera de Natal para comer bem e celebrar.")

st.divider()

st.subheader("📍 Informações e Logística")
st.info("""
* **Data:** 24 de Dezembro (Quinta-feira)
* **Horário:** A partir das 20:00h
* **Local:** Rua Major Mota, nº 5, Apartamento 1º Esq - Póvoa de Varzim
* **Como chegar:** [📍Abrir localização no Google Maps] https://maps.app.goo.gl/EDaSupitM6PT39Zw8


**Como vamos dividir os custos? Vote abaixo na sua preferência:**
1. **Vaquinha prévia (Valor fixo):** Estipulamos um valor por pessoa, juntamos o dinheiro antes e compramos o que der com o total arrecadado.
2. **Eu compro e rachamos:** Eu faço as compras completas de carne/bebida, apresento as notas fiscais e dividimos o valor total igualmente por quem for.
3. **Cada um por si (Kit Churrasco):** Cada convidado traz a sua própria carne e a sua própria bebida.
""")

st.divider()

# Formulário de Confirmação + Votação
st.subheader("🗳️ Confirme a presença e vote no formato")

# Verifica se este navegador já enviou uma resposta nesta sessão
if st.session_state.get("ja_votou", False):
    st.success("✅ Obrigado! A sua resposta e o seu voto já foram registados.")
    st.info("Caso precise alterar o seu voto, peça ao organizador para remover o registo anterior.")
else:
    with st.form("formulario_churrasco"):
        nome = st.text_input("Seu Nome e Sobrenome:")
        vai_ir = st.selectbox("Você vai comparecer?", ["Sim, com certeza!", "Talvez", "Infelizmente não poderei"])
        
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
            nome_limpo = nome.strip()
            
            if nome_limpo == "":
                st.error("⚠️ Por favor, digite o seu nome antes de enviar!")
            else:
                df_atual = carregar_dados()
                
                # Cria uma lista com todos os nomes já registados em letras minúsculas
                nomes_existentes = df_atual["Nome"].astype(str).str.strip().str.lower().tolist()
                
                # Verifica se o nome digitado já existe na planilha
                if nome_limpo.lower() in nomes_existentes:
                    st.warning(f"⚠️ O nome '{nome_limpo}' já consta na lista de votos! Cada pessoa pode votar apenas uma vez.")
                else:
                    nova_linha = pd.DataFrame([{
                        "Data_Hora": datetime.now().strftime("%d/%m %H:%M"),
                        "Nome": nome_limpo,
                        "Presenca": vai_ir,
                        "Opcao_Rateio": opcao_voto,
                        "Observacao": obs
                    }])
                    
                    df_atualizado = pd.concat([df_atual, nova_linha], ignore_index=True)
                    salvar_dados(df_atualizado)
                    
                    # Marca na memória do navegador que esta pessoa já votou
                    st.session_state["ja_votou"] = True
                    st.rerun()

st.divider()

# --- RESULTADOS E LISTA PÚBLICA DE VOTOS ---

st.subheader("📊 Resultado Parcial da Votação")
df_resultados = carregar_dados()

if not df_resultados.empty:
    df_validos = df_resultados[df_resultados["Presenca"] != "Infelizmente não poderei"]
    if not df_validos.empty:
        contagem_votos = df_validos["Opcao_Rateio"].value_counts()
        st.bar_chart(contagem_votos)
        
        total_confirmados = len(df_resultados[df_resultados["Presenca"] == "Sim, com certeza!"])
        st.write(f"**Total de confirmados ('Sim'):** {total_confirmados} pessoa(s)")
    else:
        st.write("Ainda não há votos válidos de participantes confirmados.")
        
    st.subheader("👥 Quem já respondeu e o que votou")
    df_publico = df_resultados[["Nome", "Presenca", "Opcao_Rateio"]].copy()
    df_publico.columns = ["Convidado", "Presença", "Opção Escolhida"]
    st.dataframe(df_publico, width="stretch", hide_index=True)
else:
    st.write("Nenhum voto registrado ainda. Seja o primeiro a responder acima!")

st.divider()

# --- ÁREA DO ORGANIZADOR ---

with st.expander("🔒 Área do Organizador (Acesso Restrito)"):
    senha_digitada = st.text_input("Digite a senha de administrador:", type="password")
    
    if senha_digitada == st.secrets["SENHA_ADMIN"]:
        st.success("Acesso liberado!")
        st.dataframe(df_resultados)
        
        csv_download = df_resultados.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Baixar Lista Completa (CSV)",
            data=csv_download,
            file_name="lista_churrasco_natal.csv",
            mime="text/csv"
        )
        
        st.divider()
        st.write("🗑️ **Remover um registro:**")
        if not df_resultados.empty:
            opcoes_apagar = [
                f"{idx} - {row['Nome']} ({row['Presenca']})" 
                for idx, row in df_resultados.iterrows()
            ]
            item_selecionado = st.selectbox("Selecione quem deseja remover:", opcoes_apagar)
            
            if st.button("Apagar Registro Selecionado"):
                indice_para_apagar = int(item_selecionado.split(" - ")[0])
                df_limpo = df_resultados.drop(indice_para_apagar)
                salvar_dados(df_limpo)
                st.success("Registro apagado da planilha!")
                st.rerun()
                
    elif senha_digitada != "":
        st.error("Senha incorreta.")
