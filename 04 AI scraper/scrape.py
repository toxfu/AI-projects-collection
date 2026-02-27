import requests
from bs4 import BeautifulSoup

def return_text(url_to_scrape):
    try:
        # Configura headers para evitar bloqueos
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Realiza la petición HTTP
        response = requests.get(url_to_scrape, headers=headers, timeout=30)
        response.raise_for_status()  # Lanza una excepción si hay error HTTP
        
        # Crea el objeto BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Elimina scripts y estilos que no queremos
        for script in soup(["script", "style", "meta", "noscript"]):
            script.decompose()
            
        # Obtiene todo el texto
        text = soup.get_text()
        
        # Limpia el texto
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
        
    except requests.RequestException as e:
        print(f"Error al obtener la página: {str(e)}")
        return ""
    except Exception as e:
        print(f"Error inesperado: {str(e)}")
        return ""