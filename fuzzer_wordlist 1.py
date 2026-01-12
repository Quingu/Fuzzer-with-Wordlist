import requests
import sys
import argparse
import urllib3
from colorama import Fore, Style, init

init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fuzz_with_wordlist(url, wordlist_path):
    print(f"{Fore.CYAN}[*] Alvo: {Style.BRIGHT}{url}")
    print(f"{Fore.CYAN}[*] Usando Wordlist: {wordlist_path}")
    
    try:
        with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            words = f.read().splitlines()
    except FileNotFoundError:
        print(f"{Fore.RED}[!] Erro: Arquivo de wordlist não encontrado: {wordlist_path}")
        sys.exit()

    print(f"{Fore.YELLOW}[*] Carregadas {len(words)} palavras. Isso pode demorar...")
    print(f"{Fore.WHITE}Pressione CTRL+C para parar.\n")

    headers = {'User-Agent': 'Mozilla/5.0 (BugBounty_Tool/2.0)'}

    for word in words:
        if not word.strip() or word.startswith('#'): continue
        
        # Monta a URL (ex: https://site.com/admin)
        target = f"{url.rstrip('/')}/{word.strip('/')}"
        
        try:
            r = requests.get(target, headers=headers, timeout=5, verify=False, allow_redirects=False)
            
            # Filtra o que interessa
            if r.status_code == 200:
                print(f"{Fore.GREEN}[+] 200 OK: /{word}  -> {len(r.content)} bytes")
            elif r.status_code == 403:
                print(f"{Fore.MAGENTA}[!] 403 FORBIDDEN: /{word}")
            elif r.status_code in [301, 302]:
                print(f"{Fore.YELLOW}[>] {r.status_code} REDIRECT: /{word} -> {r.headers.get('Location')}")
            # Ignoramos 404 para não poluir a tela

        except KeyboardInterrupt:
            print("\n[!] Parando...")
            sys.exit()
        except:
            pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-u", "--url", required=True, help="URL Alvo")
    parser.add_argument("-w", "--wordlist", required=True, help="Caminho do arquivo de wordlist")
    
    args = parser.parse_args()
    
    fuzz_with_wordlist(args.url, args.wordlist)
