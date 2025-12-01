import requests, json, os, time
from bs4 import BeautifulSoup


def extract_discography(address:str,ind=-1,auto=True):
    # extrai a discografia de um artista
    # passa por sua página principal e
    # extrai seus álbuns

    req = requests.get(address)
    webbed_site = BeautifulSoup(req.content,"html.parser")
    
    artist_name = address[8:].split(".")[0]
    print(f"Extraindo discografia {str(ind) if ind >= 0 else ""}:",artist_name)
    if not os.path.exists("artists/"+artist_name):
        os.mkdir("artists/"+artist_name)
    else:
        print(f"{artist_name} já teve discografia analisada. Verificando.")
    
    global disco_number_total # número de álbuns extraídos, pode passar um pouco
    grid = webbed_site.find("ol",{"id":"music-grid"})
    
    # caso especial em que a página de um artista
    # redireciona ao seu último/único álbum
    # tenta a página dedicada '/music', ou então aceita
    if not grid:
        req = requests.get(address.split("?")[0]+"/music")
        webbed_site = BeautifulSoup(req.content,"html.parser")
        grid = webbed_site.find("ol",{"id":"music-grid"})
    if not grid:
        print(f"Erro: não pôde extrair de {address}. Tentando diretamente.")
        extract_album(webbed_site,("artists/" if auto else "")+artist_name,disco_number_total)
        return
    all_albums = grid.find_all("a")

    for album in all_albums:
        next_address = album.attrs["href"]
        if next_address[:8] != "https://":
            next_address = "https://"+address[8:].split("/")[0].split("?")[0] + next_address
        album_name :str = next_address.rsplit("/",1)[-1]
        album_name.replace("/","|")
        if os.path.exists(os.path.join(os.path.curdir,"artists",artist_name,album_name+".json")):
            print(f"Álbum {next_address.rsplit("/",1)[-1]} já analisado. Ignorando.")
            continue

        start_time = time.time() # intervalo mínimo

        next_page = requests.get(next_address)
        next_content = next_page.content
        next_site = BeautifulSoup(next_content,"html.parser")
        extract_album(next_site,("artists/" if auto else "")+artist_name,disco_number_total)
        
        disco_number_total += 1

        end_time = time.time() # intervalo mínimo
        if end_time - start_time < 0.75:
            time.sleep(0.75+start_time-end_time)


def extract_album(parsed_html:BeautifulSoup,resulting_file,number,include_artist=False):
    # extrai informação de um álbum a partir de sua página

    forbidden_json = parsed_html.find("script",{"type":"application/ld+json"})
    if forbidden_json:
        extracted = album_from_json(forbidden_json,number)
    else:
        # caso haja layout customizado. atualmente não implementado
        table = parsed_html.find("ol",{"class":["editable-grid","music-grid","columns-4","public"]})
        if not table:
            print("layout não reconhecido. abortando.")
            return
        extracted = album_from_page(table)
    album_name :str = extracted["URL"].rsplit("/",1)[-1]
    album_name = album_name.replace("/","|")

    artist_name:str = extracted["URL"][8:].split(".",1)[0]
    artist_name = artist_name.lower()

    with open(resulting_file+"/"+((artist_name+":") if include_artist else "")+album_name+".json","w") as f:
        json.dump(extracted,f,indent=4,ensure_ascii=False)


def album_from_json(json_from_script,number):
    # extrai informações a partir do objeto javascript
    # uilizado pelo script que gera a página
    json_from_it = json_from_script.text
    actual_info :dict = json.loads(json_from_it)

    # o json que vamos salvar
    extracted = {}

    # informações escolhidas, algumas não garantidas de estar presentes:
    extracted["Álbum"] = actual_info["name"]
    extracted["URL"] = actual_info["@id"]
    extracted["Artista"] = actual_info["byArtist"]["name"]
    print(f"Extraindo álbum {number+1}:",actual_info["byArtist"]["name"],"-",actual_info["name"])
    extracted["Editora"] = actual_info["publisher"]["name"]
    extracted["Palavras Chave"] = actual_info["keywords"]

    # preço adquirido de forma diferente se for álbum ou faixa única
    raw_val = actual_info.get("albumRelease",None)
    if not raw_val: raw_val = actual_info["inAlbum"]["albumRelease"]
    if "offers" in raw_val[0]:
        raw_val = raw_val[0]["offers"]
        val = f"{raw_val["price"]:.2f}" if not raw_val["price"].is_integer() else int(raw_val["price"])
        extracted["Preço"] = f"{val} {raw_val["priceCurrency"]}" if raw_val["price"] else "Grátis"
    
    if "description" in actual_info:
        extracted["Descrição"] = actual_info["description"]
    if "creditText" in actual_info:
        extracted["Créditos"] = actual_info["creditText"]
    if "copyrightNotice" in actual_info:
        extracted["Direitos Autorais"] = actual_info["copyrightNotice"]
        
    try:
        extracted["Gravadora"] = actual_info["albumRelease"][0]["recordLabel"]["name"]
    except KeyError:
        pass

    try:
        tracklist = actual_info["track"]["itemListElement"]

        tracks = []
        for track in tracklist:
            info = track["item"]
            track_info = {}
            track_info["Número"] = track["position"]
            track_info["Título"] = info["name"]
            dur = actual_info.get("duration")
            if dur:
                track_info["Duração"] = \
                    (dur[1:3]+":" if dur[1:3] != "00" else "") + \
                    dur[4:6] + ":" + dur[7:9]
            track_info["URL"] = info["@id"]
            tracks.append(track_info)
        extracted["Faixas"] = tracks
    except KeyError:
        single = {}
        single["Número"] = 1
        single["Título"] = actual_info["name"]
        dur = actual_info.get("duration")
        if dur:
            single["Duração"] = \
                (dur[1:3]+":" if dur[1:3] != "00" else "") + \
                dur[4:6] + ":" + dur[7:9]
        single["URL"] = actual_info["@id"]
        extracted["Faixas"] = [single]
    return extracted


