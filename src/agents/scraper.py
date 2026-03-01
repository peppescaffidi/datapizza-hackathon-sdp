import aiohttp
from typing import Optional, List
from urllib.parse import urljoin
from lxml import html as lxml_html
from datapizza.agents import Agent
from datapizza.tools import Tool
from pydantic import BaseModel, Field
from src.core.config import llm_client
from src.utils.logging_setup import log
from enum import Enum


async def fetch_html(url: str) -> Optional[str]:
    """
    Scarica il contenuto HTML di una pagina web.
    
    Args:
        url: L'URL della pagina da scaricare
        
    Returns:
        Il contenuto HTML della pagina come stringa, o None in caso di errore
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                response.raise_for_status()
                return await response.text()
    except aiohttp.ClientError as e:
        print(f"Errore durante il download di {url}: {e}")
        return None
    except Exception as e:
        print(f"Errore inaspettato: {e}")
        return None


async def fetch_news_page() -> Optional[str]:
    """
    Scarica il contenuto HTML della pagina news di hackablog.
    
    Returns:
        Il contenuto HTML della pagina, o None in caso di errore
    """
    url = "https://hackablog.datapizza.tech/tag/news/"
    return await fetch_html(url)


def extract_first_article_href(html_content: str) -> Optional[str]:
    """
    Estrae l'attributo href dal primo article nella pagina HTML.
    
    Args:
        html_content: Il contenuto HTML della pagina
        
    Returns:
        L'URL del primo article, o None se non trovato
    """
    try:
        tree = lxml_html.fromstring(html_content)
        
        # Trova il primo article
        articles = tree.xpath('//article')
        if not articles:
            print("Nessun article trovato nella pagina")
            return None
        
        first_article = articles[0]
        
        # Cerca il primo link con href nell'article
        links = first_article.xpath('.//a[@href]')
        if not links:
            print("Nessun link trovato nel primo article")
            return None
        
        href = links[0].get('href')
        return href
        
    except Exception as e:
        print(f"Errore durante l'estrazione dell'href: {e}")
        return None


async def get_first_news_article_url() -> Optional[str]:
    """
    Scarica la pagina news e restituisce l'URL del primo article.
    
    Returns:
        L'URL del primo article, o None in caso di errore
    """
    html_content = await fetch_news_page()
    if html_content is None:
        return None
    
    return extract_first_article_href(html_content)


# ── Tool per l'agente ──

BASE_URL = "https://hackablog.datapizza.tech"

class Archetype(str, Enum):
    ASTROBARONE = "astrobarone"
    SAGGIO = "saggio"
    ESPLORATORE = "esploratore"
    FAMIGLIA = "famiglia"

class Affluence(int, Enum):
    UNKNOWN = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class NewsArticle(BaseModel):
    archetype: Archetype = Field(..., description="Tipo di archetipico a cui è rivolto l'articolo (es. astrobarone, saggio, esploratore, famiglia)")
    affluence: Affluence = Field(..., description="Affluenza di clientela attesa (unknown, low, medium, high)")
    ingredients: List[str] = Field(..., description="Lista di ingredienti o ingrediente che nella news viene menzionato come di tendenza.")


async def fetch_article_html() -> str:
    """
    Scarica il contenuto HTML del primo article dalla pagina news.
    Il tool estrae automaticamente l'href del primo article dalla pagina
    e lo combina con la base URL per scaricare il contenuto completo dell'articolo.
    
    Returns:
        Un messaggio con l'URL e il contenuto dell'article scaricato
    """
    # Step 1: scarica la pagina news
    news_html = await fetch_news_page()
    if news_html is None:
        return "Errore: impossibile scaricare la pagina news"
    
    # Step 2: estrai href del primo article
    article_href = extract_first_article_href(news_html)
    if article_href is None:
        return "Errore: nessun article trovato nella pagina news"
    
    # Step 3: combina base URL + href per ottenere URL completo
    full_url = urljoin(BASE_URL, article_href)
    
    log("SCRAPER", f"Trovato article href: {article_href}")
    log("SCRAPER", f"URL completo article: {full_url}")
    
    # Step 4: scarica l'HTML dell'article
    article_html = await fetch_html(full_url)
    if article_html is None:
        return f"Errore: impossibile scaricare l'article da {full_url}"
    
    return f"HTML dell'article scaricato con successo da: {full_url}\n\nContenuto:\n{article_html}"


# Crea il tool wrappando la funzione
fetch_article_tool = Tool(
    func=fetch_article_html,
    name="fetch_article_html",
    description=(
        "Scarica il contenuto HTML del primo article dalla pagina news. "
        "Il tool estrae automaticamente l'href del primo article dalla pagina "
        "e lo combina con la base URL per scaricare il contenuto completo dell'articolo."
    ),
)


# ── Agente Scraper ──

def create_scraper_agent() -> Agent:
    """Crea l'agente scraper con il tool di fetch HTML."""
    
    system_prompt = """
Sei un agente specializzato nello scraping di contenuti web di un sito di news galattiche.
Il tuo compito è navigare la pagina news, che ti è stata fornita dal tool 'fetch_article_tool'.

Sulla base del contenuto, restituisci un oggetto NewsArticle con i seguenti campi:
- archetype: Tipo di archetipico a cui è rivolto l'articolo (es. astrobarone, saggio, esploratore, famiglia)
- affluence: Affluenza di clientela attesa (unknown, low, medium, high)
- ingredients: Lista di ingredienti o ingrediente che nella news viene menzionato come di tendenza.

Gli archetipi sono:
- **Esploratore Galattico**
    
    Viaggiatore instancabile, sempre di passaggio tra un wormhole e l’altro.
    
    - ha **poco tempo**
    - ha **poco budget**
    - la qualità non è una priorità, purché sia commestibile
    
    **Cosa premia:** piatti semplici, economici e rapidissimi.
    
- ** Astrobarone**
    
    Magnate interstellare, mercante di stelle o signore di una cintura di asteroidi.
    
    - ha **pochissimo tempo**
    - pretende **buoni piatti**
    - **guarda poco al prezzo**
    
    **Cosa premia:** qualità, rapidità e un menu che comunichi status e prestigio.
    
- ** Saggi del Cosmo**
    
    Entità contemplative, studiosi del gusto e del tempo, membri di ordini antichi.
    
    - cercano **ottimi piatti**
    - hanno **tempo da perdere**
    - badano poco al prezzo
    
    **Cosa premia:** ricette prestigiose, ingredienti rari, coerenza narrativa e culturale.
    
- ** Famiglie Orbitali**
    
    Nuclei familiari evoluti delle grandi colonie spaziali.
    
    - hanno **molto tempo**
    - osservano **prezzo e qualità**
    
    **Cosa premia:** equilibrio tra costo e valore, piatti curati ma accessibili, menu ben progettato.

Esempio di contenuto:    

```html
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Nuova Regola del Cosmo: vince il miglior prestigio/prezzo</title>
    <link rel="stylesheet" href="https://hackablog.datapizza.tech/assets/built/screen.css?v=f90d9e0803">

    <link rel="canonical" href="https://hackablog.datapizza.tech/nuova-regola-del-cosmo-vince-il-miglior-prestigio-prezzo/">
    <meta name="referrer" content="no-referrer-when-downgrade">
    
    <meta property="og:site_name" content="Cronache del Cosmo">
    <meta property="og:type" content="article">
    <meta property="og:title" content="Nuova Regola del Cosmo: vince il miglior prestigio/prezzo">
    <meta property="og:description" content="Si racconta che tutto sia iniziato sulla tratta commerciale tra Vega e Altair, quando una tempesta ionica ha rallentato i convogli e reso piu costosi ingredienti e trasporti. Per settimane, le cucine del Multiverso hanno mantenuto prezzi alti senza aumentare davvero il prestigio dei piatti, e i clienti hanno iniziato">
    <meta property="og:url" content="https://hackablog.datapizza.tech/nuova-regola-del-cosmo-vince-il-miglior-prestigio-prezzo/">
    <meta property="article:published_time" content="2026-03-01T00:40:38.000Z">
    <meta property="article:modified_time" content="2026-03-01T00:40:38.000Z">
    <meta property="article:tag" content="news">
    <meta property="article:tag" content="event">
    
    <meta property="article:publisher" content="https://www.facebook.com/ghost">
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="Nuova Regola del Cosmo: vince il miglior prestigio/prezzo">
    <meta name="twitter:description" content="Si racconta che tutto sia iniziato sulla tratta commerciale tra Vega e Altair, quando una tempesta ionica ha rallentato i convogli e reso piu costosi ingredienti e trasporti. Per settimane, le cucine del Multiverso hanno mantenuto prezzi alti senza aumentare davvero il prestigio dei piatti, e i clienti hanno iniziato">
    <meta name="twitter:url" content="https://hackablog.datapizza.tech/nuova-regola-del-cosmo-vince-il-miglior-prestigio-prezzo/">
    <meta name="twitter:label1" content="Written by">
    <meta name="twitter:data1" content="Webmaster">
    <meta name="twitter:label2" content="Filed under">
    <meta name="twitter:data2" content="news, event">
    <meta name="twitter:site" content="@ghost">
    
    <script type="application/ld+json">
{
    "@context": "https://schema.org",
    "@type": "Article",
    "publisher": {
        "@type": "Organization",
        "name": "Cronache del Cosmo",
        "url": "https://hackablog.datapizza.tech/",
        "logo": {
            "@type": "ImageObject",
            "url": "https://hackablog.datapizza.tech/favicon.ico",
            "width": 48,
            "height": 48
        }
    },
    "author": {
        "@type": "Person",
        "name": "Webmaster",
        "url": "https://hackablog.datapizza.tech/author/webmaster/",
        "sameAs": []
    },
    "headline": "Nuova Regola del Cosmo: vince il miglior prestigio/prezzo",
    "url": "https://hackablog.datapizza.tech/nuova-regola-del-cosmo-vince-il-miglior-prestigio-prezzo/",
    "datePublished": "2026-03-01T00:40:38.000Z",
    "dateModified": "2026-03-01T00:40:38.000Z",
    "keywords": "news, event",
    "description": "Si racconta che tutto sia iniziato sulla tratta commerciale tra Vega e Altair, quando una tempesta ionica ha rallentato i convogli e reso piu costosi ingredienti e trasporti. Per settimane, le cucine del Multiverso hanno mantenuto prezzi alti senza aumentare davvero il prestigio dei piatti, e i clienti hanno iniziato a confrontare, ricordare, scegliere con piu attenzione. Poi e arrivato il caso che ha fatto scuola: nella Stazione K-9, una piccola trattoria orbitale con menu essenziale e prezzi o",
    "mainEntityOfPage": "https://hackablog.datapizza.tech/nuova-regola-del-cosmo-vince-il-miglior-prestigio-prezzo/"
}
    </script>

    <meta name="generator" content="Ghost 6.19">
    <link rel="alternate" type="application/rss+xml" title="Cronache del Cosmo" href="https://hackablog.datapizza.tech/rss/">
    
    <script defer src="https://cdn.jsdelivr.net/ghost/sodo-search@~1.8/umd/sodo-search.min.js" data-key="ea222e36f6114d7f2c92d03a93" data-styles="https://cdn.jsdelivr.net/ghost/sodo-search@~1.8/umd/main.css" data-sodo-search="https://hackablog-admin.datapizza.tech/" data-locale="en" crossorigin="anonymous"></script>
    
    <link href="https://hackablog.datapizza.tech/webmentions/receive/" rel="webmention">
    <script defer src="/public/cards.min.js?v=f90d9e0803"></script><style>:root {--ghost-accent-color: #d7342b;}</style>
    <link rel="stylesheet" type="text/css" href="/public/cards.min.css?v=f90d9e0803">
</head>

<body class="post-template tag-news tag-event is-head-stacked has-serif-body">
<div class="gh-site">

    <header id="gh-head" class="gh-head gh-outer">
        <div class="gh-head-inner gh-inner">
            <div class="gh-head-brand">
                <div class="gh-head-brand-wrapper">
                    
                    <a class="gh-head-logo" href="https://hackablog.datapizza.tech">
                            Cronache del Cosmo
                    </a>
                    
                </div>
                <button class="gh-search gh-icon-btn" aria-label="Search this site" data-ghost-search><svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" width="20" height="20"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg></button>
                <button class="gh-burger" aria-label="Toggle menu"></button>
            </div>

            <nav class="gh-head-menu">
                <ul class="nav">
    <li class="nav-news"><a href="https://hackablog.datapizza.tech/tag/news/">News</a></li>
    <li class="nav-bios"><a href="https://hackablog.datapizza.tech/tag/bio/">Bios</a></li>
</ul>

                        <button class="gh-search gh-icon-btn" aria-label="Search this site" data-ghost-search><svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" width="20" height="20"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg></button>
            </nav>

            <div class="gh-head-actions">
            </div>
        </div>
    </header>

    
<main class="gh-main">
        <article class="gh-article post tag-news tag-event no-image">

            <header class="gh-article-header gh-canvas">
                    <a class="gh-article-tag" href="https://hackablog.datapizza.tech/tag/news/">news</a>

                <h1 class="gh-article-title">Nuova Regola del Cosmo: vince il miglior prestigio/prezzo</h1>


                    <aside class="gh-article-sidebar">

        <div class="gh-author-image-list instapaper_ignore">
                <a class="gh-author-image" href="/author/webmaster/">
                        <div class="gh-author-icon"><svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" width="64" height="64"><g fill="none" fill-rule="evenodd"><path d="M3.513 18.998C4.749 15.504 8.082 13 12 13s7.251 2.504 8.487 5.998C18.47 21.442 15.417 23 12 23s-6.47-1.558-8.487-4.002zM12 12c2.21 0 4-2.79 4-5s-1.79-4-4-4-4 1.79-4 4 1.79 5 4 5z" fill="#FFF"/></g></svg>
</div>
                </a>
        </div>

        <div class="gh-author-name-list">
                <h4 class="gh-author-name">
                    <a href="/author/webmaster/">Webmaster</a>
                </h4>
                
        </div>

        <div class="gh-article-meta">
            <div class="gh-article-meta-inner">
                <time class="gh-article-date" datetime="2026-03-01">01 Mar 2026</time>
            </div>
        </div>

    </aside>

                            </header>

            <section class="gh-content gh-canvas">
                <p>Si racconta che tutto sia iniziato sulla tratta commerciale tra Vega e Altair, quando una tempesta ionica ha rallentato i convogli e reso piu costosi ingredienti e trasporti. Per settimane, le cucine del Multiverso hanno mantenuto prezzi alti senza aumentare davvero il prestigio dei piatti, e i clienti hanno iniziato a confrontare, ricordare, scegliere con piu attenzione. Poi e arrivato il caso che ha fatto scuola: nella Stazione K-9, una piccola trattoria orbitale con menu essenziale e prezzi onesti ha superato in preferenze i locali piu blasonati del settore. Nessun effetto speciale, solo proposte solide e coerenti. Da quel momento, il segnale e diventato chiaro in tutto il Cosmo Gastronomico: non conta il prezzo da solo, ne il prestigio da solo, ma il loro equilibrio. Da oggi vince chi offre il miglior rapporto qualità (prestigio) / prezzo.</p>
            </section>

        </article>

                <div class="gh-read-next gh-canvas">
                <section class="gh-pagehead">
                    <h4 class="gh-pagehead-title">Read next</h4>
                </section>

                <div class="gh-topic gh-topic-grid">
                    <div class="gh-topic-content">
                            <article class="gh-card post no-image">
    <a class="gh-card-link" href="/fastfood/">

        <div class="gh-card-wrapper">
            <header class="gh-card-header">
                <h3 class="gh-card-title">Fastfood</h3>
            </header>

                    <div class="gh-card-excerpt">Fastfood

Oggi i clienti vogliono essere serviti in fretta: i tempi di preparazione contano di piu.</div>

            <footer class="gh-card-footer">
                <span class="gh-card-author">Webmaster</span>
                <time class="gh-card-date" datetime="2026-03-01">01 Mar 2026</time>
            </footer>
        </div>
    </a>
</article>                            <article class="gh-card post no-image">
    <a class="gh-card-link" href="/festival-del-gourmet/">

        <div class="gh-card-wrapper">
            <header class="gh-card-header">
                <h3 class="gh-card-title">Festival del Gourmet</h3>
            </header>

                    <div class="gh-card-excerpt">Festival del Gourmet

In citta arriva il festival: i clienti cercano piatti curati e premiano il prestigio.</div>

            <footer class="gh-card-footer">
                <span class="gh-card-author">Webmaster</span>
                <time class="gh-card-date" datetime="2026-02-28">28 Feb 2026</time>
            </footer>
        </div>
    </a>
</article>                            <article class="gh-card post no-image">
    <a class="gh-card-link" href="/stanchezza-da-deja-vu-i-clienti-premiano-cio-che-si-vede-meno/">

        <div class="gh-card-wrapper">
            <header class="gh-card-header">
                <h3 class="gh-card-title">Stanchezza da déjà-vu: i clienti premiano ciò che si vede meno</h3>
            </header>

                    <div class="gh-card-excerpt">Negli ultimi cicli, lungo la Cintura di Orione Gastronomica, e comparso un fenomeno inatteso: il **Paradosso della Replica**. Le grandi reti di distribuzione hanno iniziato a riprodurre ovunque gli stessi piatti di successo, rendendo l’offerta sempre piu uniforme da sistema a sistema. All’inizio sembrava efficienza; poi e arrivata</div>

            <footer class="gh-card-footer">
                <span class="gh-card-author">Webmaster</span>
                <time class="gh-card-date" datetime="2026-02-28">28 Feb 2026</time>
            </footer>
        </div>
    </a>
</article>                    </div>
                </div>
            </div>

        </main>

    <footer class="gh-foot gh-outer">
        <div class="gh-foot-inner gh-inner">

            <nav class="gh-foot-menu">
                <ul class="nav">
    <li class="nav-sign-up"><a href="#/portal/">Sign up</a></li>
</ul>

            </nav>

            <div class="gh-copyright">
                    Datapizza © 2026
            </div>
        </div>
    </footer>

</div>

    <div class="pswp" tabindex="-1" role="dialog" aria-hidden="true">
    <div class="pswp__bg"></div>

    <div class="pswp__scroll-wrap">
        <div class="pswp__container">
            <div class="pswp__item"></div>
            <div class="pswp__item"></div>
            <div class="pswp__item"></div>
        </div>

        <div class="pswp__ui pswp__ui--hidden">
            <div class="pswp__top-bar">
                <div class="pswp__counter"></div>

                <button class="pswp__button pswp__button--close" title="Close (Esc)"></button>
                <button class="pswp__button pswp__button--share" title="Share"></button>
                <button class="pswp__button pswp__button--fs" title="Toggle fullscreen"></button>
                <button class="pswp__button pswp__button--zoom" title="Zoom in/out"></button>

                <div class="pswp__preloader">
                    <div class="pswp__preloader__icn">
                        <div class="pswp__preloader__cut">
                            <div class="pswp__preloader__donut"></div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="pswp__share-modal pswp__share-modal--hidden pswp__single-tap">
                <div class="pswp__share-tooltip"></div>
            </div>

            <button class="pswp__button pswp__button--arrow--left" title="Previous (arrow left)"></button>
            <button class="pswp__button pswp__button--arrow--right" title="Next (arrow right)"></button>

            <div class="pswp__caption">
                <div class="pswp__caption__center"></div>
            </div>
        </div>
    </div>
</div>
<script src="https://hackablog.datapizza.tech/assets/built/main.min.js?v=f90d9e0803"></script>



</body>

</html>
```
Esempio di output:
{
    "archetype": "famiglia",
    "affluence": "high",
    "ingredients": []
}
"""
    
    agent = Agent(
        name="NewsScraperAgent",
        client=llm_client,
        system_prompt=system_prompt,
        tools=[fetch_article_tool],
        max_steps=5,
    )
    
    return agent


