#crawl4ai
from crawl4ai import CrawlerRunConfig
from dataclasses import dataclass

class CrawlerConfig():
    @staticmethod
    def create(verbose: bool = True, markdown_generator=None) -> CrawlerRunConfig:
        return CrawlerRunConfig(
            # Your custom defaults
            word_count_threshold=4,
            scraping_strategy=None,  # just grab it all 
            cache_mode="DISABLED",  # Default caching behavior
            excluded_tags=("nav", "footer"),
            
            # Parameters from your usage pattern
            verbose=verbose,
            markdown_generator=markdown_generator
        )

@dataclass
class MarkdownOptions:
    ignore_links: bool = False