"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims — no fields by design.

    The tool takes no arguments so the AI model has no way to name an employee.
    Identity comes from the request's _meta, set by the desk, not the model.
    """


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

_CLAIMS_CSV = Path(__file__).parent.parent / "data" / "expense_claims.csv"


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Return the expense claims filed by the employee who is asking.

    Takes no input — the employee's identity comes from the system, not from
    the AI model. Call this tool with an empty argument object: {}.

    Returns a JSON list of claim objects, newest expense_date first. Each object
    has these fields:
      - claim_id:      claim reference, e.g. "EXP-0033"
      - employee_id:   the filer's staff ID, e.g. "E017"
      - expense_date:  date of the expense, YYYY-MM-DD
      - vendor:        name of the supplier or payee
      - category:      expense type, e.g. "meal", "local_conveyance", "client_entertainment"
      - amount:        amount in rupees (integer)
      - status:        "approved" or "pending"
      - decided_by:    approver ID, or empty string if still pending
      - submitted_on:  date the claim was filed, YYYY-MM-DD

    Returns an empty list when the employee has no claims.
    """
    # Step 3a: who is asking — from _meta, never from arguments
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)

    # Step 3b: no identity = hard stop
    if asker_id is None:
        raise ValueError("No asker_id in request meta — cannot identify the asker")

    # Step 3c: log to stderr only (stdout is the MCP wire)
    logger.info("get_my_expense_claims called by %s", asker_id)

    # Step 3d–3e: read and filter the CSV
    claims: list[dict] = []
    with _CLAIMS_CSV.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["employee_id"] == asker_id:
                claims.append(dict(row))

    # Step 3f: sort descending by expense_date (YYYY-MM-DD strings sort correctly)
    claims.sort(key=lambda r: r["expense_date"], reverse=True)

    # Step 3g: return JSON
    return json.dumps(claims, ensure_ascii=False)
