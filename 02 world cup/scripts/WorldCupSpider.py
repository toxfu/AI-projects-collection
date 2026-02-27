import scrapy
from scrapy.crawler import CrawlerProcess

url_wc = "https://web.archive.org/web/20221115040351/https://en.wikipedia.org/wiki/2022_FIFA_World_Cup"

class WorldCupSpider(scrapy.Spider):
    name = 'table'
    
    def __init__(self, url_wc=None, *args, **kwargs):
        super(WorldCupSpider, self).__init__(*args, **kwargs)
        self.start_urls = [url_wc] if url_wc else []

    def parse(self, response):
        tables = response.css('table.wikitable')
        
        for table in tables:
            for row in table.css('tr')[1:]:  # Ignora el encabezado de la tabla
                team_data = {
                    'Team': row.css('th a::text').get(),
                    'Pld': row.css('td:nth-child(3)::text').get(),
                    'W': row.css('td:nth-child(4)::text').get(),
                    'D': row.css('td:nth-child(5)::text').get(),
                    'L': row.css('td:nth-child(6)::text').get(),
                    'GF': row.css('td:nth-child(7)::text').get(),
                    'GA': row.css('td:nth-child(8)::text').get(),
                    'GD': row.css('td:nth-child(9)::text').get(),
                    'Pts': row.css('td:nth-child(10)::text').get()
                }
                # verify if all the data is not None
                if all(team_data.values()):
                    yield team_data

# Configuración del proceso del crawler
process = CrawlerProcess({
    'USER_AGENT': 'Mozilla/5.0 (compatible; MSIE 7.0; Windows NT 5.1)',
        'FEEDS': {'projects/08 world cup/data/teams.csv':
        {'format': 'csv'}},
})

process.crawl(WorldCupSpider, url_wc=url_wc)

process.start()