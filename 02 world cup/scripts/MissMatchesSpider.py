import scrapy
from scrapy.crawler import CrawlerProcess

class MissMatchesSpider(scrapy.Spider):
    name = 'miss_matches'
    start_urls = 'https://en.wikipedia.org/wiki/1990_FIFA_World_Cup'
    
    def start_requests(self):
        yield scrapy.Request(self.start_urls, callback=self.parse_matches)
    
    def parse_matches(self, response):
        matches = response.css('table[style="width:100%"]')
        for match in matches:
            rows = match.css('tr')
            for row in rows:
                
                team_data = {
                    'Year': 1990,
                    'f_home': row.css('td[align=right] a::text').get(),
                    'Score': row.css('td[align=center] b::text').get(),
                    'f_away': row.css('td span[style="white-space:nowrap"] a::text').get(),
                }
                
                if all(team_data.values()):
                    yield team_data

# Configuración del proceso del crawler
miss_matches = CrawlerProcess({
    'USER_AGENT': 'Mozilla/5.0 (compatible; MSIE 7.0; Windows NT 5.1)',
    'FEEDS': {'projects/08 world cup/data/miss_matches.csv':
        {'format': 'csv'}},
})

miss_matches.crawl(MissMatchesSpider)
miss_matches.start()