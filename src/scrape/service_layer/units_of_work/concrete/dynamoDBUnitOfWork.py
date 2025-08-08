#domain
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from scrape.adapters.repos.concrete.dynamoDBRepository import DynamoDBRepository
class DynamoDBUnitOfWork(IUnitOfWork):

    def __init__(self) -> None:
        self._scrapes: DynamoDBRepository | None = None

    def __enter__(self) -> IUnitOfWork:
        if not hasattr(self, '_scrapes') or self._scrapes is None:
            self.scrapes = DynamoDBRepository()
        return super().__enter__()

    def __exit__(self, exc_type, exc_value, traceback):  
        super().__exit__(exc_type, exc_value, traceback)

    @property
    def scrapes(self) -> DynamoDBRepository:
        return self._scrapes

    @scrapes.setter
    def scrapes(self, repo: DynamoDBRepository) -> None:
        self._scrapes = repo
    
    @scrapes.deleter
    def scrapes(self) -> None:
        self._scrapes = None

    def _commit(self):
        # DynamoDB is usually auto-committed unless using transactions
        # And we dont need to use transactions for this domain
        # If we were storing to SQL and had multiple tables representing parts of
        # the scraper result, as we would, then an MySQLRepository would probably implement this
        # I may add SQL storage in the future
        pass

    def _rollback(self):
        pass