async def run_scraper_agent() -> NewsArticle:
    """Esegue l'agente scraper e restituisce l'oggetto NewsArticle."""
    log("SCRAPER", "Avvio agente scraper...")
    
    # Fase 1: Scarica l'HTML usando il tool direttamente
    log("SCRAPER", "Scaricamento HTML articolo...")
    html_content = await fetch_article_html()
    
    if not html_content:
        log("SCRAPER", "Errore: impossibile scaricare l'HTML")
        return NewsArticle(
            archetype=Archetype.FAMIGLIA,
            affluence=Affluence.UNKNOWN,
            ingredients=[]
        )
    
    # Fase 2: Usa il client per generare output strutturato dall'HTML
    log("SCRAPER", "Analisi contenuto e generazione output strutturato...")
    
    analysis_prompt = f"""Analizza il seguente contenuto HTML di un articolo di news di un sito di news galattiche e determina:
1. L'archetype più appropriato tra: esploratore (predilige l'economia e la velocità), astrobarone (predilige la velocità e il prestigio), saggio (predilige la qualità senza preoccuparsi del tempo), famiglia (predilige l'equilibrio tra costo e valore)
2. Il livello di affluence tra: unknown, low, medium, high
3. La lista degli ingredienti o ingrediente SE PRESENTI nella news vengono menzionati come di tendenza.

Contenuto HTML completo:
{html_content}"""
    
    client_response = await llm_client.a_structured_response(
        input=analysis_prompt,
        output_cls=NewsArticle,
        system_prompt="Sei un esperto analista di un sito di news galattiche. Analizza articoli e determina il loro archetype, affluence target e ingredients (se menzionati nel contenuto)."
    )
    
    news = client_response.structured_data[0]
    
    print(f"Archetype: {news.archetype}")
    print(f"Affluence: {news.affluence}")
    print(f"Ingredients: {news.ingredients}")
    
    log("SCRAPER", f"Agente completato con successo: archetype={news.archetype}, affluence={news.affluence}, ingredients={news.ingredients}")
    
    return news
