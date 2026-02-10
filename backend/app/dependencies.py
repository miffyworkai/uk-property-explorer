from fastapi import Depends

from app.database import get_rest_client
from app.supabase_rest import SupabaseRestClient
from app.repositories.postcode_repo import PostcodeRepository
from app.repositories.property_repo import PropertyRepository
from app.repositories.transaction_repo import TransactionRepository
from app.repositories.epc_repo import EPCRepository
from app.repositories.boundary_repo import BoundaryRepository
from app.repositories.census_repo import CensusRepository
from app.services.postcode_service import PostcodeService
from app.services.property_service import PropertyService
from app.services.transaction_service import TransactionService
from app.services.epc_service import EPCService
from app.services.boundary_service import BoundaryService
from app.services.census_service import CensusService
from app.services.search_service import SearchService


# Repositories
async def get_postcode_repo(client: SupabaseRestClient = Depends(get_rest_client)) -> PostcodeRepository:
    return PostcodeRepository(client)


async def get_property_repo(client: SupabaseRestClient = Depends(get_rest_client)) -> PropertyRepository:
    return PropertyRepository(client)


async def get_transaction_repo(client: SupabaseRestClient = Depends(get_rest_client)) -> TransactionRepository:
    return TransactionRepository(client)


async def get_epc_repo(client: SupabaseRestClient = Depends(get_rest_client)) -> EPCRepository:
    return EPCRepository(client)


async def get_boundary_repo(client: SupabaseRestClient = Depends(get_rest_client)) -> BoundaryRepository:
    return BoundaryRepository(client)


async def get_census_repo(client: SupabaseRestClient = Depends(get_rest_client)) -> CensusRepository:
    return CensusRepository(client)


# Services
async def get_postcode_service(repo: PostcodeRepository = Depends(get_postcode_repo)) -> PostcodeService:
    return PostcodeService(repo)


async def get_property_service(repo: PropertyRepository = Depends(get_property_repo)) -> PropertyService:
    return PropertyService(repo)


async def get_transaction_service(repo: TransactionRepository = Depends(get_transaction_repo)) -> TransactionService:
    return TransactionService(repo)


async def get_epc_service(repo: EPCRepository = Depends(get_epc_repo)) -> EPCService:
    return EPCService(repo)


async def get_boundary_service(repo: BoundaryRepository = Depends(get_boundary_repo)) -> BoundaryService:
    return BoundaryService(repo)


async def get_census_service(repo: CensusRepository = Depends(get_census_repo)) -> CensusService:
    return CensusService(repo)


async def get_search_service(
    postcode_repo: PostcodeRepository = Depends(get_postcode_repo),
    property_repo: PropertyRepository = Depends(get_property_repo),
    boundary_repo: BoundaryRepository = Depends(get_boundary_repo),
) -> SearchService:
    return SearchService(postcode_repo, property_repo, boundary_repo)
