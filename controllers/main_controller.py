import json
import csv
import datetime
import os
from models.hel_agent import HELAgent
from models.ollama_agent import OllamaAgent

class MainController:
    def __init__(self):
        # Initialisation des agents selon la structure POO
        self.hel = HELAgent()       # Expert Sémantique (data.json)
        self.ollama = OllamaAgent() # Expert Langage (Ollama/Phi-3)

    def orchestrate(self, message, mode):

        # RUBRIQUE 1 : AGENT HEL (Données brutes et officielles)
        if mode == "hel":
            res = self.hel.ask(message)
            result = {
                "answer": res if res else "Donnée introuvable dans le référentiel HEL.",
                "agent": "IA HEL"
            }
        
        # RUBRIQUE 2 : AGENT OLLAMA (Intelligence pure, peut halluciner)
        elif mode == "ollama":
            # 1. On va quand même chercher l'info dans le JSON pour aider Ollama
            context = self.hel.ask(message)

            # 2. On lui envoie la question ET le contexte
            res = self.ollama.ask(query=message, context=context)

            result = {
                "answer": res,
                "agent": "IA Ollama"
            }
            
        # RUBRIQUE 3 : MODE ORCHESTREUR (Le cerveau hybride / RAG)
        else:
            # On cherche d'abord la vérité dans le JSON
            context = self.hel.ask(message)
            
            print("\n===== DEBUG ORCHESTREUR =====")
            print("QUESTION:", message)
            print("CONTEXT:", context)

            if (
            context
            and "Je ne trouve pas" not in context
            and len(context) > 40   # évite réponses trop faibles
             ):
                
                try:

                # Si on a trouvé une info, on demande à Ollama de la reformuler proprement
                # C'est ici que tu gagnes les points "Niveau 3"

                    #context = context

                    res = self.ollama.ask(
                    query=message,
                    context=context   
                    )

                    if "Erreur" in res or "temps" in res:
                        print("⚠️ Ollama fallback")
                        res = context

                    result = {
                    "answer": res, 
                    "agent": "Agent Orchestreur(RAG Hybride)"}
                
                except Exception as e:
                    print("ERREUR OLLAMA:", e)

                    result = {
                    "answer": context,  # fallback HEL direct
                    "agent": "Orchestreur (Fallback HEL)"
                    }

            else:
                try:
                # Si l'expert HEL ne sait pas, Ollama tente une réponse générale
                    res = self.ollama.ask(message)

                    result = {
                       "answer": res, 
                       "agent": "Agent Orchestreur (Secours LLM)"}
                
                except Exception:
                    result = {
                       "answer": "Aucune information disponible.",
                       "agent": "Orchestreur (Erreur)"
                       }
                    
        # Sauvegarde automatique pour le tableau de bord Admin
        self.save_log(message, mode, result['agent'])
        return result

    def save_log(self, message, mode, agent):
        """
        Alimente le fichier CSV pour la rubrique Admin.
        """
        if not os.path.exists('data'):
            os.makedirs('data')
            
        file_path = 'data/logs.csv'
        file_exists = os.path.isfile(file_path)
        
        try:
            with open(file_path, 'a', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                # Ajout de l'en-tête si le fichier vient d'être créé
                if not file_exists:
                    writer.writerow(["Date", "Question", "Mode", "Agent_Utilise"])
                
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                writer.writerow([timestamp, message, mode, agent])
        except Exception as e:
            print(f"DEBUG ADMIN: Erreur log CSV -> {e}")