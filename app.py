import streamlit as st
import pandas as pd
import os
from datetime import datetime

# Configuração da página
st.set_page_config(page_title="Churrasco de Natal", page_icon="🎄")

# Nomes dos ficheiros de armazenamento
ARQUIVO_DADOS = "dados_churrasco.csv"
ARQUIVO_SENHA = "senha_admin.txt"

# --- FUNÇÕES DE SUPORTE ---

def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        return pd.read_csv(ARQUIVO_DADOS)
    else:
        return pd.DataFrame(columns=["Data_Hora", "Nome", "Presenca", "Opcao_Rateio", "Observacao"])

def obter_senha_atual():
    if os.path.exists(ARQUIVO_SENHA):
        with open(ARQUIVO_SENHA, "r", encoding="utf-8") as f:
            return f.read().strip()
    else:
        return "natal2026"

def salvar_nova_senha(nova_senha):
    with open(ARQUIVO_SENHA, "w", encoding="utf-8") as f:
        f.write(nova_senha.strip())

# --- INTERFACE PRINCIPAL ---

st.title("🥩 Churrasco de Natal - Noite de 24 🎄")
st.write("Fala pessoal! Vamos reunir a galera na véspera de Natal para comer bem e celebrar.")

st.divider()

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
            df_atual = carregar_dados()
            nova_linha = pd.DataFrame([{
                "Data_Hora": datetime.now().strftime("%d/%m %H:%M"),
                "Nome": nome,
                "Presenca": vai_ir,
                "Opcao_Rateio": opcao_voto,
                "Observacao": obs
            }])
            
            df_atualizado = pd.concat([df_atual, nova_linha], ignore_index=True)
            df_atualizado.to_csv(ARQUIVO_DADOS, index=False)
            st.success(f"Boa, {nome}! Presença ('{vai_ir}') e voto registrados com sucesso!")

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
    
    # Filtra apenas as colunas que queremos mostrar publicamente
    df_publico = df_resultados[["Nome", "Presenca", "Opcao_Rateio"]].copy()
    
    # Renomeia as colunas para ficarem visualmente mais bonitas na tela
    df_publico.columns = ["Convidado", "Presença", "Opção Escolhida"]
    
    # Exibe a tabela ocupando a largura total (use_container_width) e sem os números de linha (hide_index)
    st.dataframe(df_publico, use_container_width=True, hide_index=True)
    
else:
    st.write("Nenhum voto registrado ainda. Seja o primeiro a responder acima!")

st.divider()

# --- ÁREA DO ORGANIZADOR (COM EXCLUSÃO DE REGISTROS E TROCA DE SENHA) ---

with st.expander("🔒 Área do Organizador (Acesso Restrito)"):
    senha_digitada = st.text_input("Digite a senha de administrador:", type="password")
    
    if senha_digitada == obter_senha_atual():
        st.success("Acesso liberado!")
        
        aba_lista, aba_config = st.tabs(["📋 Lista Completa (Admin)", "🔑 Alterar Senha"])
        
        with aba_lista:
            st.dataframe(df_resultados)
            
            csv_download = df_resultados.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Baixar Lista Completa (CSV)",
                data=csv_download,
                file_name="lista_churrasco_natal.csv",
                mime="text/csv"
            )
            
            st.divider()
            st.write("🗑️ **Remover um registro (ex: testes ou votos duplicados):**")
            
            if not df_resultados.empty:
                opcoes_apagar = [
                    f"{idx} - {row['Nome']} ({row['Presenca']})" 
                    for idx, row in df_resultados.iterrows()
                ]
                
                item_selecionado = st.selectbox("Selecione quem deseja remover:", opcoes_apagar)
                
                if st.button("Apagar Registro Selecionado"):
                    indice_para_apagar = int(item_selecionado.split(" - ")[0])
                    df_limpo = df_resultados.drop(indice_para_apagar)
                    df_limpo.to_csv(ARQUIVO_DADOS, index=False)
                    
                    st.success("Registro apagado! Atualizando a tabela...")
                    st.rerun()
            
        with aba_config:
            st.write("Defina uma nova senha de acesso para este painel:")
            with st.form("form_trocar_senha"):
                nova_senha = st.text_input("Nova senha:", type="password")
                confirma_senha = st.text_input("Confirme a nova senha:", type="password")
                btn_salvar_senha = st.form_submit_button("Salvar Nova Senha")
                
                if btn_salvar_senha:
                    if nova_senha.strip() == "":
                        st.error("A senha não pode ficar em branco.")
                    elif nova_senha != confirma_senha:
                        st.error("As senhas não coincidem. Tente novamente.")
                    else:
                        salvar_nova_senha(nova_senha)
                        st.success("✅ Senha alterada com sucesso! Use a nova senha no próximo acesso.")
                        
    elif senha_digitada != "":
        st.error("Senha incorreta.")
