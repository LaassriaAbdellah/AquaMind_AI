"""V10: question box for the assistant with controlled tools."""

import streamlit as st

EXAMPLES = ("Quel est l'état de la sécheresse ?", "Quelle était la prévision pour 2024-01 ?",
            "Comment le SPI est-il calibré ?")
LABELS = {"answered": "Réponse", "abstained": "Sans réponse", "refused": "Demande refusée"}


def assistant_view() -> None:
    st.title("Assistant")
    st.caption("Règles fixes, sans modèle de langage : il lit les chiffres calculés et la documentation, "
               "cite ses sources et ne pilote rien. Les formulations inhabituelles peuvent échouer.")
    try:
        from aquamind.agent.graph import ask
    except ImportError:
        st.info("Assistant non installé : pip install -r requirements-agent.txt")
        return
    st.caption("Exemples : " + " · ".join(EXAMPLES))
    question = st.text_input("Votre question", max_chars=500, key="question")
    if question:
        reply = ask(question)
        st.subheader(LABELS[reply["outcome"]])
        st.text(reply["answer"])  # plain text: document content is never rendered
        if reply["sources"]:
            st.markdown("**Sources**")
            st.text("\n".join(reply["sources"]))
