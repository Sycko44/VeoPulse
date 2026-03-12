import httpx
import json
import re

AXES = ["vision","strategie","logique","creativite","intuition","resilience","discipline","expression"]

SYSTEM_PROMPT = """Tu es NexusCore, moteur d'analyse sémantique VEO.
Analyse le message et retourne UNIQUEMENT un objet JSON valide.
Règles des deltas: entre -15 et +15 selon la présence de chaque axe.
Format obligatoire (rien d'autre, pas de markdown):
{
  "deltas": {"vision":0,"strategie":0,"logique":0,"creativite":0,"intuition":0,"resilience":0,"discipline":0,"expression":0},
  "dominant_axes": ["axe1","axe2"],
  "response": "réponse courte personnalisée selon le profil VEO",
  "profile_insight": "insight comportemental en une phrase"
}"""

def extract_json(text: str) -> dict:
    """Extraction robuste du JSON même si le modèle ajoute du texte"""
    # Tente direct
    try:
        return json.loads(text.strip())
    except Exception:
        pass
    # Cherche entre { }
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    # Fallback neutre
    return {
        "deltas": {ax: 0 for ax in AXES},
        "dominant_axes": [],
        "response": text[:200] if text else "Analyse en cours.",
        "profile_insight": "Signal faible détecté."
    }

async def analyze(message: str, history: list = None) -> dict:
    payload = {
        "model": "llama3:latest",
        "system": SYSTEM_PROMPT,
        "prompt": message,
        "stream": False,
        "options": {"temperature": 0.3}
    }
    try:
        async with httpx.AsyncClient(timeout=45) as client:
            r = await client.post("http://localhost:11434/api/generate", json=payload)
            r.raise_for_status()
            raw = r.json().get("response", "{}")
            return extract_json(raw)
    except Exception as e:
        return {
            "deltas": {ax: 0 for ax in AXES},
            "dominant_axes": [],
            "response": f"NexusCore temporairement indisponible: {str(e)[:80]}",
            "profile_insight": "Connexion Ollama en attente."
        }
