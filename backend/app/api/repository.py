from git.exc import GitCommandError

from fastapi import (
    APIRouter,
    HTTPException,
    Request
)

from backend.app.schemas.repository import (
    RepositoryIndexRequest,
    RepositoryResponse
)


router = APIRouter(
    prefix="/api/repositories",
    tags=["Repositories"]
)


@router.post(
    "/index",
    response_model=RepositoryResponse
)
def index_repository(
    payload: RepositoryIndexRequest,
    request: Request
):

    service = request.app.state.repository_service

    try:

        return service.index_repository(
            repo_url=payload.repo_url
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except GitCommandError:

        raise HTTPException(
            status_code=502,
            detail="Unable to clone the GitHub repository"
        )


@router.get(
    "",
    response_model=list[RepositoryResponse]
)
def list_repositories(request: Request):

    service = request.app.state.repository_service

    return service.list_repositories()


@router.get(
    "/{collection_id}",
    response_model=RepositoryResponse
)
def get_repository(
    collection_id: str,
    request: Request
):

    service = request.app.state.repository_service

    try:

        return service.get_repository(collection_id)

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.delete("/{collection_id}")
def delete_repository(
    collection_id: str,
    request: Request
):

    service = request.app.state.repository_service

    try:

        return service.delete_repository(collection_id)

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )