import streamlit as st # type: ignore
from rag import repondre # On importe ta fonction !

# Configuration de la page
st.set_page_config(page_title="RAG Codeurs en Seine", page_icon="🤖")
st.title("🤖 Assistant Codeurs en Seine 2026")
st.markdown("Posez une question sur l'événement (programme, lieu, inscription...).")

# Initialiser l'historique de chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Afficher l'historique
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "url" in message and message["url"]:
            st.caption(f"Source : {message['url']}")

# Zone de saisie
if question := st.chat_input("Votre question ici..."):
    # Afficher la question de l'utilisateur
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Afficher la réponse du RAG
    with st.chat_message("assistant"):
        with st.spinner("Recherche dans les pages..."):
            # Appel à ton RAG
            resultat = repondre(question)
            
            # Affichage
            st.markdown(resultat["reponse"])
            if resultat["url"]:
                st.caption(f"🔗 Source : [{resultat['url']}]({resultat['url']})")
            
            # Sauvegarde dans l'historique
            st.session_state.messages.append({
                "role": "assistant", 
                "content": resultat["reponse"],
                "url": resultat["url"]
            })