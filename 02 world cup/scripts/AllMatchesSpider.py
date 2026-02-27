import scrapy
from scrapy.crawler import CrawlerProcess


years = [
    1930, 1934, 1938, 1950, 1954, 1958, 1962, 1966, 1970, 1974,
    1978, 1982, 1986, 1990, 1994, 1998, 2002, 2006, 2010, 2014,
    2018
]

world_cup_urls = [f'https://en.wikipedia.org/wiki/{year}_FIFA_World_Cup' for year in years]

class AllMatchesSpider(scrapy.Spider):
    name = 'all_matches'
    start_urls = world_cup_urls
    
    def start_requests(self):
        for year, url in zip(years, self.start_urls):
            yield scrapy.Request(url, callback=self.parse_matches, meta={'year': year})
    
    def parse_matches(self, response):
        year = response.meta['year']
        matches = response.css('table.fevent')
        for match in matches:
            rows = match.css('tr')
            for row in rows:
                score = ''.join(row.css('th.fscore ::text').getall()).strip()
                
                team_data = {
                    'Year': year,
                    'f_home': row.css('th.fhome a::text').get(),
                    'Score': score,
                    'f_away': row.css('th.faway a::text').get(),
                }
                
                if all(team_data.values()):
                    yield team_data

# Configuración del proceso del crawler
process_matches = CrawlerProcess({
    'USER_AGENT': 'Mozilla/5.0 (compatible; MSIE 7.0; Windows NT 5.1)',
        'FEEDS': {'projects/08 world cup/data/all_matches.csv':
        {'format': 'csv'}},
})

process_matches.crawl(AllMatchesSpider)
process_matches.start()