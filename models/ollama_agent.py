import requests
from models.base_agent import BaseAgent

class OllamaAgent(BaseAgent):
    def __init__(self):
        super().__init__("Assistant Ollama")
        self.url = "http://localhost:11434/api/generate"

    def ask(self, query, context=""):


        # ÉTAPE 1 : Nettoyage et vérification du contexte pour le switch de mode
        has_context = context and len(context.strip()) > 0

        # ÉTAPE 2 : Création du prompt adapté
        if has_context:
            # MODE STRICT : Réponse basée uniquement sur le JSON (RAG)
            full_prompt = f"""
            Tu es l'assistant officiel de la Haute École de Liège (HEL). 
            Contexte :
            {context}
            
            Question de l'utilisateur :
            {query}
            
            Consignes :
                - Réponds naturellement et directement à l'étudiant.
                - Ne parle JAMAIS de JSON, de contexte, de base de données ou de documents internes.
                - Ne dis jamais "je ne trouve pas dans le JSON" ou ne parle jamais du JSon dans tes reponses
                - Utilise les informations fournies pour construire une réponse claire et complète.
                - Si l'information n'est pas présente, réponds avec tes connaissances générales de manière naturelle.
                - Réponse en français.
                - Réponse détaillée et pédagogique.
            """
        else:
            # MODE AUTONOME : Culture générale informatique
            full_prompt = f"""
            Tu es un assistant pédagogique expert et autonome pour les étudiants en Informatique de la HEL.
            On te pose une question de culture générale informatique, de programmation, de réseaux ou d'électronique.
            
            Question de l'étudiant :
            {query}
            
            Consignes :
            Déploie tes connaissances pour expliquer le concept de manière claire, technique et pédagogique.
            Réponse claire en français :.
            """
        
        payload = {
            "model": "qwen2.5:3b",
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "num_thread": 4,
                "num_predict": 400,
                "temperature": 0.3, # On baisse la température pour rester factuel
            }
        }
        try:
            print("===== OLLAMA DEBUG =====")
            print("QUERY:", query)
            print("CONTEXT:", context)

            response = requests.post(self.url, json=payload, timeout=180)

            print(response.status_code)
            print(response.text)

            if response.status_code != 200:
              return "Erreur: le modèle Ollama ne répond pas correctement."


            data = response.json()
            return data.get('response', "Réponse vide du modèle.")

        except requests.exceptions.Timeout:
             return "Le modèle met trop de temps à répondre."

        except Exception as e:
             return f"Erreur technique Ollama: {str(e)}"
