from typing import Dict
from urllib.request import urlopen
from bs4 import BeautifulSoup
import json, os
from pprint import pprint

def lookup(vendor: str ,term: str):# -> Dict[str, Dict[str, str]]: # name: [sku, link, image_link, step_link]
    #if vendor == "REV Robotics":
    #    return revLookup(term)
    if vendor == "GoBilda":
        return goBilda_lookup(term)
    
    
    return {'':{'':''}}

def goBilda_lookup(term: str) -> Dict[str, Dict[str, str]]: # name: [sku, link, image_link, step_link]
    url = f"https://searchserverapi1.com/getresults?api_key=4M8k1A2N6C&q={term.replace(" ", "%20")}&sortBy=relevance&sortOrder=desc&restrictBy[availability_description]=!Discontinued&startIndex=0&maxResults=50&items=true&pages=true&categories=true&suggestions=false&queryCorrection=false&suggestionsMaxResults=0&pageStartIndex=0&pagesMaxResults=20&categoryStartIndex=0&categoriesMaxResults=20&facets=true&facetsShowUnavailableOptions=false&recentlyViewedProducts=&recentlyAddedToCartProducts=&recentlyPurchasedProducts=&ResultsTitleStrings=2&ResultsDescriptionStrings=0&tab=products&CustomerGroupId=2&timeZoneName=America%2FChicago&output=json"
    rawResults = json.loads(urlopen(url).read().decode("utf-8"))["items"]
    results = {}
    for res in rawResults:
        if "rd" not in res['product_code']:
            results[res['title']] = {
                'sku': res['product_code'],
                'link': res['link'],
                'image_link': res['image_link'],
                'step_link': f"https://www.gobilda.com/content/step_files/{res['product_code']}.zip"
            }
    return results
    
#def revLookup(term: str):# -> Dict[str, Dict[str, str]]: # name: [sku, link, image_link]:
    #url = f"https://www.revrobotics.com/search.php?search_query={term.replace(" ", "%20")}&section=product"
    #soup = BeautifulSoup(urlopen(url).read().decode("utf-8"), "html.parser")
    #try:
    #    print(soup.find("ul", class_="productGrid").find_all("li", class_="product _border")[0])
    #except IndexError:
    #    return {}
    #urls = []
    #for res in soup.find("ul", class_="productGrid").find_all("li", class_="product _border"):
    #    urls.append(res.find("h3", class_="card-title").find("a")['href'])
    
    #print(urls)

    #steps = []
    #for tempurl in urls:
    #    tempsoup = BeautifulSoup(urlopen(tempurl).read().decode("utf-8"), "html.parser")
    #    print(tempurl)
    #    steps += [a['href'] for a in tempsoup.find_all("a",  href = lambda x: x is not None and "https://revrobotics.com/content/cad/" in x)]
    #    if len(steps) >= 10:
    #        break
        
    #print(steps)
    
if __name__ == "__main__":
    #lookup(input(), input())
    print(f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}\\searchPalette\\resources\\html\\palette.html')
    print(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'html', 'palette.html').replace('\\','/'))
    print(os.path.exists(f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}\\searchPalette\\resources\\html\\palette.html'))
    #goBildaLookup("GripForce Gecko")
    #revLookup("vortex shaft")