def album_from_page(html_table):
    # ver linha 67
    raise NotImplementedError


def snt_fp_scrape(raw_list:list,timestamp):
    # cria dicionário com informações disponíveis
    # na página de recomendações para gerar o arquivo
    # "overview" que simplifica os álbuns encontrados
    # no modo de busca "Álbuns"

    if not os.path.exists("featured/"+timestamp):
        os.mkdir("featured/"+timestamp)
    
    total = {}
    global disco_number_total
    for index,album in enumerate(raw_list):
        start_time = time.time() # intervalo mínimo
        sans = {}

        sans["Título"] = album.get("title")
        sans["URL Álbum"] = album.get("item_url")
        sans["Artista"] = album.get("band_name")
        sans["URL Artista"] = album.get("band_url")
        val = f"{album["price"]["amount"]*0.01:.2f}" if album["price"]["amount"] % 100 else album["price"]["amount"]
        sans["Preço"] = f"{val} {album["price"]["currency"]}" if album["price"]["amount"] else "Grátis"
        sans["Data Lançamento"] = album.get("release_date")

        total[index] = sans

        album_page = requests.get(album.get("item_url"))
        soup = BeautifulSoup(album_page.content,"html.parser")
        extract_album(soup,"featured/"+timestamp,disco_number_total,True)
        disco_number_total += 1

        end_time = time.time() # intervalo mínimo
        if end_time - start_time < 0.75:
            time.sleep(0.75+start_time-end_time)

    return total


def get_batch_disco(raw_list,iters):
    # busca a discografia de cada artista cujo álbum
    # está disponível na página de recomendaçẽos
    global disco_number_total
    for album in raw_list:
        if disco_number_total >= iters: break
        artist_url = album["band_url"]
        extract_discography(artist_url)


def scrape_first_page(genre:str="all",sorting:str="rand",mode:int=0,iters=60):
    total_results = []
    digital = {
        "category_id":1,
        "tag_norm_names":[genre],
        "geoname_id":0,
        "slice":sorting,
        "time_facet_id":None,
        "cursor":"*",
        "size":60,
        "include_result_types":["a","s"]
    }

    global disco_number_total
    disco_number_total = 0
    # modo 1: salva json com lista dos primeiros {iters} álbuns em destaque
    if not mode:
        if not os.path.exists("featured/"):
            os.mkdir("featured/")

        for _ in range(iters//60+(iters%60!=0)):
            webpage = requests.post("https://bandcamp.com/api/discover/1/discover_web",digital)
            featured = json.loads(webpage.content)
            total_results += featured["results"]

            time.sleep(0.5) 
            digital["cursor"] = featured["cursor"]
        timestamp = time.strftime("%Y%m%d%H%M",time.gmtime(time.time()))
        total = snt_fp_scrape(total_results[:iters],timestamp)
        fullname = f"{timestamp} ({genre},{sorting},{"Principais Artistas" if mode else "Principais Álbuns"})"
        with open("featured/"+fullname+".json","w") as f:
            json.dump(total,f,indent=4,ensure_ascii=False)
        print(f"\nInformações principais salva a {fullname}.json")
        print(f"Informações individuais salvas em {timestamp}/")
    # modo 2: salva pastas com info de cada álbum de um artista
    # cujo álbum estava na página de destaque
    else:
        if not os.path.exists("artists/"):
            os.mkdir("artists/")
        while disco_number_total < iters:
            webpage = requests.post("https://bandcamp.com/api/discover/1/discover_web",digital)
            featured = json.loads(webpage.content)
            total_results = featured["results"]

            time.sleep(0.5) 
            digital["cursor"] = featured["cursor"]
            get_batch_disco(total_results,iters)

if __name__  == "__main__":
    print("MODO MANUAL")
    print("Para ativar o scraper, rode o arquivo main.py")
    mode = input("Digite 0 para sair, 1 para extrair manualmente um álbum ou artista: ")
    if mode != "0":
        link = input("Insira o link: ")
        is_artist = link.find("/album/")
        if is_artist == -1:
            is_artist = link.find("/track/")
        if is_artist == -1:
            extract_discography(link,auto=False)
        else:
            req = requests.get(link)
            soup = BeautifulSoup(req.content)
            artist_name = link[8:].split(".")[0]
            extract_album(soup,artist_name,0,True)
