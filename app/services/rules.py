
# app/services/rules.py

from app.schemas.enums import CategoryEnum, PriorityEnum

def apply_rules(ticket, result):
    """ 
    Recieve output from LLM and then apply 
    Rules mannually to protect inconsistant data 
    """
    message = ticket.message.lower()

    # # Category and Priority rules
    # if "refund" in message:
    #     result.category = CategoryEnum.refund
    #     result.priority = PriorityEnum.high

    # if "login" in message or "password" in message:
    #     result.category = CategoryEnum.account

    # if "legal" in message or "court" in message or "chargeback" in message:
    #     result.priority = PriorityEnum.high


    # Human Review Logics
    review_reasons = []

    # 1. Legal threat
    if "legal" in message or "court" in message or "chargeback" in message:
        review_reasons.append("Legal or chargeback threat detected")

    # 2. Abusive language (basic check)
    if any(word in message for word in ["idiot", "stupid", "worst", "fraud"]):
        review_reasons.append("Abusive or offensive language detected")

    # 3. Refund demand
    if result.category == "refund" and "policy" not in message:
        review_reasons.append("Explicit refund request")

    # 4. Cancellation demand
    if "cancel" in message:
        review_reasons.append("Cancellation request")

    # 5. Low confidence from LLM
    if result.confidence_score < 0.6:
        review_reasons.append("Low model confidence")

    # 6. Ambiguous (very short message)
    if len(message.strip()) < 10:
        review_reasons.append("Insufficient detail / ambiguous ticket")

    # 7. Security / data issue
    if "data breach" in message or "hacked" in message:
        review_reasons.append("Security or data breach concern")

    # Final decision on needs human review or not
    if review_reasons:
        result.needs_human_review = True
        result.review_reason = "; ".join(review_reasons)

    if not review_reasons:
        result.needs_human_review = False
        result.review_reason = None

    return result