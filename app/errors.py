from fastapi import HTTPException


class AppError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(
            status_code=status_code,
            detail={"error": {"code": code, "message": message}},
        )


def team_exists() -> AppError:
    return AppError(400, "TEAM_EXISTS", "team_name already exists")


def pr_exists() -> AppError:
    return AppError(409, "PR_EXISTS", "PR id already exists")


def pr_merged() -> AppError:
    return AppError(409, "PR_MERGED", "cannot reassign on merged PR")


def not_assigned() -> AppError:
    return AppError(409, "NOT_ASSIGNED", "reviewer is not assigned to this PR")


def no_candidate() -> AppError:
    return AppError(409, "NO_CANDIDATE", "no active replacement candidate in team")


def not_found(message: str = "resource not found") -> AppError:
    return AppError(404, "NOT_FOUND", message)

