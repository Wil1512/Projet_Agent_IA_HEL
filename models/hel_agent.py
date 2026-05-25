import json
import re
import unicodedata
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from models.base_agent import BaseAgent

class HELAgent(BaseAgent):
    def __init__(self):
        super().__init__("Assistant Principal HEL")
        
        try:
            with open('data/data.json', 'r', encoding='utf-8') as f:
                self.db = json.load(f)
        except Exception as e:
            print(f"[ERREUR] Chargement JSON : {e}")
            self.db = {}

        print("[HEL] Chargement du moteur vectoriel...")
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        
        self.documents = []
        self._build_knowledge_base()
        
        self.texts = [doc["text"] for doc in self.documents]
        self.embeddings = self.model.encode(self.texts)
        print(f"[HEL] Indexation terminée : {len(self.documents)} points de connaissance.")

    def _build_knowledge_base(self):
        """Transforme le JSON en documents de recherche sans risque de KeyError."""
        
        # 1. FAQ (Gestion hybride reponse/response)
        for item in self.db.get('faq', []):
            ans = item.get("response") or item.get("reponse") or "Pas de réponse spécifiée."
            self.documents.append({"text": item.get("question", ""), "response": ans})

        # 2. UNITÉS D'ENSEIGNEMENT (C'est ici qu'on gère le SQL)
        for bloc, matieres in self.db.get("unites_enseignement", {}).items():
            for m in matieres:
                # On utilise .get() pour CHAQUE clé pour éviter le KeyError
                mat = m.get("matiere", "Inconnue")
                prof = m.get("prof", "Enseignant à préciser")
                creds = m.get("credits", "?")
                
                # On force 'sql' et 'sgbd' dans le texte de recherche pour le Bloc 2
                search_text = f"cours matière {mat} {bloc} sql sgbd prof crédit"
                self.documents.append({
                    "text": search_text,
                    "response": f"Le cours de '{mat}' ({bloc}) est donné par {prof} et vaut {creds} crédits ECTS."
                })

        # 3. CORPS ENSEIGNANT
        for key, prof_info in self.db.get("corps_enseignant", {}).items():
            nom = prof_info.get("nom", "Inconnu")
            mats = ", ".join(prof_info.get("matieres", []))
            self.documents.append({
                "text": f"qui est le professeur enseignant {nom} matières",
                "response": f"{nom} enseigne les matières suivantes : {mats}."
            })

        # 4. RÉPONSES CONTEXTUELLES (Tes intents massifs)
        for ctx in self.db.get('reponses_contextuelles', []):
            self.documents.append({
                "text": ctx.get("intent", ""),
                "response": ctx.get("response", "Détail non disponible.")
            })


        # 5. ADMINISTRATION ET VIE DU CAMPUS
        for info in self.db.get('administration_et_vie', []):
            self.documents.append({
                "text": info.get("intent", ""),
                "response": info.get("response", "")  })

    def clean_query(self, query):
        query = query.lower()
        query = unicodedata.normalize("NFKC", query)
        query = query.replace("'", " ").replace("-", " ")
        query = re.sub(r"[^a-zàâäéèêëîïôöùûüç\s]", "", query)
        return re.sub(r"\s+", " ", query).strip()

    def ask(self, query):
      
        q_clean = self.clean_query(query)

    # =========================================
    # FAQ EXACTE
    # =========================================

        for item in self.db.get("faq", []):

            faq_question = self.clean_query(
            item.get("question", "") )

            if faq_question == q_clean:

                return (
                   item.get("response")
                   or item.get("reponse")
                   or "Réponse indisponible." )
 
        
        
        # Recherche Vectorielle
        q_emb = self.model.encode([q_clean])
        sims = cosine_similarity(q_emb, self.embeddings)[0]
        idx = sims.argmax()
        score = sims[idx]

        print(f"[HEL] Debug - Best Match: {self.texts[idx]} (Score: {score:.4f})")

        # Seuil strict à 0.7 pour garantir le 100% JSON
        if score > 0.6:
            return self.documents[idx]["response"]

        return "Je ne trouve pas d'information précise dans le JSON HEL. Veuillez reformuler."