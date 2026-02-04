from fastapi import FastAPI, Query
import requests
from typing import List, Optional, Any

app = FastAPI(title="Madagascar Bacc Results Scraper")

# Configuration des APIs par province
PROVINCE_APIS = {
    "antsiranana": "https://diego-api.bacc.digital.gov.mg/api/search",
    "mahajanga": "https://mahajanga-api.bacc.digital.gov.mg/api/search",
    "toliara": "https://toliara-api.bacc.digital.gov.mg/api/search",
    "toamasina": "https://toamasina-api.bacc.digital.gov.mg/api/search",
    "fianarantsoa": "https://fianarantsoa-api.bacc.digital.gov.mg/api/search",
    "antananarivo": "https://antananarivo-api.bacc.digital.gov.mg/api/search"
}

# Clé API statique trouvée lors de l'analyse
API_KEY = "386d6ff3cba30a4f92f02e67e3a5ed22"

@app.get("/recherche")
async def recherche_bacc(
    bacc: str = Query(..., description="Nom de l'élève à rechercher"),
    province: str = Query(..., description="Province de recherche")
):
    """
    Recherche les résultats du baccalauréat pour un élève donné dans une province spécifique.
    Exemple: /recherche?bacc=Miora&province=Antsiranana
    """
    province_key = province.lower()
    
    if province_key not in PROVINCE_APIS:
        return {
            "error": f"Province '{province}' non supportée. Provinces disponibles: {', '.join(PROVINCE_APIS.keys())}"
        }
    
    api_url = PROVINCE_APIS[province_key]
    params = {
        "nom": bacc,
        "key": API_KEY
    }
    
    try:
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # L'API renvoie {"status": "OK", "data": [...]}
        # On extrait directement la liste 'data'
        results = []
        if isinstance(data, dict):
            results = data.get("data", [])
            
        return {
            "query": {"bacc": bacc, "province": province},
            "results_count": len(results),
            "results": results
        }
    except requests.RequestException as e:
        return {"error": f"Erreur lors de la requête à l'API: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
