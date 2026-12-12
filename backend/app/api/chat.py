from fastapi import (
    APIRouter,
    HTTPException,
    Request
)

from backend.app.schemas.chat import (
    ChatRequest,
    ChatResponse
)


router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(
    payload: ChatRequest,
    request: Request
):

    service = request.app.state.repository_service

    try:

        return service.chat(
            collection_id=payload.collection_id,
            question=payload.question,
            top_k=payload.top_k
        )

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )