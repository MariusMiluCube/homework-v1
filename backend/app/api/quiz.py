from fastapi import APIRouter, HTTPException
from ..models import QuizItem, AnswerRequest, AnswerResult
from ..services.medmcqa import MedMCQAService

router = APIRouter()
med = MedMCQAService(split='train')


@router.get('/random', response_model=QuizItem)
def random_quiz():
    """
    Return a random question with options.
    response_model=QuizItem -> FastAPI validates & documents the shape.
    """
    item = med.random_item()
    return QuizItem(**item)


@router.post('/answer', response_model=AnswerResult)
def submit_answer(req: AnswerRequest):
    """
    Receives {id|backend_id, user_answer}, looks up the question,
    compares the user's index to the correct one, and returns a friendly message.
    """
    # DEBUG: Show what we got
    print(
        f"[DEBUG] /quiz/answer payload: id={getattr(req, 'id', None)!r} "
        f"(type={type(getattr(req, 'id', None)).__name__}), "
        f"user_answer={req.user_answer!r} (type={type(req.user_answer).__name__})"
    )

    # Resolve the item by UUID or numeric id
    try:
        item = med.get_by_public_or_numeric_id(str(req.id))
    except Exception:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "invalid_id",
                "message": "Unknown id. Use the exact id returned by /quiz/random.",
                "received": str(req.id),
            },
        )

    # Ensure user_answer is an int and in valid range
    try:
        ua = int(req.user_answer)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail={
                "error": "invalid_user_answer",
                "message": "user_answer must be an integer index (0,1,2,3).",
                "received": repr(req.user_answer),
            },
        )

    if ua < 0 or ua >= len(item["options"]):
        raise HTTPException(
            status_code=400,
            detail={
                "error": "answer_out_of_range",
                "message": f"user_answer must be between 0 and {len(item['options'])-1}.",
                "received": ua,
            },
        )

    is_correct = (ua == item["correct_option"])
    msg = "✅ Correct!" if is_correct else "❌ Incorrect."
    return AnswerResult(
        correct=is_correct,
        correct_option=item["correct_option"],
        message=msg
    )
